"""Configuration loading and Windows/WSL path resolution."""

from __future__ import annotations

import os
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_WINDOWS_DRIVE_RE = re.compile(r"^([A-Za-z]):[\\/](.*)$")


def is_wsl() -> bool:
    """Return True when running inside Windows Subsystem for Linux."""
    if os.name != "posix":
        return False
    try:
        return "microsoft" in Path("/proc/version").read_text(encoding="utf-8", errors="ignore").lower()
    except OSError:
        return False


def resolve_host_path(raw_path: str) -> Path:
    """Resolve a Windows path to `/mnt/<drive>/...` when running under WSL/Linux."""
    match = _WINDOWS_DRIVE_RE.match(raw_path.strip())
    if match and os.name == "posix":
        drive = match.group(1).lower()
        rest = match.group(2).replace("\\", "/")
        return Path(f"/mnt/{drive}/{rest}")
    return Path(raw_path).expanduser()


def find_repo_root(start: Path | None = None) -> Path:
    """Locate the repository root containing `constructor.toml`."""
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if (candidate / "constructor.toml").is_file():
            return candidate
    raise FileNotFoundError(
        "Could not find constructor.toml in the current directory or any parent directory."
    )


def parse_descriptor(descriptor_path: Path) -> dict[str, str]:
    """Parse simple `key="value"` fields from a CK3 `descriptor.mod` file."""
    fields: dict[str, str] = {}
    text = descriptor_path.read_text(encoding="utf-8-sig")
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = re.match(r'^([A-Za-z0-9_]+)\s*=\s*"([^"]*)"', stripped)
        if match:
            fields[match.group(1)] = match.group(2)
    return fields


@dataclass(frozen=True)
class ConstructorConfig:
    repo_root: Path
    project_name: str
    mod_name: str
    mod_root: Path
    outer_mod_filename: str
    artifacts_dir: Path
    dist_dir: Path
    required_files: tuple[str, ...]
    script_extensions: tuple[str, ...]
    zip_prefix: str
    deploy_target: Path | None
    write_outer_mod_file: bool
    vanilla_root: Path | None
    steam_app_id: str | None
    steam_published_file_id: str | None
    steam_username: str | None
    steamcmd_bin: str
    raw: dict[str, Any]


def load_config(repo_root: Path | None = None) -> ConstructorConfig:
    """Load `constructor.toml` plus optional machine-local `*.local.toml` overrides."""
    root = find_repo_root(repo_root)
    with (root / "constructor.toml").open("rb") as handle:
        data = tomllib.load(handle)

    local_path = root / "constructor.local.toml"
    local_data: dict[str, Any] = {}
    if local_path.is_file():
        with local_path.open("rb") as handle:
            local_data = tomllib.load(handle)

    load_order_local = root / "constructor.load_order.local.toml"
    load_order_data: dict[str, Any] = {}
    if load_order_local.is_file():
        with load_order_local.open("rb") as handle:
            load_order_data = tomllib.load(handle)

    project = data.get("project", {})
    artifacts = data.get("artifacts", {})
    validation = data.get("validation", {})
    package = data.get("package", {})
    steam = data.get("steam", {})
    deploy = local_data.get("deploy", {})
    local_steam = local_data.get("steam", {})

    deploy_target_raw = deploy.get("target")
    deploy_target = resolve_host_path(deploy_target_raw) if deploy_target_raw else None

    vanilla_raw = load_order_data.get("paths", {}).get("vanilla_root")
    vanilla_root = resolve_host_path(vanilla_raw) if vanilla_raw else None

    return ConstructorConfig(
        repo_root=root,
        project_name=project.get("name", "CK3 Multiplayer Desync Fix Constructor"),
        mod_name=project.get("mod_name", "Multiplayer Desync Fix"),
        mod_root=(root / project.get("mod_root", "mod/Multiplayer Desync Fix")).resolve(),
        outer_mod_filename=project.get("outer_mod_filename", "Multiplayer Desync Fix.mod"),
        artifacts_dir=(root / artifacts.get("root", "artifacts")).resolve(),
        dist_dir=(root / artifacts.get("dist", "dist")).resolve(),
        required_files=tuple(validation.get("required_files", ("descriptor.mod", "thumbnail.png"))),
        script_extensions=tuple(validation.get("script_extensions", (".txt", ".gui", ".mod"))),
        zip_prefix=package.get("zip_prefix", "Multiplayer_Desync_Fix"),
        deploy_target=deploy_target,
        write_outer_mod_file=bool(deploy.get("write_outer_mod_file", True)),
        vanilla_root=vanilla_root,
        steam_app_id=str(steam["app_id"]) if steam.get("app_id") else None,
        steam_published_file_id=(
            str(steam["published_file_id"]) if steam.get("published_file_id") else None
        ),
        steam_username=local_steam.get("username") or None,
        steamcmd_bin=str(local_steam.get("steamcmd") or "steamcmd"),
        raw=data,
    )
