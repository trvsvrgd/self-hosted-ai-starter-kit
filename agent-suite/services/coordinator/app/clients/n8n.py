import os
from typing import Any, Dict, Optional

import httpx


class N8nClient:
    def __init__(self) -> None:
        self.base_url = os.getenv("N8N_BASE_URL", "http://n8n:5678")
        self.webhook_url = os.getenv("N8N_WEBHOOK_URL", "")

    async def dispatch_task(self, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not self.webhook_url:
            return None

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.webhook_url, json=payload)
            response.raise_for_status()
            try:
                return response.json()
            except ValueError:
                return {"raw": response.text}
