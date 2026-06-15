"""Config-driven provider registry.

Replaces any hard-coded vendor model names, endpoints, or key-loading. Every
model the harness can talk to is declared in config/providers.yaml (copied from
config/providers.example.yaml); keys are read from named environment variables at
runtime and never written to disk or printed. The harness speaks the
OpenAI-compatible chat-completions interface, so one client class reaches any
conforming endpoint.

A provider entry yields a `ModelClient` carrying everything the agent loop needs:
the OpenAI-compatible client, the model id to send, and the per-endpoint quirks
(whether `temperature` is accepted, the token cap) expressed as data rather than
as `if "vendor" in name` branches in the harness.
"""
from __future__ import annotations
import os
from dataclasses import dataclass, field
from openai import OpenAI

try:
    import yaml
except ImportError as e:  # pragma: no cover
    raise SystemExit("PyYAML is required: pip install -r requirements.txt") from e


@dataclass
class ModelClient:
    key: str                 # the label you pass to --model and that labels results
    client: OpenAI
    model_id: str            # the identifier the endpoint expects
    accepts_temperature: bool = True
    max_tokens: int = 4096
    extra: dict = field(default_factory=dict)


def _load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_providers(path: str = "config/providers.yaml") -> tuple[dict, dict]:
    """Return (models_by_key, defaults). Raises a clear error if unconfigured."""
    if not os.path.exists(path):
        raise SystemExit(
            f"Provider config not found at {path}.\n"
            "Copy config/providers.example.yaml to config/providers.yaml and fill "
            "in your models (the real file is git-ignored)."
        )
    cfg = _load_yaml(path)
    return cfg.get("models", {}) or {}, cfg.get("defaults", {}) or {}


def make_client(key: str, spec: dict) -> ModelClient:
    """Build one ModelClient from a provider-registry entry. The API key VALUE is
    read from the named env var at call time — never from the YAML, never logged."""
    env = spec.get("api_key_env")
    if not env:
        raise SystemExit(f"Model '{key}': missing required 'api_key_env'.")
    api_key = os.environ.get(env)
    if not api_key:
        raise SystemExit(
            f"Model '{key}': environment variable {env} is not set. "
            "Export your key into that variable before running."
        )
    kwargs = {"api_key": api_key}
    if spec.get("base_url"):
        kwargs["base_url"] = spec["base_url"]
    return ModelClient(
        key=key,
        client=OpenAI(**kwargs),
        model_id=spec.get("model_id", key),
        accepts_temperature=bool(spec.get("accepts_temperature", True)),
        max_tokens=int(spec.get("max_tokens", 4096)),
    )


def make_clients(keys: list[str] | None = None,
                 path: str = "config/providers.yaml") -> dict[str, ModelClient]:
    """Build clients for the requested model keys (or all configured if None)."""
    models, _defaults = load_providers(path)
    wanted = keys if keys is not None else list(models.keys())
    out: dict[str, ModelClient] = {}
    for k in wanted:
        if k not in models:
            raise SystemExit(
                f"Model '{k}' is not in {path}. Configured models: "
                f"{', '.join(models) or '(none)'}."
            )
        out[k] = make_client(k, models[k])
    return out
