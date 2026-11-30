from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4
import shutil


class RawStorage:

    def __init__(self, base_dir: str | Path):
        self.base_dir = Path(base_dir)

    def save(self, supplier: str, source_file: str | Path) -> Path:

        source_file = Path(source_file)

        now = datetime.now(timezone.utc)

        supplier_dir = (
            self.base_dir
            / supplier
            / now.strftime("%Y-%m-%d")
        )

        supplier_dir.mkdir(parents=True, exist_ok=True)

        timestamp = now.strftime("%H%M%S_%f")

        file_name = (
            f"{timestamp}_{uuid4().hex}{source_file.suffix}"
        )

        destination = supplier_dir / file_name

        shutil.copyfile(source_file, destination)

        return destination
