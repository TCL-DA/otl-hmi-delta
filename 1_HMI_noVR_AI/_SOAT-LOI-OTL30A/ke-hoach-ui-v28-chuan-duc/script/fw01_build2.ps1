# FW-01: build 3 ban de so sanh — (0) moc goc truoc khi sua, (2) FW-01 co M53 = 1, (1) FW-01 mac dinh (M53 = 0).
# Ban moc goc duoc build bang cach TAM tra 3 file ve ban sao luu, build, roi tra lai ban FW-01 (try/finally + so ma bam).
# (Ban fw01_build.ps1 hong vi "2>&1" tren exe trong PowerShell 5.1 + ErrorActionPreference=Stop; ban nay ghi log qua cmd.)
$repo = "F:\Project\100_OTL_06ALS - CMS - Cacao"
$B    = "F:\Project\112_Quanly\_backup\261004_FW-01_truoc-khi-sua"
$S    = "$B\sau-sua"
$out  = "$B\build"
$pio  = "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe"
$files = "MachineStatus.h", "Define.h", "Config.h"
New-Item -ItemType Directory -Force $S, $out | Out-Null
Set-Location $repo

function Bam16($p) { (Get-FileHash $p -Algorithm SHA256).Hash.Substring(0, 16).ToLower() }
function Build($ten, $flags) {
    if ($flags) { $env:PLATFORMIO_BUILD_FLAGS = $flags } else { Remove-Item Env:PLATFORMIO_BUILD_FLAGS -ErrorAction SilentlyContinue }
    $log = "$out\$ten.log"
    cmd /c "`"$pio`" run -e genericSTM32F103RC > `"$log`" 2>&1"
    $ma = $LASTEXITCODE
    Remove-Item Env:PLATFORMIO_BUILD_FLAGS -ErrorAction SilentlyContinue
    $o = Get-Content $log
    if ($ma -ne 0) { $o | Select-String -Pattern "error" | Select-Object -First 20; return "BUILD HONG: $ten (ma $ma)" }
    $ram = ($o | Select-String -Pattern "RAM:").Line
    $fl = ($o | Select-String -Pattern "Flash:").Line
    $canhbao = @($o | Select-String -Pattern "warning:").Count
    Copy-Item ".pio\build\genericSTM32F103RC\firmware.bin" "$out\$ten.bin" -Force
    Copy-Item ".pio\build\genericSTM32F103RC\firmware.elf" "$out\$ten.elf" -Force
    $size = (Get-ChildItem "$env:USERPROFILE\.platformio\packages\toolchain-gccarmnoneeabi*\bin\arm-none-eabi-size.exe" | Select-Object -First 1).FullName
    $s = (& $size "$out\$ten.elf")[1] -split "\s+" | Where-Object { $_ }
    "{0,-30} text {1,7}  data {2,5}  bss {3,6}  | bin {4,7} B sha {5} | canh bao {6}" -f $ten, $s[0], $s[1], $s[2], (Get-Item "$out\$ten.bin").Length, (Bam16 "$out\$ten.bin"), $canhbao
    "    $ram"
    "    $fl"
}

$hashFW = @{}
foreach ($f in $files) { Copy-Item "include\$f" "$S\$f" -Force; $hashFW[$f] = Bam16 "include\$f" }

try {
    foreach ($f in $files) { Copy-Item "$B\$f" "include\$f" -Force }
    Build "0_moc-goc_truoc-FW-01" $null
}
finally {
    foreach ($f in $files) { Copy-Item "$S\$f" "include\$f" -Force }
}
$loi = $false
foreach ($f in $files) { if ((Bam16 "include\$f") -ne $hashFW[$f]) { "KHONG TRA LAI DUOC $f"; $loi = $true } }
if ($loi) { exit 1 }
"da tra lai 3 file ban FW-01 (ma bam khop)"

Build "2_FW-01_HMI-co-o-gat-M53" "-DMACHINE_HAS_AUTO_ESCAPE_SWITCH=1"
Build "1_FW-01_HMI-doi-cu" $null
