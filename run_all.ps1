# Executa as duas suítes e gera os relatórios em .\reports
# Uso (PowerShell, com o venv ativo):  .\run_all.ps1
New-Item -ItemType Directory -Force reports\api, reports\ui | Out-Null

Write-Host "== Suite de API ==" -ForegroundColor Cyan
pytest tests/api --html=reports/api/report.html --self-contained-html --junitxml=reports/api/junit.xml

Write-Host "== Suite de UI ==" -ForegroundColor Cyan
pytest tests/ui --browser chromium --screenshot on --video retain-on-failure `
    --output reports/ui/artifacts `
    --html=reports/ui/report.html --self-contained-html --junitxml=reports/ui/junit.xml

Write-Host "Relatorios em .\reports (abra reports\api\report.html e reports\ui\report.html)" -ForegroundColor Green
