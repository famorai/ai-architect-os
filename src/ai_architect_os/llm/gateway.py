import asyncio
import logging
import time
from ai_architect_os.llm.errors import (
    LLMGatewayError, ModelConfigurationError, ProviderRateLimitError,
    ProviderTimeoutError, ProviderUnavailableError,
)
from ai_architect_os.llm.providers import CompletionAdapter, LiteLLMAdapter, MockAdapter
from ai_architect_os.llm.registry import ModelRegistry, ModelProfile
from ai_architect_os.llm.schemas import GenerationRequest, GenerationResponse

logger = logging.getLogger(__name__)
RETRYABLE = (ProviderRateLimitError, ProviderTimeoutError, ProviderUnavailableError)

class LLMGateway:
    def __init__(self, registry: ModelRegistry, adapter: CompletionAdapter | None = None,
                 default_alias: str = "default", fallback_alias: str | None = None):
        self.registry, self.adapter = registry, adapter
        self.default_alias, self.fallback_alias = default_alias, fallback_alias

    async def generate(self, request: GenerationRequest) -> GenerationResponse:
        alias = request.model_alias or self.default_alias
        profile = self.registry.get(alias)
        try:
            return await self._generate_profile(request, profile, False)
        except RETRYABLE:
            fallback = self.fallback_alias or profile.fallback
            if not fallback or fallback == alias:
                raise
            fallback_profile = self.registry.get(fallback)
            logger.warning("LLM transient failure; fallback alias=%s", fallback)
            return await self._generate_profile(request, fallback_profile, True)

    async def _generate_profile(self, request: GenerationRequest, profile: ModelProfile,
                                fallback_used: bool) -> GenerationResponse:
        adapter = self.adapter or (MockAdapter() if profile.provider == "mock" else LiteLLMAdapter())
        max_tokens = min(request.max_output_tokens, profile.max_output_tokens)
        if max_tokens < 1:
            raise ModelConfigurationError("max_output_tokens must be positive")
        started = time.perf_counter()
        last_error = None
        for attempt in range(max(0, profile.max_retries) + 1):
            try:
                result = await asyncio.wait_for(
                    adapter.complete(profile, request.messages, request.temperature, max_tokens),
                    timeout=profile.timeout_seconds)
                return GenerationResponse(
                    content=result["content"], provider=profile.provider, model=profile.model,
                    model_alias=profile.alias, input_tokens=result.get("input_tokens"),
                    output_tokens=result.get("output_tokens"),
                    latency_ms=(time.perf_counter() - started) * 1000,
                    finish_reason=result.get("finish_reason"),
                    estimated_cost_usd=result.get("estimated_cost_usd"),
                    fallback_used=fallback_used)
            except asyncio.TimeoutError:
                last_error = ProviderTimeoutError("Gateway timeout reached")
            except RETRYABLE as exc:
                last_error = exc
            except LLMGatewayError:
                raise
            if attempt < profile.max_retries:
                await asyncio.sleep(min(0.2 * (2 ** attempt), 1.5))
        raise last_error
