$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
$env:TEMP=$PSScriptRoot
$env:TMP=$PSScriptRoot
$core=Get-Content -Raw core.inc
$mock=Get-Content -Raw mock.cs
Add-Type -TypeDefinition ($mock.Replace("// CORE",$core))
[Mock]::Run()
