"""Steam Workshop publishing via Valve's official `steamcmd` CLI."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from .config import ConstructorConfig, parse_descriptor


def _escape_vdf(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def build_workshop_vdf(
    *,
    app_id: str,
    published_file_id: str,
    content_folder: Path,
    preview_file: Path,
    changenote: str,
) -> str:
    """Build a SteamCMD `workshopitem` VDF manifest."""
    lines = [
        '"workshopitem"',
        "{",
        f'\t"appid"\t\t"{_escape_vdf(app_id)}"',
        f'\t"publishedfileid"\t\t"{_escape_vdf(published_file_id)}"',
        f'\t"contentfolder"\t\t"{_escape_vdf(str(content_folder))}"',
        f'\t"previewfile"\t\t"{_escape_vdf(str(preview_file))}"',
        f'\t"changenote"\t\t"{_escape_vdf(changenote)}"',
        "}",
        "",
    ]
    return "\n".join(lines)


def publish_to_steam(
    config: ConstructorConfig,
    *,
    changenote: str,
    dry_run: bool = False,
) -> tuple[Path, int]:
    """Generate the Workshop VDF manifest and invoke `steamcmd` to upload."""
    descriptor = parse_descriptor(config.mod_root / "descriptor.mod")
    app_id = config.steam_app_id or "1158310"
    published_file_id = config.steam_published_file_id or descriptor.get("remote_file_id")
    if not published_file_id:
        raise ValueError("Missing Steam Workshop published_file_id in constructor.toml / descriptor.mod.")

    preview_file = config.mod_root / "thumbnail.png"
    vdf_text = build_workshop_vdf(
        app_id=app_id,
        published_file_id=published_file_id,
        content_folder=config.mod_root,
        preview_file=preview_file,
        changenote=changenote,
    )

    config.artifacts_dir.mkdir(parents=True, exist_ok=True)
    vdf_path = config.artifacts_dir / "workshop_upload.vdf"
    vdf_path.write_text(vdf_text, encoding="utf-8")

    if dry_run:
        return vdf_path, 0

    username = config.steam_username
    if not username or username == "<steam-username>":
        raise ValueError(
            "No [steam].username configured. Add `[steam]\\nusername = \"your_steam_login\"` "
            "to constructor.local.toml."
        )

    steamcmd = shutil.which(config.steamcmd_bin)
    if not steamcmd:
        raise FileNotFoundError(
            f"Could not find `{config.steamcmd_bin}` on PATH. Install steamcmd first:\n"
            "  sudo dpkg --add-architecture i386 && sudo apt update && sudo apt install -y steamcmd"
        )

    cmd = [
        steamcmd,
        "+login",
        username,
        "+workshop_build_item",
        str(vdf_path),
        "+quit",
    ]
    rc = subprocess.call(cmd, cwd=config.repo_root)
    return vdf_path, rc
