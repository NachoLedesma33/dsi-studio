"""Cliente OpenRouter con array de fallback para modelos :free y soporte multimodal."""

from typing import List, Dict, Any, Optional
import httpx
import os

# Array de modelos :free en orden de fallback (especificado en la SDD)
FREE_MODELS: List[str] = [
    "nvidia/nemotron-3-ultra-550b-a55b:free",  # 1M contexto - razonamiento profundo
    "particle-ai/particle-1:free",  # Alta velocidad y JSON estricto
    "google/gemma-4-31b-it:free",  # 262K contexto - respaldo general
    "openrouter/free",  # Router automático ante 429/saturación
]

# Modelos multimodales para PDFs con imágenes/diagramas
MULTIMODAL_MODELS: List[str] = [
    "nvidia/nemotron-3.5-super-vl:free",
    "google/gemma-4-31b-it:free",
]

openrouter_base_url = "https://openrouter.ai/api/v1"


class OpenRouterClient:
    """Cliente para llamar a OpenRouter con fallback automático y multimodal."""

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

    def _call_model_with_retry(self, model: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Intenta llamar al modelo con reparación de JSON en caso de fallo."""
        try:
            return self._call_model(model, payload)
        except Exception as e:
            # En un caso real, aquí se intentaría json-repair
            # por ahora relanzamos el error
            raise e

    def get_response_structured(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,  # 0.0 para salida JSON determinista
        max_tokens: int = 4096,
        use_multimodal: bool = False,
    ) -> Dict[str, Any]:
        """
        Intenta responder usando el array de fallback :free.
        Retorna respuesta estructurada lista para validar contra AssistantTurnResponse.
        """
        # Seleccionar modelo: multimodal si se solicita y hay imágenes, sino normal
        if use_multimodal:
            model_queue = MULTIMODAL_MODELS
        else:
            model_queue = FREE_MODELS

        last_error = None
        for model in model_queue:
            try:
                result = self._call_model(model, {
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "response_format": {"type": "json_object"},
                })
                # Retornar la primera elección del mensaje
                if result and "choices" in result and len(result["choices"]) > 0:
                    return result["choices"][0]["message"]["content"]
                raise ValueError("Respuesta vacía del modelo")
            except Exception as e:
                last_error = e
                print(f"Modelo {model} falló, probando siguiente...")
                continue

        # Si todos los modelos fallaron, lanzar error con detalles
        raise last_error or Exception("Todos los modelos :free fallaron")

    def get_response_json(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 4096,
        use_multimodal: bool = False,
    ) -> Any:
        """
        Obtiene y parsea la respuesta JSON directa del modelo.
        Aplica json-repair si es necesario.
        """
        raw_content = self.get_response_structured(
            messages, temperature, max_tokens, use_multimodal
        )
        
        # Intentar parseo JSON directo
        import json
        try:
            return json.loads(raw_content)
        except json.JSONDecodeError:
            # Aplicar json-repair como fallback
            import json_repair
            try:
                return json_repair.repair_json(raw_content)
            except Exception:
                # Último recurso: intentar extraer JSON del texto
                import re
                json_match = re.search(r'\{.*\}', raw_content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                raise ValueError("No se pudo extraer JSON de la respuesta")


# Instancia global (se inicializa con la API key del .env)
client: Optional[OpenRouterClient] = None


def get_openrouter_client() -> OpenRouterClient:
    """Obtiene o crea el cliente global de OpenRouter."""
    global client
    if client is None:
        api_key = os.getenv("OPENROUTER_API_KEY", "")
        client = OpenRouterClient(api_key)
    return client