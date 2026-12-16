"""Cliente OpenRouter con array de fallback para modelos :free."""

from typing import List, Dict, Any, Optional
import httpx

# Array de modelos :free en orden de fallback
FREE_MODELS: List[str] = [
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "particle-ai/particle-1:free",
    "google/gemma-4-31b-it:free",
    "openrouter/free",
]

openrouter_base_url = "https://openrouter.ai/api/v1"


class OpenRouterClient:
    """Cliente para llamar a OpenRouter con fallback automático."""

    def __init__(self, api_key: str, http_client: Optional[httpx.Client] = None):
        self.api_key = api_key
        self.http = http_client or httpx.Client(timeout=60.0)
        self.default_headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def _call_model(self, model: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Hace una llamada a un modelo específico."""
        headers = self.default_headers.copy()
        payload["model"] = model
        response = self.http.post(
            f"{openrouter_base_url}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        return response.json()

    def get_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> Dict[str, Any]:
        """Intenta responder usando el array de fallback."""
        payload = {
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "response_format": {"type": "json_object"},
        }

        last_error = None
        for model in FREE_MODELS:
            try:
                result = self._call_model(model, payload)
                return result
            except Exception as e:
                last_error = e
                print(f"Modelo {model} falló, probando siguiente...")
                continue

        # Si todos fallaron, lanzar el último error
        raise last_error or Exception("Todos los modelos :free fallaron")


# Instancia global (se inicializa con la API key del .env)
client: Optional[OpenRouterClient] = None


def get_openrouter_client() -> OpenRouterClient:
    """Obtiene o crea el cliente global de OpenRouter."""
    global client
    if client is None:
        # Leer API key - en producción usaría os.getenv
        import os
        api_key = os.getenv("OPENROUTER_API_KEY", "")
        client = OpenRouterClient(api_key)
    return client