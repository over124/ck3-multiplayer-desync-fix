"""Guarded live deployment from the repo mod/ folder to the Paradox CK3 mod folder."""

from __future__ import annotations

import shutil
from pathlib import Path

from .config import ConstructorConfig


def build_outer_mod_content(descriptor_path: Path, folder_name: str) -> str:
    """Generate the outer `<Mod Name>.mod` file Paradox Launcher expects in `CK3/mod/`."""
    lines = [
        line
        for line in descriptor_path.read_text(encoding="utf-8-sig").splitlines()
        if not line.strip().startswith("path=")
    ]
    lines.append(f'path="mod/{folder_name}"')
    return "\n".join(lines) + "\n"


def sync_mod(config: ConstructorConfig, *, clean: bool = True) -> tuple[Path, Path | None]:
    """Mirror `mod_root` to `deploy_target` and optionally write the outer `.mod` file."""
    if config.deploy_target is None:
        raise ValueError(
            "No [deploy].target configured. Copy constructor.local.example.toml to "
            "constructor.local.toml and set your Paradox CK3 mod folder path."
        )

    target = config.deploy_target
    if not config.mod_root.is_dir():
        raise FileNotFoundError(f"Source mod folder not found: {config.mod_root}")

    if clean and target.exists():
        shutil.rmtree(target)

    # Copy file contents directly without copystat/chmod so deploying from WSL
    # to Windows NTFS (/mnt/c/...) never fails with EPERM.
    target.mkdir(parents=True, exist_ok=True)
    for src_path in sorted(config.mod_root.rglob("*")):
        rel = src_path.relative_to(config.mod_root)
        dst_path = target / rel
        if src_path.is_dir():
            dst_path.mkdir(parents=True, exist_ok=True)
        elif src_path.is_file():
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src_path, dst_path)

    outer_path: Path | None = None
    if config.write_outer_mod_file:
        descriptor = config.mod_root / "descriptor.mod"
        outer_path = target.parent / config.outer_mod_filename
        outer_path.write_text(
            build_outer_mod_content(descriptor, target.name),
            encoding="utf-8",
        )

    return target, outer_path
