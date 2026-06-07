# Script para probar localmente - VERSIÓN CORREGIDA
Write-Host "🧪 Probando API localmente..." -ForegroundColor Yellow

cd backend

# Activar entorno virtual
if (Test-Path "venv\Scripts\Activate.ps1") {
    & .\venv\Scripts\Activate.ps1
} else {
    Write-Host "❌ Entorno virtual no encontrado. Ejecuta primero: python -m venv venv" -ForegroundColor Red
    exit 1
}

# Verificar que uvicorn está instalado
$uvicornCheck = python -c "import uvicorn; print('ok')" 2>$null
if ($uvicornCheck -ne "ok") {
    Write-Host "📦 Instalando dependencias..." -ForegroundColor Yellow
    pip install -r requirements.txt
}

# Iniciar servidor en segundo plano
Write-Host "🚀 Iniciando servidor..." -ForegroundColor Yellow
$serverJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    & .\venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
}

Start-Sleep -Seconds 5

# Probar endpoints
Write-Host "📡 Probando health check..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -ErrorAction Stop
    Write-Host "✅ Health check: $($health | ConvertTo-Json)" -ForegroundColor Green
} catch {
    Write-Host "❌ Error en health check: $_" -ForegroundColor Red
}

Write-Host "📝 Creando URL corta..." -ForegroundColor Yellow
try {
    $body = @{
        original_url = "https://github.com/mendozaeiron"
        expires_days = 30
    } | ConvertTo-Json
    
    $result = Invoke-RestMethod -Uri "http://localhost:8000/shorten" -Method Post -Body $body -ContentType "application/json" -ErrorAction Stop
    Write-Host "✅ URL creada: $($result | ConvertTo-Json)" -ForegroundColor Green
} catch {
    Write-Host "❌ Error al crear URL: $_" -ForegroundColor Red
}

# Detener servidor
Write-Host "🛑 Deteniendo servidor..." -ForegroundColor Yellow
Stop-Job -Job $serverJob
Remove-Job -Job $serverJob

cd ..

Write-Host "✅ Tests completados" -ForegroundColor Green
