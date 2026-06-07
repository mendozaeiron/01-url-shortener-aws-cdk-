# Script de despliegue para PowerShell
Write-Host "🚀 Desplegando URL Shortener a AWS..." -ForegroundColor Green

# Instalar dependencias de CDK
Write-Host "📦 Instalando dependencias CDK..." -ForegroundColor Yellow
cd infrastructure
npm install
cd ..

# Desplegar con CDK
Write-Host "☁️ Desplegando a AWS..." -ForegroundColor Yellow
cd infrastructure
cdk bootstrap
cdk deploy --require-approval never
cd ..

Write-Host "✅ Despliegue completado!" -ForegroundColor Green
