import asyncio

import pytest

from ai_architect_os.llm.errors import (
    LLMGatewayError,
    ProviderAuthenticationError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)
from ai_architect_os.llm.gateway import LLMGateway
from ai_architect_os.llm.registry import ModelProfile, ModelRegistry
from ai_architect_os.llm.schemas import GenerationRequest, Message


def profile(
    alias="default",
    provider="mock",
    fallback=None,
    retries=0,
    timeout=2,
):
    return ModelProfile(
        alias,
        provider,
        f"{provider}-model",
        "test-key",
        True,
        timeout,
        retries,
        1000,
        ("chat",),
        fallback,
    )


class FakeAdapter:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = []

    async def complete(
        self,
        profile,
        messages,
        temperature,
        max_output_tokens,
    ):
        self.calls.append(profile.alias)

        if not self.outcomes:
            raise AssertionError("FakeAdapter received an unexpected provider call")

        outcome = self.outcomes.pop(0)

        if isinstance(outcome, Exception):
            raise outcome

        return outcome


def ok(content="ok"):
    return {
        "content": content,
        "input_tokens": 10,
        "output_tokens": 5,
        "finish_reason": "stop",
        "estimated_cost_usd": None,
    }


def req(alias="default"):
    return GenerationRequest(
        [Message("user", "hello")],
        model_alias=alias,
    )


@pytest.mark.asyncio
async def test_normalizes_response():
    adapter = FakeAdapter([ok("hello")])
    gateway = LLMGateway(
        ModelRegistry({"default": profile()}),
        adapter,
    )

    result = await gateway.generate(req())

    assert result.content == "hello"
    assert result.input_tokens == 10
    assert result.output_tokens == 5
    assert result.provider == "mock"
    assert result.model_alias == "default"
    assert result.fallback_used is False
    assert adapter.calls == ["default"]


@pytest.mark.asyncio
async def test_retries_transient_error():
    adapter = FakeAdapter(
        [
            ProviderRateLimitError("busy"),
            ok("recovered"),
        ]
    )

    gateway = LLMGateway(
        ModelRegistry(
            {
                "default": profile(retries=1),
            }
        ),
        adapter,
    )

    result = await gateway.generate(req())

    assert result.content == "recovered"
    assert adapter.calls == ["default", "default"]
    assert result.fallback_used is False


@pytest.mark.asyncio
async def test_fallback_after_retries():
    registry = ModelRegistry(
        {
            "primary": profile(
                "primary",
                "gemini",
                "secondary",
                retries=1,
            ),
            "secondary": profile("secondary", "groq"),
        }
    )

    adapter = FakeAdapter(
        [
            ProviderRateLimitError("busy"),
            ProviderUnavailableError("still unavailable"),
            ok("fallback"),
        ]
    )

    result = await LLMGateway(
        registry,
        adapter,
        default_alias="primary",
    ).generate(req("primary"))

    assert result.model_alias == "secondary"
    assert result.provider == "groq"
    assert result.fallback_used is True
    assert adapter.calls == [
        "primary",
        "primary",
        "secondary",
    ]


@pytest.mark.asyncio
async def test_chained_fallback_primary_secondary_tertiary():
    registry = ModelRegistry(
        {
            "gemini": profile(
                "gemini",
                "gemini",
                "groq",
            ),
            "groq": profile(
                "groq",
                "groq",
                "openrouter",
            ),
            "openrouter": profile(
                "openrouter",
                "openrouter",
            ),
        }
    )

    adapter = FakeAdapter(
        [
            ProviderRateLimitError("Gemini rate limit"),
            ProviderUnavailableError("Groq unavailable"),
            ok("OpenRouter response"),
        ]
    )

    result = await LLMGateway(
        registry,
        adapter,
        default_alias="gemini",
    ).generate(req("gemini"))

    assert result.content == "OpenRouter response"
    assert result.provider == "openrouter"
    assert result.model_alias == "openrouter"
    assert result.fallback_used is True

    assert adapter.calls == [
        "gemini",
        "groq",
        "openrouter",
    ]


@pytest.mark.asyncio
async def test_global_fallback_overrides_only_first_transition():
    registry = ModelRegistry(
        {
            "primary": profile(
                "primary",
                "gemini",
                "tertiary",
            ),
            "secondary": profile(
                "secondary",
                "groq",
                "tertiary",
            ),
            "tertiary": profile(
                "tertiary",
                "openrouter",
            ),
        }
    )

    adapter = FakeAdapter(
        [
            ProviderRateLimitError("primary failure"),
            ProviderUnavailableError("secondary failure"),
            ok("tertiary response"),
        ]
    )

    result = await LLMGateway(
        registry,
        adapter,
        default_alias="primary",
        fallback_alias="secondary",
    ).generate(req("primary"))

    assert result.model_alias == "tertiary"
    assert result.fallback_used is True

    assert adapter.calls == [
        "primary",
        "secondary",
        "tertiary",
    ]


@pytest.mark.asyncio
async def test_auth_error_does_not_fallback():
    registry = ModelRegistry(
        {
            "primary": profile(
                "primary",
                "gemini",
                "secondary",
            ),
            "secondary": profile("secondary", "groq"),
        }
    )

    adapter = FakeAdapter(
        [
            ProviderAuthenticationError("bad key"),
        ]
    )

    gateway = LLMGateway(
        registry,
        adapter,
        default_alias="primary",
    )

    with pytest.raises(ProviderAuthenticationError):
        await gateway.generate(req("primary"))

    assert adapter.calls == ["primary"]


@pytest.mark.asyncio
async def test_request_error_does_not_fallback():
    registry = ModelRegistry(
        {
            "primary": profile(
                "primary",
                "gemini",
                "secondary",
            ),
            "secondary": profile("secondary", "groq"),
        }
    )

    adapter = FakeAdapter(
        [
            LLMGatewayError("invalid request"),
        ]
    )

    gateway = LLMGateway(
        registry,
        adapter,
        default_alias="primary",
    )

    with pytest.raises(LLMGatewayError):
        await gateway.generate(req("primary"))

    assert adapter.calls == ["primary"]


@pytest.mark.asyncio
async def test_fallback_cycle_is_detected():
    registry = ModelRegistry(
        {
            "primary": profile(
                "primary",
                "gemini",
                "secondary",
            ),
            "secondary": profile(
                "secondary",
                "groq",
                "primary",
            ),
        }
    )

    adapter = FakeAdapter(
        [
            ProviderRateLimitError("primary failure"),
            ProviderUnavailableError("secondary failure"),
        ]
    )

    gateway = LLMGateway(
        registry,
        adapter,
        default_alias="primary",
    )

    with pytest.raises(ProviderUnavailableError):
        await gateway.generate(req("primary"))

    assert adapter.calls == ["primary", "secondary"]


@pytest.mark.asyncio
async def test_fallback_limit_is_respected():
    registry = ModelRegistry(
        {
            "primary": profile(
                "primary",
                "gemini",
                "secondary",
            ),
            "secondary": profile(
                "secondary",
                "groq",
                "tertiary",
            ),
            "tertiary": profile("tertiary", "openrouter"),
        }
    )

    adapter = FakeAdapter(
        [
            ProviderRateLimitError("primary failure"),
            ProviderUnavailableError("secondary failure"),
        ]
    )

    gateway = LLMGateway(
        registry,
        adapter,
        default_alias="primary",
        max_fallback_hops=1,
    )

    with pytest.raises(ProviderUnavailableError):
        await gateway.generate(req("primary"))

    assert adapter.calls == ["primary", "secondary"]


@pytest.mark.asyncio
async def test_no_fallback_when_max_hops_is_zero():
    registry = ModelRegistry(
        {
            "primary": profile(
                "primary",
                "gemini",
                "secondary",
            ),
            "secondary": profile("secondary", "groq"),
        }
    )

    adapter = FakeAdapter(
        [
            ProviderRateLimitError("primary failure"),
        ]
    )

    gateway = LLMGateway(
        registry,
        adapter,
        default_alias="primary",
        max_fallback_hops=0,
    )

    with pytest.raises(ProviderRateLimitError):
        await gateway.generate(req("primary"))

    assert adapter.calls == ["primary"]


@pytest.mark.asyncio
async def test_timeout_is_normalized_and_fallback_is_used():
    class TimeoutAdapter:
        def __init__(self):
            self.calls = []

        async def complete(
            self,
            profile,
            messages,
            temperature,
            max_output_tokens,
        ):
            self.calls.append(profile.alias)

            if profile.alias == "primary":
                await asyncio.sleep(0.1)

            return ok("fallback response")

    registry = ModelRegistry(
        {
            "primary": profile(
                "primary",
                "gemini",
                "secondary",
                timeout=0.01,
            ),
            "secondary": profile(
                "secondary",
                "groq",
                timeout=2,
            ),
        }
    )

    adapter = TimeoutAdapter()

    result = await LLMGateway(
        registry,
        adapter,
        default_alias="primary",
    ).generate(req("primary"))

    assert result.content == "fallback response"
    assert result.model_alias == "secondary"
    assert result.fallback_used is True
    assert adapter.calls == ["primary", "secondary"]


def test_negative_fallback_limit_is_rejected():
    with pytest.raises(ValueError):
        LLMGateway(
            ModelRegistry({"default": profile()}),
            max_fallback_hops=-1,
        )
