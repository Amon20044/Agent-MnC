# Installs Agent MNC on Windows: 54 skills, the mnc command and the rules block.
# Safe to run twice: a second run changes nothing. Anything that differs is backed
# up first, and the rules go in one marked block that is replaced on re-run.
#   .\install.ps1                          set up the agents found
#   .\install.ps1 -Target gemini,claude    choose agents
#   .\install.ps1 -DryRun                  only print what would change
# The backup and marked-block approach is adapted from 101-percent-of-astra-6.3 (MIT).
param([string]$Target = '', [switch]$DryRun)
$ErrorActionPreference = 'Stop'

$here = $PSScriptRoot
$mncHome = if ($env:MNC_HOME) { $env:MNC_HOME } else { Join-Path $HOME '.mnc' }
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$stamp = (Get-Date -Format 'yyyyMMdd-HHmmss') + "-$PID"
$begin = '<!-- BEGIN agent-mnc -->'
$end = '<!-- END agent-mnc -->'
$utf8 = New-Object System.Text.UTF8Encoding $false

function Test-SameDir($a, $b) {
  if (-not (Test-Path -LiteralPath $b -PathType Container)) { return $false }
  $a = (Resolve-Path -LiteralPath $a).ProviderPath
  $b = (Resolve-Path -LiteralPath $b).ProviderPath
  $fa = @(Get-ChildItem -LiteralPath $a -Recurse -File | ForEach-Object { $_.FullName.Substring($a.Length) } | Sort-Object)
  $fb = @(Get-ChildItem -LiteralPath $b -Recurse -File | ForEach-Object { $_.FullName.Substring($b.Length) } | Sort-Object)
  if (($fa -join '|') -cne ($fb -join '|')) { return $false }
  foreach ($f in $fa) {
    if ((Get-FileHash -LiteralPath ($a + $f)).Hash -ne (Get-FileHash -LiteralPath ($b + $f)).Hash) { return $false }
  }
  return $true
}

function Do-It([scriptblock]$action, [string]$what) {
  if ($DryRun) { Write-Host "  (dry run) $what" } else { & $action }
}

if (-not $Target) {
  $found = @()
  if ((Get-Command gemini -ErrorAction SilentlyContinue) -or (Test-Path (Join-Path $HOME '.gemini'))) { $found += 'gemini' }
  if ((Get-Command opencode -ErrorAction SilentlyContinue) -or (Test-Path (Join-Path $HOME '.config\opencode'))) { $found += 'opencode' }
  if ((Get-Command claude -ErrorAction SilentlyContinue) -or (Test-Path (Join-Path $HOME '.claude'))) { $found += 'claude' }
  if ((Get-Command codex -ErrorAction SilentlyContinue) -or (Test-Path $codexHome)) { $found += 'codex' }
  if ($found.Count -eq 0) { $found = @('gemini') }
  $Target = $found -join ','
}
$targets = $Target.Split(',') | ForEach-Object { $_.Trim() }
Write-Host "Targets: $($targets -join ', ')"

function Copy-Skills($destRoot) {
  Write-Host "Skills -> $destRoot"
  Do-It { New-Item -ItemType Directory -Force $destRoot | Out-Null } "mkdir $destRoot"
  Get-ChildItem (Join-Path $here 'skills') -Directory | ForEach-Object {
    $src = $_.FullName; $name = $_.Name
    $dest = Join-Path $destRoot $name
    if (Test-Path -LiteralPath $dest) {
      if (Test-SameDir $src $dest) { Write-Host "  = $name"; return }
      $bk = Join-Path (Split-Path $destRoot -Parent) "skills-backup\$stamp"
      Do-It { New-Item -ItemType Directory -Force $bk | Out-Null; Move-Item -LiteralPath $dest (Join-Path $bk $name) } "back up $dest"
      Write-Host "  backed up old $name -> $bk"
    }
    Do-It { Copy-Item -LiteralPath $src $dest -Recurse } "copy $name"
    Write-Host "  + $name"
  }
}

function Write-Block($file) {
  Write-Host "Rules -> $file"
  $kept = ''; $old = $null; $nl = "`n"; $enc = $utf8
  if (Test-Path -LiteralPath $file) {
    $bytes = [System.IO.File]::ReadAllBytes($file)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) { $enc = New-Object System.Text.UTF8Encoding $true }
    $old = [System.IO.File]::ReadAllText($file)
    if ($old.Contains("`r`n")) { $nl = "`r`n" }
    $out = New-Object System.Collections.Generic.List[string]
    $skip = $false
    foreach ($l in [System.IO.File]::ReadAllLines($file)) {
      if ($l -ceq $begin) { $skip = $true; continue }
      if ($l -ceq $end) { $skip = $false; continue }
      if (-not $skip) { $out.Add($l) }
    }
    $kept = ($out -join $nl).TrimEnd()
    if ($kept) { $kept += "$nl$nl" }
  }
  $rules = [System.IO.File]::ReadAllText((Join-Path $here 'rules\core.md')).Replace("`r`n", "`n").TrimEnd().Replace("`n", $nl)
  $new = "$kept$begin$nl$rules$nl$end$nl"
  if ($old -ceq $new) { Write-Host '  = already up to date'; return }
  if ($null -ne $old) {
    Do-It { Copy-Item -LiteralPath $file "$file.bak-agent-mnc-$stamp" } "back up $file"
    Write-Host "  backed up your file -> $file.bak-agent-mnc-$stamp"
  }
  Do-It { New-Item -ItemType Directory -Force (Split-Path $file -Parent) | Out-Null; [System.IO.File]::WriteAllText($file, $new, $enc) } "write $file"
  Write-Host '  rules block written (your own lines are kept)'
}

# 1. Skills. ~/.agents/skills is read by Gemini CLI, OpenCode, Codex and Antigravity.
Copy-Skills (Join-Path $HOME '.agents\skills')
if ($targets -contains 'claude') { Copy-Skills (Join-Path $HOME '.claude\skills') }

# 2. The mnc command. Your ledger, lockfile and vendored tools are never touched.
Write-Host "mnc -> $mncHome"
Do-It {
  New-Item -ItemType Directory -Force (Join-Path $mncHome 'bin'), (Join-Path $mncHome 'vendor'), (Join-Path $mncHome 'tools') | Out-Null
  Copy-Item (Join-Path $here 'bin\mnc.py') (Join-Path $mncHome 'bin\mnc.py') -Force
  Copy-Item (Join-Path $here 'departments.json') (Join-Path $mncHome 'departments.json') -Force
  Copy-Item (Join-Path $here 'tools\guide.md'), (Join-Path $here 'tools\versions.json') (Join-Path $mncHome 'tools') -Force
  [System.IO.File]::WriteAllText((Join-Path $mncHome 'bin\mnc.cmd'), "@echo off`r`npy -3 `"%~dp0mnc.py`" %*`r`n", $utf8)
} "copy mnc to $mncHome"
Write-Host "  add $(Join-Path $mncHome 'bin') to your PATH to type 'mnc'"

# 3. Rules block in each agent's context file.
if ($targets -contains 'gemini') { Write-Block (Join-Path $HOME '.gemini\GEMINI.md') }
if ($targets -contains 'opencode') { Write-Block (Join-Path $HOME '.config\opencode\AGENTS.md') }
if ($targets -contains 'claude') { Write-Block (Join-Path $HOME '.claude\CLAUDE.md') }
if ($targets -contains 'codex') { Write-Block (Join-Path $codexHome 'AGENTS.md') }

if (-not (Get-Command py -ErrorAction SilentlyContinue) -and -not (Get-Command python -ErrorAction SilentlyContinue)) {
  Write-Host 'Warning: Python not found. The mnc command and skill scripts need Python 3.9+.'
}
Write-Host ''
Write-Host 'Done. Start your agent in a project and say: run this task as MNC'
Write-Host 'Check the install with: mnc doctor'
