# Script para destruir infraestructura
Write-Host "⚠️ Destruyendo infraestructura..." -ForegroundColor Red

 = Read-Host "¿Estás seguro? (escribe 'yes' para confirmar)"

if ( -eq "yes") {
    cd infrastructure
    cdk destroy --force
    cd ..
    Write-Host "✅ Infraestructura destruida" -ForegroundColor Green
} else {
    Write-Host "Operación cancelada" -ForegroundColor Yellow
}
