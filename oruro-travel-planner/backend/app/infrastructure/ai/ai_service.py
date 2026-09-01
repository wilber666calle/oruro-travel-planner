"""
Abstracción del servicio de IA.

El sistema NUNCA depende obligatoriamente de esto: si AI_PROVIDER /
AI_API_KEY no están configurados, `is_configured()` devuelve False y
el planner sigue funcionando 100% con el motor de recomendación local
(app/domain/services/recommendation_engine.py).

Para agregar un nuevo proveedor de IA:
1. Crear una clase que herede de AIService e implemente los métodos.
2. Registrarla en `build_ai_service()` según AI_PROVIDER.
No acoplar el resto del sistema a un proveedor concreto.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
import requests


class AIService(ABC):
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    def is_configured(self) -> bool:
        return bool(self.api_key)

    @abstractmethod
    def explain_itinerary(self, place_names: List[str], interests: List[str]) -> Optional[str]: ...

    @abstractmethod
    def suggest_alternatives(self, place_name: str, interests: List[str]) -> Optional[List[str]]: ...


class AnthropicAIService(AIService):
    """Implementación de ejemplo usando la API de Anthropic (Claude).
    Requiere AI_PROVIDER=anthropic, AI_API_KEY y AI_MODEL en .env."""

    API_URL = "https://api.anthropic.com/v1/messages"

    def _call(self, prompt: str) -> Optional[str]:
        if not self.is_configured():
            return None
        try:
            response = requests.post(
                self.API_URL,
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": self.model or "claude-sonnet-4-5",
                    "max_tokens": 400,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()
            blocks = data.get("content", [])
            texts = [b["text"] for b in blocks if b.get("type") == "text"]
            return "\n".join(texts) if texts else None
        except requests.RequestException:
            return None

    def explain_itinerary(self, place_names: List[str], interests: List[str]) -> Optional[str]:
        prompt = (
            f"Explica en 2 frases breves y amigables por qué este itinerario en Oruro, "
            f"Bolivia, es una buena opción para alguien interesado en "
            f"{', '.join(interests) or 'turismo general'}. Lugares: {', '.join(place_names)}."
        )
        return self._call(prompt)

    def suggest_alternatives(self, place_name: str, interests: List[str]) -> Optional[List[str]]:
        result = self._call(
            f"Sugiere 3 lugares turísticos alternativos a '{place_name}' en Oruro, Bolivia, "
            f"para alguien interesado en {', '.join(interests)}. Responde solo con una lista "
            f"separada por comas."
        )
        if not result:
            return None
        return [s.strip() for s in result.split(",") if s.strip()][:3]


class NullAIService(AIService):
    """Se usa cuando no hay proveedor configurado. Nunca rompe el flujo."""

    def __init__(self):
        super().__init__(api_key="", model="")

    def explain_itinerary(self, place_names, interests):
        return None

    def suggest_alternatives(self, place_name, interests):
        return None


def build_ai_service(provider: str, api_key: str, model: str) -> AIService:
    if provider == "anthropic" and api_key:
        return AnthropicAIService(api_key=api_key, model=model)
    return NullAIService()
