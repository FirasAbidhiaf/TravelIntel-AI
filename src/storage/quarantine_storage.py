import json

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


class QuarantineStorage:

    def __init__(self, base_dir: str | Path):

        self.base_dir = Path(base_dir)

    def save(
        self,
        rejected_offers: list[dict]
    ) -> Path | None:

        if not rejected_offers:
            return None

        now = datetime.now(timezone.utc)

        quarantine_dir = (
            self.base_dir /
            now.strftime("%Y-%m-%d")
        )

        quarantine_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        batch_id = uuid4().hex

        timestamp = now.strftime("%H%M%S_%f")

        destination = quarantine_dir / (
            f"{timestamp}_{batch_id}.json"
        )

        payload = {
            "batch_id": batch_id,
            "created_at": now.isoformat(),
            "rejected_count": len(rejected_offers),
            "records": rejected_offers
        }

        with destination.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                payload,
                file,
                indent=4,
                ensure_ascii=False
            )

        return destination
