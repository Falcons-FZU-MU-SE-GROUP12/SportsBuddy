# 一键重拍演示素材：起静态服务 → 抓图 → 合成 GIF/对比图/PPT 图 → 关服务
#
# 用法（在仓库根目录）：
#   powershell -ExecutionPolicy Bypass -File docs\demo\tools\capture.ps1
#
# 可选参数：
#   -Joinable 4      演示"报名"用哪场活动（默认 4）
#   -Finished 1      演示"已结束"用哪场活动（默认 1）
#   -SkipLive        跳过公网后端那组（只拍离线数据）

param(
  [int]$Port = 5178,
  [int]$Joinable = 4,
  [int]$Finished = 1,
  [switch]$SkipLive
)

$ErrorActionPreference = 'Stop'

$DemoDir = Split-Path -Parent $PSScriptRoot          # docs\demo
$RepoRoot = Split-Path -Parent (Split-Path -Parent $DemoDir)
$Frontend = Join-Path $RepoRoot 'src\frontend'
$OutRoot = Join-Path $DemoDir '_out'
$ActivityJs = Join-Path $Frontend 'frontend\src\pages\activity.js'

if (-not (Test-Path $ActivityJs)) { throw "找不到 $ActivityJs，请在仓库根目录运行本脚本" }

# ---- 找一个能用的 Node / Python ----
$Node = (Get-Command node -ErrorAction SilentlyContinue)?.Source
if (-not $Node) { throw '没找到 node，请先装 Node.js 18+' }
$Py = (Get-Command python -ErrorAction SilentlyContinue)?.Source
if (-not $Py) { $Py = (Get-Command py -ErrorAction SilentlyContinue)?.Source }
if (-not $Py) { throw '没找到 python，合成 GIF 需要 Python 3 + Pillow（pip install pillow）' }

Write-Host "Node   : $Node" -ForegroundColor DarkGray
Write-Host "Python : $Py" -ForegroundColor DarkGray
Write-Host "仓库   : $RepoRoot" -ForegroundColor DarkGray

$env:DEMO_OUT = $OutRoot
$env:DEMO_PKG = $DemoDir

$server = Start-Process -FilePath $Node -ArgumentList 'tools/server.mjs', $Port -WorkingDirectory $Frontend -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 2
try {
  $cap = Join-Path $PSScriptRoot 'capture-demo.mjs'
  $common = @('--mock=0', '--user=demo_lisi', '--pwd=demo123456', "--finished=$Finished", "--joinable=$Joinable", "--activity-js=$ActivityJs")

  if (-not $SkipLive) {
    Write-Host "`n[1/4] DEF-10 修复后" -ForegroundColor Cyan
    & $Node $cap "--out=$OutRoot\def10" '--set=def10' @common
    Write-Host "`n[2/4] DEF-10 修复前（回退 guard）" -ForegroundColor Cyan
    & $Node $cap "--out=$OutRoot\def10-before" '--set=def10' '--revert-leave-guard' @common
    Write-Host "`n[3/4] 完整用户旅程（公网后端）" -ForegroundColor Cyan
    & $Node $cap "--out=$OutRoot\live-flow" '--set=live-flow' @common
  }

  Write-Host "`n[4/4] 离线补拍（签到 / 考勤 / 评价）" -ForegroundColor Cyan
  & $Node $cap "--out=$OutRoot\mock-flow" '--set=mock-flow' '--mock=1' '--user=linhao' '--pwd=secret123' '--ongoing=109'

  Write-Host "`n合成素材（GIF / 对比图 / PPT 图）" -ForegroundColor Cyan
  & $Py (Join-Path $PSScriptRoot 'build-assets.py')
}
finally {
  if ($server -and -not $server.HasExited) { Stop-Process -Id $server.Id -Force }
}

Write-Host "`n完成，产物在 $DemoDir" -ForegroundColor Green
Write-Host "提醒：重拍前记得把 demo_lisi 的报名退掉（我的局 → 取消报名），否则拍不到「报名弹层」。" -ForegroundColor Yellow
