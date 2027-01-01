$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
$env:TEMP=$PSScriptRoot
$env:TMP=$PSScriptRoot
$bin="$env:LOCALAPPDATA\Arduino15\packages\arduino\tools\avr-gcc\7.3.0-atmel3.6.1-arduino7\bin"
& "$bin\avr-g++.exe" --version
if (Test-Path -LiteralPath .\check.elf) { throw "check.elf already exists" }
foreach ($id in 0..6) {
    $extra=@()
    if ($id) { $extra=@("-DNODE_ID=$id","-DALLOW_REPLY=1") }
    Write-Output "Build $id (0 = silent, 1..6 = opt-in joint)"
    & "$bin\avr-g++.exe" -mmcu=attiny1604 -std=gnu++14 -Os -Wall -Wextra -Werror @extra node.cpp -o check.elf
    if ($LASTEXITCODE) { throw "compile/link failure" }
    & "$bin\avr-size.exe" check.elf
    if ($LASTEXITCODE) { throw "size failure" }
    Remove-Item -LiteralPath .\check.elf
}

