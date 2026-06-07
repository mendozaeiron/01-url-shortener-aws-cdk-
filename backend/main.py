import os
import uuid
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from decimal import Decimal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from mangum import Mangum
import boto3
from botocore.exceptions import ClientError
from pydantic import BaseModel, HttpUrl, Field

# ============================================
# CONFIGURACIÓN DE LOGGING
# ============================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================
# MODELOS DE DATOS
# ============================================

class URLRequest(BaseModel):
    original_url: HttpUrl = Field(..., description="URL larga a acortar")
    expires_days: int = Field(30, ge=1, le=365, description="Días hasta expiración")

class URLResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    expires_at: str
    created_at: str
    clicks: int = 0

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str

# ============================================
# CONFIGURACIÓN DE DYNAMODB
# ============================================

TABLE_NAME = os.environ.get('TABLE_NAME', 'url-shortener-table')
REGION = os.environ.get('AWS_REGION', 'us-east-1')
dynamodb = boto3.resource('dynamodb', region_name=REGION)
table = dynamodb.Table(TABLE_NAME)

async def save_url_mapping(short_code: str, original_url: str, expires_days: int) -> Dict[str, Any]:
    expires_timestamp = Decimal(str(datetime.utcnow().timestamp() + (expires_days * 86400)))
    created_timestamp = Decimal(str(datetime.utcnow().timestamp()))
    
    item = {
        'short_code': short_code,
        'original_url': original_url,
        'expires_at': expires_timestamp,
        'created_at': created_timestamp,
        'created_at_iso': datetime.utcnow().isoformat(),
        'clicks': 0,
        'is_active': True
    }
    
    table.put_item(Item=item)
    logger.info(f"URL guardada: {short_code}")
    return item

async def get_url_mapping(short_code: str) -> Optional[Dict[str, Any]]:
    response = table.get_item(Key={'short_code': short_code})
    item = response.get('Item')
    if item:
        if 'expires_at' in item:
            item['expires_at'] = float(item['expires_at'])
        if 'created_at' in item:
            item['created_at'] = float(item['created_at'])
    return item

async def increment_clicks(short_code: str) -> None:
    table.update_item(
        Key={'short_code': short_code},
        UpdateExpression='ADD clicks :inc',
        ExpressionAttributeValues={':inc': 1}
    )

# ============================================
# APLICACIÓN FASTAPI
# ============================================

app = FastAPI(
    title="URL Shortener API",
    description="API para acortar URLs",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# ENDPOINTS
# ============================================

@app.get("/")
async def root():
    return {"message": "URL Shortener API funcionando!", "version": "1.0.0"}

@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        version="1.0.0"
    )

@app.post("/shorten", response_model=URLResponse, status_code=201)
async def create_short_url(request: URLRequest):
    logger.info(f"Solicitud para acortar: {request.original_url}")
    
    short_code = str(uuid.uuid4())[:8]
    expires_at = datetime.utcnow() + timedelta(days=request.expires_days)
    
    await save_url_mapping(
        short_code=short_code,
        original_url=str(request.original_url),
        expires_days=request.expires_days
    )
    
    base_url = os.getenv('BASE_URL', 'https://short.ly')
    
    return URLResponse(
        short_code=short_code,
        short_url=f"{base_url}/{short_code}",
        original_url=str(request.original_url),
        expires_at=expires_at.isoformat(),
        created_at=datetime.utcnow().isoformat(),
        clicks=0
    )

@app.get("/{short_code}")
async def redirect_url(short_code: str):
    item = await get_url_mapping(short_code)
    
    if not item:
        raise HTTPException(status_code=404, detail="URL no encontrada")
    
    if not item.get('is_active', True):
        raise HTTPException(status_code=410, detail="URL desactivada")
    
    expires_at = item['expires_at']
    if datetime.utcnow().timestamp() > expires_at:
        raise HTTPException(status_code=410, detail="URL expirada")
    
    await increment_clicks(short_code)
    
    return RedirectResponse(url=item['original_url'], status_code=302)

@app.get("/stats/{short_code}")
async def get_stats(short_code: str):
    item = await get_url_mapping(short_code)
    
    if not item:
        raise HTTPException(status_code=404, detail="URL no encontrada")
    
    return {
        "short_code": short_code,
        "original_url": item['original_url'],
        "clicks": item.get('clicks', 0),
        "created_at": item.get('created_at_iso'),
        "is_active": item.get('is_active', True)
    }

# ============================================
# HANDLER PARA AWS LAMBDA
# ============================================

handler = Mangum(app)

# ============================================
# EJECUCIÓN LOCAL
# ============================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
