import os
import re
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv

from ai_architect_os.llm.errors import ModelConfigurationError

_ENV_PATTERN = re.compile(r"\$\{([A-Z0-9_]+)\}")


@dataclass(frozen=True)
class ModelProfile:
    alias: str
    provider: str
    model: str
    api_key: str | None
    enabled: bool
    timeout_seconds: int
    max_retries: int
    max_output_tokens: int
    capabilities: tuple[str, ...]
    fallback: str | None


class ModelRegistry:
    def __init__(self, profiles: dict[str, ModelProfile]):
        self._profiles = profiles

    @classmethod
    def from_yaml(cls, path: str | Path) -> "ModelRegistry":
        # Load local .env without overwriting variables already exported by the shell.
        load_dotenv(override=False)

        file_path = Path(path)
        if not file_path.is_file():
            raise ModelConfigurationError(f"Model registry not found: {file_path}")

        try:
            raw = yaml.safe_load(file_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            raise ModelConfigurationError("Invalid YAML in model registry") from exc

        profiles: dict[str, ModelProfile] = {}
        for alias, item in (raw.get("models") or {}).items():
            model = _expand_env(str(item.get("model", "")))
            provider = str(item.get("provider", "")).strip().lower()
            key_env = item.get("api_key_env")
            api_key = os.getenv(str(key_env)) if key_env else None

            profiles[alias] = ModelProfile(
                alias=alias,
                provider=provider,
                model=model,
                api_key=api_key,
                enabled=bool(item.get("enabled", True)),
                timeout_seconds=int(item.get("timeout_seconds", 45)),
                max_retries=int(item.get("max_retries", 1)),
                max_output_tokens=int(item.get("max_output_tokens", 2048)),
                capabilities=tuple(item.get("capabilities") or ()),
                fallback=item.get("fallback"),
            )

        return cls(profiles)

    def get(self, alias: str) -> ModelProfile:
        profile = self._profiles.get(alias)
        if profile is None:
            raise ModelConfigurationError(f"Unknown model alias: {alias}")
        if not profile.enabled:
            raise ModelConfigurationError(f"Model alias is disabled: {alias}")
        if not profile.model or "${" in profile.model:
            raise ModelConfigurationError(
                f"Model ID for alias '{alias}' is not configured. "
                "Set its model environment variable."
            )
        if profile.provider != "mock" and not profile.api_key:
            raise ModelConfigurationError(
                f"Missing API key for alias '{alias}'. Configure its provider key in .env."
            )
        return profile

    def aliases(self) -> list[str]:
        return sorted(self._profiles)


def _expand_env(value: str) -> str:
    return _ENV_PATTERN.sub(
        lambda match: os.getenv(match.group(1), match.group(0)),
        value,
    )
