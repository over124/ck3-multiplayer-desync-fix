"""Release ZIP packaging for GitHub Releases."""

from __future__ import annotations

import zipfile
from pathlib import Path

from .config import ConstructorConfig, parse_descriptor


def package_release(config: ConstructorConfig) -> Path:
    """Build `dist/<zip_prefix>_v<version>.zip` from `mod_root`."""
    descriptor = parse_descriptor(config.mod_root / "descriptor.mod")
    version = descriptor.get("version", "0.0")
    config.dist_dir.mkdir(parents=True, exist_ok=True)
    archive_path = config.dist_dir / f"{config.zip_prefix}_v{version}.zip"

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(config.mod_root.rglob("*")):
            if file_path.is_file():
                arcname = file_path.relative_to(config.mod_root).as_posix()
                zf.write(file_path, arcname=arcname)

    return archive_path
