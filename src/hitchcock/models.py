"""Independent model settings for internal roles and the coding worker."""
import os
from pathlib import Path
import re
import tomllib

from .protocol import Failure, require
from .runtime import ROOT


CONFIG = ROOT / "configs/models.toml"
TEMPLATE = ROOT / "configs/models.example.toml"
DEEPSEEK = "https://api.deepseek.com"


def validate_model(model: str, endpoint: str) -> None:
    require(isinstance(model, str) and re.fullmatch(r"[a-zA-Z0-9._:/-]{1,128}", model)
            and isinstance(endpoint, str)
            and (endpoint == DEEPSEEK or (re.fullmatch(r"http://127\.0\.0\.1:[0-9]{1,5}/v1", endpoint)
            and 0 < int(endpoint.split(":")[-1].split("/")[0]) <= 65535)), "MODEL_CONFIG")


def _profiles(path: Path | None = None) -> dict:
    path = path or (CONFIG if CONFIG.exists() else TEMPLATE)
    try:
        return tomllib.loads(path.read_text())
    except (OSError, ValueError):
        raise Failure("MODEL_CONFIG", "Cannot read model configuration") from None


def _profile(role: str, path: Path | None = None) -> dict:
    require(role in ("director", "prop", "openhands"), "MODEL_CONFIG")
    profile = _profiles(path).get(role)
    require(isinstance(profile, dict) and set(profile) - {"api_key_env", "api_key"} == {"model", "base_url"},
            "MODEL_CONFIG")
    return profile


def api_key(role: str, path: Path | None = None) -> str | None:
    profile = _profile(role, path)
    name = profile.get("api_key_env", f"HITCHCOCK_{role.upper()}_API_KEY")
    require(isinstance(name, str) and (not name or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name)),
            "MODEL_CONFIG")
    key = os.getenv(name) if name else None
    # Never forward a file credential to an endpoint substituted at runtime.
    override = os.getenv(f"HITCHCOCK_{role.upper()}_BASE_URL", profile["base_url"])
    if key is None and override == profile["base_url"] and override:
        key = profile.get("api_key")
    if not key:
        return None
    require(isinstance(key, str) and re.fullmatch(r"[!-~]+", key), "MODEL_CONFIG")
    return key


def configured_key(role: str) -> str | None:
    key = api_key(role)
    if not key and settings(role)[1] == DEEPSEEK:
        raise Failure("MODEL_UNAVAILABLE", f"Missing {role} API key")
    return key


def openhands_env() -> dict[str, str]:
    key = configured_key("openhands")
    return {"HITCHCOCK_WORKER_API_KEY": key} if key else {}


def settings(role: str, path: Path | None = None) -> tuple[str, str]:
    profile = _profile(role, path)
    prefix = f"HITCHCOCK_{role.upper()}_"
    model = os.getenv(prefix + "MODEL", profile["model"])
    url = os.getenv(prefix + "BASE_URL", profile["base_url"])
    # The original pair belonged exclusively to the OpenHands adapter.
    if role == "openhands" and not (model or url) and not any(
            prefix + key in os.environ for key in ("MODEL", "BASE_URL")):
        model, url = os.getenv("HITCHCOCK_MODEL"), os.getenv("HITCHCOCK_BASE_URL")
    if not model or not url:
        raise Failure("MODEL_UNAVAILABLE", f"Configure model and base_url in configs/models.toml [{role}]")
    validate_model(model, url)
    return model, url


def internal_model(role: str = "director"):
    require(role in ("prop", "director"), "MODEL_CONFIG")
    if role == "prop" and "prop" not in _profiles():
        role = "director"
    model, url = settings(role)
    from strands.models.llamacpp import LlamaCppModel

    # Strands appends /v1/chat/completions to the server origin.
    key = configured_key(role)

    class DeepSeekModel(LlamaCppModel):
        def _format_request(self, *args, **kwargs):
            request = super()._format_request(*args, **kwargs)
            # include_usage makes DeepSeek emit usage=null on tool deltas.
            # Strands 1.70 treats any chunk carrying usage as metadata only.
            request.pop("stream_options", None)
            for message in request["messages"]:
                if message["role"] == "tool":
                    message["content"] = "\n".join(part["text"] for part in message["content"])
            request["thinking"] = {"type": "disabled"}
            return request

    provider_type = DeepSeekModel if url == DEEPSEEK else LlamaCppModel
    provider = provider_type(model_id=model, base_url=url.removesuffix("/v1"))
    if key:
        provider.client.headers["Authorization"] = f"Bearer {key}"
    return provider
