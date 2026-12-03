"""Gera o token de conversa do ElevenLabs.

A API key fica só aqui no backend; o navegador recebe um token de uso único.
"""
import httpx
from fastapi import APIRouter, HTTPException

from ..config import settings

router = APIRouter(prefix="/api/session", tags=["session"])

TOKEN_URL = "https://api.elevenlabs.io/v1/convai/conversation/token"


@router.get("/token")
async def conversation_token() -> dict[str, str]:
    if not settings.elevenlabs_api_key or not settings.elevenlabs_agent_id:
        raise HTTPException(
            status_code=500,
            detail="Defina ELEVENLABS_API_KEY e ELEVENLABS_AGENT_ID em backend/.env",
        )
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(
            TOKEN_URL,
            params={"agent_id": settings.elevenlabs_agent_id},
            headers={"xi-api-key": settings.elevenlabs_api_key},
        )
    if response.status_code != 200:
        # Repassa o motivo dado pelo ElevenLabs (ex.: chave inválida, falta de permissão).
        try:
            reason = response.json().get("detail", response.text)
        except ValueError:
            reason = response.text
        raise HTTPException(
            status_code=502,
            detail=f"ElevenLabs respondeu {response.status_code}: {reason}",
        )
    return {"token": response.json()["token"]}
