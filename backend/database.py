"""
Módulo de base de datos - VERSIÓN MEMORIA LOCAL
Usa memoria RAM para pruebas (no necesita DynamoDB)
"""

import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

# Almacenamiento en memoria
_local_storage = {}


async def save_url_mapping(short_code: str, original_url: str, expires_days: int) -> Dict[str, Any]:
    """Guarda URL en memoria local"""
    
    expires_at = datetime.utcnow().timestamp() + (expires_days * 86400)
    
    item = {
        'short_code': short_code,
        'original_url': original_url,
        'expires_at': expires_at,
        'created_at': datetime.utcnow().timestamp(),
        'created_at_iso': datetime.utcnow().isoformat(),
        'clicks': 0,
        'is_active': True
    }
    
    _local_storage[short_code] = item
    logger.info(f"✅ URL guardada: {short_code} -> {original_url}")
    return item


async def get_url_mapping(short_code: str) -> Optional[Dict[str, Any]]:
    """Obtiene URL de memoria local"""
    return _local_storage.get(short_code)


async def increment_clicks(short_code: str) -> None:
    """Incrementa contador de clics"""
    if short_code in _local_storage:
        _local_storage[short_code]['clicks'] += 1
        logger.debug(f"Clics: {_local_storage[short_code]['clicks']}")


async def url_exists(short_code: str) -> bool:
    """Verifica si existe"""
    return short_code in _local_storage


def list_all_urls() -> list:
    """Lista todas (debug)"""
    return list(_local_storage.values())
