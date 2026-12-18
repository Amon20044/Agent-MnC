# Removes what install.ps1 added. Keeps your ledger, lockfile, vendored tools and
# backups unless you pass -Purge. A skill you edited after install is kept.
param([switch]$Purge)
$ErrorActionPreference = 'Stop'

$here = $PSScriptRoot
$mncHome = if ($env:MNC_HOME) { $env:MNC_HOME } else { Join-Path $HOME '.mnc' }
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$begin = '<!-- BEGIN agent-mnc -->'
$end = '<!-- END agent-mnc -->'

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

foreach ($root in @((Join-Path $HOME '.agents\skills'), (Join-Path $HOME '.claude\skills'))) {
  if (-not (Test-Path $root)) { continue }
  Get-ChildItem (Join-Path $here 'skills') -Directory | ForEach-Object {
    $dest = Join-Path $root $_.Name
    if (-not (Test-Path -LiteralPath $dest)) { return }
    if (Test-SameDir $_.FullName $dest) { Remove-Item -LiteralPath $dest -Recurse -Force; Write-Host "  - $dest" }
    else { Write-Host "  kept $dest (changed since install)" }
  }
}

foreach ($file in @((Join-Path $HOME '.gemini\GEMINI.md'), (Join-Path $HOME '.config\opencode\AGENTS.md'), (Join-Path $HOME '.claude\CLAUDE.md'), (Join-Path $codexHome 'AGENTS.md'))) {
  if (-not (Test-Path -LiteralPath $file)) { continue }
  $text = [System.IO.File]::ReadAllText($file)
  if (-not $text.Contains($begin)) { continue }
  $nl = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
  $out = New-Object System.Collections.Generic.List[string]
  $skip = $false
  foreach ($l in [System.IO.File]::ReadAllLines($file)) {
    if ($l -ceq $begin) { $skip = $true; continue }
    if ($l -ceq $end) { $skip = $false; continue }
    if (-not $skip) { $out.Add($l) }
  }
  $kept = ($out -join $nl).TrimEnd()
  if ($kept) { $kept += $nl }
  [System.IO.File]::WriteAllText($file, $kept, (New-Object System.Text.UTF8Encoding $false))
  Write-Host "  - rules block from $file"
}

if ($Purge) {
  foreach ($root in @((Join-Path $HOME '.agents\skills'), (Join-Path $HOME '.claude\skills'))) {
    if (-not (Test-Path $root)) { continue }
    Get-ChildItem $root | Where-Object { $_.LinkType -and $_.Target -like "$mncHome*" } | ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force; Write-Host "  - $($_.FullName)" }
  }
  if (Test-Path $mncHome) { Remove-Item -LiteralPath $mncHome -Recurse -Force }
  Write-Host "  - $mncHome (purged: ledger, lockfile and vendored tools removed)"
} else {
  foreach ($p in @('bin', 'tools', 'departments.json')) {
    $t = Join-Path $mncHome $p
    if (Test-Path $t) { Remove-Item -LiteralPath $t -Recurse -Force }
  }
  Write-Host "  kept $mncHome ledger, lockfile and vendored tools (use -Purge to remove them)"
}
Write-Host 'Done.'
