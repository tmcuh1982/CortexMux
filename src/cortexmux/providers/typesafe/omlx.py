"""Serve decision requests through oMLX's resident decision engine."""

from typing import Any

from cortexmux.core.exceptions import ProviderResponseError
from cortexmux.providers.mlx.client import MLXClient


class OmlxDecisionClient(MLXClient):
    """Use the configured Studio HTTP origin and its inference credentials."""

    async def list_models(self) -> dict[str, Any]:
        """Return the native decision models advertised in oMLX's catalog."""
        catalog = (await self._json_request("GET", "/models")).get("data")
        if not isinstance(catalog, list) or not all(isinstance(m, dict) for m in catalog):
            raise ProviderResponseError("Invalid oMLX model catalog.", provider="typesafe")
        return {
            "models": [{"name": m.get("id")} for m in catalog if m.get("model_type") == "decision"]
        }
