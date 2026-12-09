"""Verificación TLS de las descargas del INE.

En diciembre de 2026 www.ine.es dejó de enviar el certificado intermedio de la
FNMT que firma el suyo («AC Componentes Informáticos»). Los navegadores lo
descargan solos y nadie lo nota; Python no, y cada descarga del INE fallaba
con CERTIFICATE_VERIFY_FAILED (httpx lo envuelve como ConnectError). Las
provincias que ya estaban en caché seguían funcionando y el resto se quedaba
sin renta ni alquiler del INE.

No se desactiva la verificación: se añade ese intermedio, sacado de la
dirección que el propio certificado del INE indica (AIA) y firmado por
«AC RAIZ FNMT-RCM», una raíz que ya está en certifi. Si el INE vuelve a enviar
la cadena completa, esto sobra pero no estorba. tests/test_motor.py comprueba
que el intermedio sigue encadenando y que no está a punto de caducar.
"""
from __future__ import annotations

import ssl
from functools import lru_cache
from pathlib import Path

import certifi

INTERMEDIO = Path(__file__).parent / "certs" / "fnmt_ac_componentes_informaticos.pem"


@lru_cache(maxsize=1)
def contexto() -> ssl.SSLContext:
    """Contexto TLS normal (raíces de certifi) más el intermedio de la FNMT."""
    ctx = ssl.create_default_context(cafile=certifi.where())
    ctx.load_verify_locations(cafile=str(INTERMEDIO))
    return ctx
