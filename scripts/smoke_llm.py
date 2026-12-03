import asyncio

from ai_architect_os.config import settings
from ai_architect_os.llm.gateway import LLMGateway
from ai_architect_os.llm.registry import ModelRegistry
from ai_architect_os.llm.schemas import GenerationRequest, Message


async def main():
    registry = ModelRegistry.from_yaml(settings.llm_registry_path)
    gateway = LLMGateway(
        registry,
        default_alias=settings.llm_model_alias,
        fallback_alias=settings.llm_fallback_alias or None,
    )
    result = await gateway.generate(
        GenerationRequest(
            messages=[Message("user", "Responda em português: gateway operacional?")],
            model_alias=settings.llm_model_alias,
            mission_id="phase-1-smoke-test",
            temperature=settings.llm_temperature,
            max_output_tokens=settings.llm_max_output_tokens,
        )
    )
    print(f"provider={result.provider}")
    print(f"model_alias={result.model_alias}")
    print(f"fallback_used={result.fallback_used}")
    print(f"latency_ms={result.latency_ms:.1f}")
    print(f"content={result.content}")


if __name__ == "__main__":
    asyncio.run(main())
