import pytest
from ai_architect_os.llm.errors import ProviderRateLimitError, ProviderAuthenticationError
from ai_architect_os.llm.gateway import LLMGateway
from ai_architect_os.llm.registry import ModelProfile, ModelRegistry
from ai_architect_os.llm.schemas import GenerationRequest, Message

def profile(alias="default", provider="mock", fallback=None, retries=0):
    return ModelProfile(alias, provider, "mock-model", "test-key", True, 2, retries,
                        1000, ("chat",), fallback)

class FakeAdapter:
    def __init__(self, outcomes): self.outcomes, self.calls = list(outcomes), []
    async def complete(self, profile, messages, temperature, max_output_tokens):
        self.calls.append(profile.alias)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception): raise outcome
        return outcome

def ok(content="ok"):
    return {"content": content, "input_tokens": 10, "output_tokens": 5,
            "finish_reason": "stop", "estimated_cost_usd": None}

def req(alias="default"):
    return GenerationRequest([Message("user", "hello")], model_alias=alias)

@pytest.mark.asyncio
async def test_normalizes_response():
    gateway = LLMGateway(ModelRegistry({"default": profile()}), FakeAdapter([ok("hello")]))
    result = await gateway.generate(req())
    assert result.content == "hello" and result.input_tokens == 10
    assert result.fallback_used is False

@pytest.mark.asyncio
async def test_retries_transient_error():
    adapter = FakeAdapter([ProviderRateLimitError("busy"), ok("recovered")])
    gateway = LLMGateway(ModelRegistry({"default": profile(retries=1)}), adapter)
    result = await gateway.generate(req())
    assert result.content == "recovered" and adapter.calls == ["default", "default"]

@pytest.mark.asyncio
async def test_fallback_after_retries():
    registry = ModelRegistry({"primary": profile("primary", "gemini", "secondary"),
                              "secondary": profile("secondary", "groq")})
    adapter = FakeAdapter([ProviderRateLimitError("busy"), ok("fallback")])
    result = await LLMGateway(registry, adapter, default_alias="primary").generate(req("primary"))
    assert result.model_alias == "secondary" and result.fallback_used

@pytest.mark.asyncio
async def test_auth_error_does_not_fallback():
    registry = ModelRegistry({"primary": profile("primary", "gemini", "secondary"),
                              "secondary": profile("secondary", "groq")})
    adapter = FakeAdapter([ProviderAuthenticationError("bad key")])
    with pytest.raises(ProviderAuthenticationError):
        await LLMGateway(registry, adapter, default_alias="primary").generate(req("primary"))
    assert adapter.calls == ["primary"]
