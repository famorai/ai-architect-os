from typing import Any, Protocol

from ai_architect_os.llm.errors import (
    ProviderAuthenticationError,
    ProviderRateLimitError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from ai_architect_os.llm.registry import ModelProfile
from ai_architect_os.llm.schemas import Message


class CompletionAdapter(Protocol):
    async def complete(
        self,
        profile: ModelProfile,
        messages: list[Message],
        temperature: float,
        max_output_tokens: int,
    ) -> dict[str, Any]: ...


class MockAdapter:
    async def complete(self, profile, messages, temperature, max_output_tokens):
        last_user = next((m.content for m in reversed(messages) if m.role == "user"), "")
        return {
            "content": f"[MOCK:{profile.alias}] Solicitação recebida: {last_user}",
            "input_tokens": None,
            "output_tokens": None,
            "finish_reason": "stop",
            "estimated_cost_usd": 0.0,
        }


def _supports_temperature(profile: ModelProfile) -> bool:
    """Gemini 3.x: omit sampling parameters and let the model use native defaults."""
    model_id = profile.model.lower().split("/")[-1]
    return not (profile.provider == "gemini" and model_id.startswith("gemini-3"))


class LiteLLMAdapter:
    async def complete(self, profile, messages, temperature, max_output_tokens):
        try:
            from litellm import acompletion
        except ImportError as exc:
            raise ProviderRequestError(
                'LiteLLM não instalado. Execute: pip install -e ".[gateway]"'
            ) from exc

        request_params = {
            "model": profile.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "api_key": profile.api_key,
            "max_tokens": min(max_output_tokens, profile.max_output_tokens),
            "timeout": profile.timeout_seconds,
            "num_retries": 0,
        }

        # Gemini 3.x deprecates temperature/top_p/top_k. Do not send temperature.
        if _supports_temperature(profile):
            request_params["temperature"] = temperature

        try:
            result = await acompletion(**request_params)
            choice = result.choices[0]
            usage = getattr(result, "usage", None)
            hidden = getattr(result, "_hidden_params", {}) or {}
            return {
                "content": choice.message.content or "",
                "input_tokens": getattr(usage, "prompt_tokens", None),
                "output_tokens": getattr(usage, "completion_tokens", None),
                "finish_reason": getattr(choice, "finish_reason", None),
                "estimated_cost_usd": hidden.get("response_cost"),
            }
        except Exception as exc:
            name, message = type(exc).__name__.lower(), str(exc).lower()
            if "authentication" in name or "permission" in name or "invalid api key" in message:
                raise ProviderAuthenticationError("Provider authentication failed") from exc
            if "ratelimit" in name or "rate_limit" in name:
                raise ProviderRateLimitError("Provider rate limit reached") from exc
            if "timeout" in name:
                raise ProviderTimeoutError("Provider request timed out") from exc
            if any(x in name for x in ("connection", "serviceunavailable", "internalserver")):
                raise ProviderUnavailableError("Provider is temporarily unavailable") from exc
            raise ProviderRequestError(f"Provider request failed ({type(exc).__name__})") from exc
