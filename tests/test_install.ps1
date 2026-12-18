# Tests install.ps1 and uninstall.ps1 on Windows in a throwaway home.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File tests/test_install.ps1
# The child PowerShell gets USERPROFILE, HOMEDRIVE and HOMEPATH set to the temp home, so its
# $HOME points there. A probe checks that before anything is installed.
# The isolation approach is adapted from 101-percent-of-astra-6.3 (MIT).
param([string]$Repo = (Join-Path $PSScriptRoot '..'))
$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path -LiteralPath $Repo).ProviderPath
$exe = (Get-Process -Id $PID).Path
$script:pass = 0; $script:fail = 0
function Check($m, [bool]$c) { if ($c) { Write-Host "PASS  $m"; $script:pass++ } else { Write-Host "FAIL  $m"; $script:fail++ } }
function Snap($root) {
  $r = (Resolve-Path -LiteralPath $root).ProviderPath
  @(Get-ChildItem -LiteralPath $r -Recurse -Force -File | Where-Object { $_.FullName -notmatch '\\AppData\\' } |
    Sort-Object FullName | ForEach-Object { "$($_.FullName.Substring($r.Length)) $((Get-FileHash -LiteralPath $_.FullName).Hash)" }) -join "`n"
}
function Run-In($home_, [string[]]$scriptArgs) {
  $save = @{}
  foreach ($n in 'USERPROFILE', 'HOMEDRIVE', 'HOMEPATH', 'HOME') { $save[$n] = [Environment]::GetEnvironmentVariable($n) }
  try {
    $env:USERPROFILE = $home_; $env:HOME = $home_
    $env:HOMEDRIVE = [System.IO.Path]::GetPathRoot($home_).TrimEnd('\')
    $env:HOMEPATH = $home_.Substring($env:HOMEDRIVE.Length)
    $out = & $exe -NoProfile -ExecutionPolicy Bypass @scriptArgs 2>&1
    return @{ code = $LASTEXITCODE; out = ($out -join "`n") }
  } finally { foreach ($n in $save.Keys) { [Environment]::SetEnvironmentVariable($n, $save[$n]) } }
}

$work = Join-Path ([System.IO.Path]::GetTempPath()) ("mnc-test-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
$H = Join-Path $work 'home'
New-Item -ItemType Directory -Force (Join-Path $H '.gemini'), (Join-Path $H '.config\opencode'), (Join-Path $H '.claude') | Out-Null
try {
  $probe = Run-In $H @('-Command', 'Write-Output $HOME')
  if ($probe.out.Trim() -ne $H) { throw "child PowerShell did not see the temp home (saw '$($probe.out.Trim())'); refusing to run" }
  [System.IO.File]::WriteAllText((Join-Path $H '.gemini\GEMINI.md'), "my own gemini line`r`n")
  $n = @(Get-ChildItem (Join-Path $Repo 'skills') -Directory).Count

  $r = Run-In $H @('-File', (Join-Path $Repo 'install.ps1'), '-Target', 'gemini,opencode,claude')
  Check "install exits 0" ($r.code -eq 0)
  if ($r.code -ne 0) { Write-Host $r.out }
  Check "$n skills in .agents\skills" (@(Get-ChildItem (Join-Path $H '.agents\skills') -Directory -Filter 'mnc-*').Count -eq $n)
  Check "$n skills in .claude\skills" (@(Get-ChildItem (Join-Path $H '.claude\skills') -Directory -Filter 'mnc-*').Count -eq $n)
  $g = [System.IO.File]::ReadAllText((Join-Path $H '.gemini\GEMINI.md'))
  Check "user line kept" ($g.Contains('my own gemini line'))
  Check "one rules block" (([regex]::Matches($g, 'BEGIN agent-mnc')).Count -eq 1)
  Check "mnc.cmd written" (Test-Path (Join-Path $H '.mnc\bin\mnc.cmd'))

  $before = Snap $H
  $r = Run-In $H @('-File', (Join-Path $Repo 'install.ps1'), '-Target', 'gemini,opencode,claude')
  Check "second install exits 0" ($r.code -eq 0)
  Check "second install changes nothing" ($before -ceq (Snap $H))
  $r = Run-In $H @('-File', (Join-Path $Repo 'install.ps1'), '-Target', 'gemini', '-DryRun')
  Check "dry run changes nothing" ($before -ceq (Snap $H))

  [System.IO.File]::WriteAllText((Join-Path $H '.mnc\ledger.jsonl'), "{`"action`":`"use`"}`n")
  $r = Run-In $H @('-File', (Join-Path $Repo 'uninstall.ps1'))
  Check "uninstall exits 0" ($r.code -eq 0)
  Check "skills removed" (@(Get-ChildItem (Join-Path $H '.agents\skills') -Directory -Filter 'mnc-*' -ErrorAction SilentlyContinue).Count -eq 0)
  $g = [System.IO.File]::ReadAllText((Join-Path $H '.gemini\GEMINI.md'))
  Check "rules block removed, user line kept" ((-not $g.Contains('agent-mnc')) -and $g.Contains('my own gemini line'))
  Check "ledger kept without -Purge" (Test-Path (Join-Path $H '.mnc\ledger.jsonl'))
  $r = Run-In $H @('-File', (Join-Path $Repo 'uninstall.ps1'), '-Purge')
  Check "purge removes .mnc" (-not (Test-Path (Join-Path $H '.mnc')))
} finally {
  Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
}
Write-Host "$script:pass passed, $script:fail failed"
if ($script:fail -gt 0) { exit 1 }
