# Cai bo AI lam HMI Delta tu repo nay: 2 skill + MCP dpa. Chay: powershell -ExecutionPolicy Bypass -File _AI\cai-dat.ps1
# Giu thuan ASCII (PowerShell 5.1 doc file UTF-8 khong BOM theo ANSI).
$ErrorActionPreference = "Stop"
$ai = Split-Path -Parent $MyInvocation.MyCommand.Path
$skills = Join-Path $HOME ".claude\skills"
New-Item -ItemType Directory -Force $skills | Out-Null
foreach ($s in "dopsoft-dpa", "delta-lua-hmi") {
    $dich = Join-Path $skills $s
    if (Test-Path $dich) {
        $bak = "$dich.bak-" + (Get-Date -Format "yyMMdd-HHmmss")
        Move-Item $dich $bak
        Write-Host "  ban cu -> $bak"
    }
    Copy-Item -Recurse (Join-Path $ai "skills\$s") $dich
    Write-Host "skill $s -> $dich"
}
$mcp = Join-Path $ai "mcp-dpa"
[Environment]::SetEnvironmentVariable("OTL_MCP_DPA", $mcp, "User")
$env:OTL_MCP_DPA = $mcp
Write-Host "OTL_MCP_DPA = $mcp"
python -c "import mcp, PIL, numpy" 2>$null
if ($LASTEXITCODE -ne 0) { Write-Host "THIEU thu vien: pip install mcp pillow numpy" -ForegroundColor Yellow }
$claude = Get-Command claude -ErrorAction SilentlyContinue
if ($claude) {
    claude mcp remove dpa -s user 2>$null | Out-Null
    claude mcp add dpa -s user -- python (Join-Path $mcp "server.py")
    Write-Host "da dang ky MCP dpa (pham vi user). Mo phien Claude Code moi."
} else {
    Write-Host "Khong thay lenh claude: tu them MCP 'dpa' = python `"$mcp\server.py`"" -ForegroundColor Yellow
}
