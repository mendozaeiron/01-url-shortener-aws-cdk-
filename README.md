# 🔗 URL Shortener - Serverless con AWS CDK

## 🚀 Inicio Rápido

### Prerrequisitos
- Python 3.12+
- Node.js 20+
- AWS CLI configurado

### Instalación Local
\\\powershell
# Crear entorno virtual
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Ejecutar servidor
python -m uvicorn app.main:app --reload
\\\

### Desplegar a AWS
\\\powershell
.\scripts\deploy.ps1
\\\

### Destruir infraestructura
\\\powershell
.\scripts\destroy.ps1
\\\

## 📡 Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | / | Información |
| GET | /health | Health check |
| POST | /shorten | Crear URL corta |
| GET | /{code} | Redirigir |

## 👨‍💻 Autor

**Eiron Mendoza**
- GitHub: [@mendozaeiron](https://github.com/mendozaeiron)
