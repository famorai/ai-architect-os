import asyncio
import logging
import time

from ai_architect_os.llm.errors import (
    LLMGatewayError,
    ModelConfigurationError,
    ProviderRateLimitError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from ai_architect_os.llm.providers import (
    CompletionAdapter,
    LiteLLMAdapter,
    MockAdapter,
)
from ai_architect_os.llm.registry import ModelProfile, ModelRegistry
from ai_architect_os.llm.schemas import GenerationRequest, GenerationResponse

logger = logging.getLogger(__name__)

RETRYABLE = (
    ProviderRateLimitError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)


class LLMGateway:
    """
    LLM gateway with retry and chained fallback support.

    Fallback resolution:
      1. The global fallback_alias overrides the primary profile fallback,
         when configured.
      2. Subsequent fallback transitions follow each profile's YAML fallback.
      3. Only transient provider errors trigger fallback.
      4. Previously attempted aliases are never called again.
      5. max_fallback_hops limits the number of provider transitions.
    """

    def __init__(
        self,
        registry: ModelRegistry,
        adapter: CompletionAdapter | None = None,
        default_alias: str = "default",
        fallback_alias: str | None = None,
        max_fallback_hops: int = 8,
    ):
        if max_fallback_hops < 0:
            raise ValueError("max_fallback_hops cannot be negative")

        self.registry = registry
        self.adapter = adapter
        self.default_alias = default_alias
        self.fallback_alias = fallback_alias
        self.max_fallback_hops = max_fallback_hops

    async def generate(
        self,
        request: GenerationRequest,
    ) -> GenerationResponse:
        alias = request.model_alias or self.default_alias
        profile = self.registry.get(alias)

        attempted_aliases = {profile.alias}
        fallback_hops = 0
        fallback_used = False

        while True:
            try:
                return await self._generate_profile(
                    request=request,
                    profile=profile,
                    fallback_used=fallback_used,
                )

            except RETRYABLE as exc:
                # No more fallback transitions are permitted.
                if fallback_hops >= self.max_fallback_hops:
                    logger.error(
                        "LLM fallback limit reached; alias=%s hops=%s",
                        profile.alias,
                        fallback_hops,
                    )
                    raise

                # The global fallback overrides only the first transition.
                if fallback_hops == 0 and self.fallback_alias:
                    next_alias = self.fallback_alias
                else:
                    next_alias = profile.fallback

                if not next_alias:
                    logger.error(
                        "LLM provider failed and no fallback is configured; alias=%s error=%s",
                        profile.alias,
                        type(exc).__name__,
                    )
                    raise

                # Prevent cycles and repeated provider calls.
                if next_alias in attempted_aliases:
                    logger.error(
                        "LLM fallback cycle detected; current=%s next=%s",
                        profile.alias,
                        next_alias,
                    )
                    raise

                # registry.get validates that the next profile exists,
                # is enabled and has the required configuration.
                next_profile = self.registry.get(next_alias)

                logger.warning(
                    "LLM transient failure; current_alias=%s next_alias=%s error=%s",
                    profile.alias,
                    next_alias,
                    type(exc).__name__,
                )

                attempted_aliases.add(next_profile.alias)
                profile = next_profile
                fallback_hops += 1
                fallback_used = True

    async def _generate_profile(
        self,
        request: GenerationRequest,
        profile: ModelProfile,
        fallback_used: bool,
    ) -> GenerationResponse:
        adapter = self.adapter or (
            MockAdapter() if profile.provider == "mock" else LiteLLMAdapter()
        )

        max_tokens = min(
            request.max_output_tokens,
            profile.max_output_tokens,
        )

        if max_tokens < 1:
            raise ModelConfigurationError("max_output_tokens must be positive")

        retries = max(0, profile.max_retries)
        started = time.perf_counter()
        last_error: LLMGatewayError | None = None

        for attempt in range(retries + 1):
            try:
                result = await asyncio.wait_for(
                    adapter.complete(
                        profile,
                        request.messages,
                        request.temperature,
                        max_tokens,
                    ),
                    timeout=profile.timeout_seconds,
                )

                return GenerationResponse(
                    content=result["content"],
                    provider=profile.provider,
                    model=profile.model,
                    model_alias=profile.alias,
                    input_tokens=result.get("input_tokens"),
                    output_tokens=result.get("output_tokens"),
                    latency_ms=(time.perf_counter() - started) * 1000,
                    finish_reason=result.get("finish_reason"),
                    estimated_cost_usd=result.get("estimated_cost_usd"),
                    fallback_used=fallback_used,
                )

            except TimeoutError:
                last_error = ProviderTimeoutError("Gateway timeout reached")

            except RETRYABLE as exc:
                last_error = exc

            except LLMGatewayError:
                # Authentication, configuration and request errors
                # must not trigger retries or provider fallback.
                raise

            if attempt < retries:
                delay = min(0.2 * (2**attempt), 1.5)

                logger.warning(
                    "LLM retry scheduled; alias=%s attempt=%s max_retries=%s delay_seconds=%.2f",
                    profile.alias,
                    attempt + 1,
                    retries,
                    delay,
                )

                await asyncio.sleep(delay)

        if last_error is not None:
            raise last_error

        raise LLMGatewayError(
            f"Provider execution failed without a normalized error: {profile.alias}"
        )
