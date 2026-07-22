# LoL 챔피언 파편 자동 관리 서버 실행 스크립트 (PowerShell)
$Host.UI.RawUI.WindowTitle = "LoL 챔피언 파편 자동 관리 서버"

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host " LoL 챔피언 파편 자동 관리 서버를 시작합니다." -ForegroundColor Green
Write-Host " Conda 환경: lol-cleaner" -ForegroundColor Yellow
Write-Host " 접속 주소: http://localhost:8282" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

conda run -n lol-cleaner --no-capture-output python server.py
