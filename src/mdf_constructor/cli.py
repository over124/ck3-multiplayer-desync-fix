"""Canonical `mdf` CLI for the CK3 Multiplayer Desync Fix constructor workspace."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from .config import is_wsl, load_config, parse_descriptor
from .deploy import sync_mod
from .package import package_release
from .steam import publish_to_steam
from .validate import validate_mod


def _cmd_inspect(repo: Path | None) -> int:
    cfg = load_config(repo)
    descriptor = parse_descriptor(cfg.mod_root / "descriptor.mod")
    file_count = sum(1 for p in cfg.mod_root.rglob("*") if p.is_file())

    print(f"Project:           {cfg.project_name}")
    print(f"Repo root:         {cfg.repo_root}")
    print(f"Mod root:          {cfg.mod_root} ({file_count} files)")
    print(f"Mod name:          {descriptor.get('name', cfg.mod_name)}")
    print(f"Version:           {descriptor.get('version', 'unknown')}")
    print(f"Supported game:    CK3 {descriptor.get('supported_version', 'unknown')}")
    if descriptor.get("remote_file_id"):
        print(f"Workshop ID:       {descriptor['remote_file_id']}")
    print(f"Environment:       {'WSL' if is_wsl() else sys.platform}")
    print(f"Vanilla root:      {cfg.vanilla_root or '(not set — optional)'}")
    print(f"Deploy target:     {cfg.deploy_target or '(not set — copy constructor.local.example.toml)'}")
    return 0


def _cmd_validate(repo: Path | None) -> int:
    cfg = load_config(repo)
    issues = validate_mod(cfg)
    if not issues:
        print(f"OK: {cfg.mod_root} passed all validation checks.")
        return 0
    print(f"FAILED: {len(issues)} issue(s) found:")
    for issue in issues:
        print(f"  - {issue.path}: {issue.message}")
    return 1


def _cmd_sync(repo: Path | None, *, yes: bool, no_clean: bool) -> int:
    cfg = load_config(repo)
    issues = validate_mod(cfg)
    if issues:
        print("Aborting sync: mod validation failed. Run `uv run mdf validate` for details.")
        return 1
    if not yes:
        print("Live deploy is guarded. Re-run with `--yes` to mirror into your Paradox mod folder:")
        print("  uv run mdf sync --yes")
        return 2

    target, outer = sync_mod(cfg, clean=not no_clean)
    print(f"Synced mod folder -> {target}")
    if outer:
        print(f"Wrote outer descriptor -> {outer}")
    return 0


def _cmd_package(repo: Path | None) -> int:
    cfg = load_config(repo)
    issues = validate_mod(cfg)
    if issues:
        print("Aborting package: mod validation failed. Run `uv run mdf validate` for details.")
        return 1
    archive = package_release(cfg)
    print(f"Created release archive -> {archive}")
    return 0


def _cmd_test(repo: Path | None, extra_args: list[str]) -> int:
    cfg = load_config(repo)
    cmd = [sys.executable, "-m", "pytest", *extra_args]
    return subprocess.call(cmd, cwd=cfg.repo_root)


def _cmd_publish_steam(
    repo: Path | None,
    *,
    changenote: str,
    yes: bool,
    dry_run: bool,
) -> int:
    cfg = load_config(repo)
    issues = validate_mod(cfg)
    if issues:
        print("Aborting Steam publish: mod validation failed. Run `uv run mdf validate` for details.")
        return 1
    if not yes and not dry_run:
        print("Steam Workshop upload is guarded. Re-run with `--yes` (or `--dry-run` to inspect the VDF):")
        print('  uv run mdf publish-steam --changenote "Update notes" --yes')
        return 2

    vdf_path, rc = publish_to_steam(cfg, changenote=changenote, dry_run=dry_run)
    if dry_run:
        print(f"Dry run: wrote Workshop VDF -> {vdf_path}")
        return 0
    if rc == 0:
        print(f"Published to Steam Workshop (VDF: {vdf_path}).")
    return rc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mdf",
        description="Constructor CLI for CK3 Multiplayer Desync Fix.",
    )
    parser.add_argument("--repo", type=Path, default=None, help="Explicit path to repository root.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("inspect", help="Show workspace paths, mod metadata, and deploy config.")
    sub.add_parser("validate", help="Validate descriptor.mod, UTF-8 encoding, and brace balance.")
    sub.add_parser("package", help="Build a versioned release ZIP in dist/.")

    sync_parser = sub.add_parser("sync", help="Mirror mod/ into your local Paradox CK3 mod folder.")
    sync_parser.add_argument("--yes", action="store_true", help="Confirm live deploy.")
    sync_parser.add_argument("--no-clean", action="store_true", help="Do not delete target folder before copying.")

    steam_parser = sub.add_parser(
        "publish-steam",
        help="Upload mod/ directly to Steam Workshop using steamcmd.",
    )
    steam_parser.add_argument(
        "--changenote",
        default="Updated mod files",
        help="Steam Workshop change note for this upload.",
    )
    steam_parser.add_argument("--yes", action="store_true", help="Confirm live Steam Workshop upload.")
    steam_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate artifacts/workshop_upload.vdf without invoking steamcmd.",
    )

    sub.add_parser("test", help="Run the pytest validation suite (extra flags forwarded to pytest).")

    args, unknown = parser.parse_known_args(argv)
    if unknown and args.command != "test":
        parser.error(f"unrecognized arguments: {' '.join(unknown)}")

    if args.command == "inspect":
        return _cmd_inspect(args.repo)
    if args.command == "validate":
        return _cmd_validate(args.repo)
    if args.command == "package":
        return _cmd_package(args.repo)
    if args.command == "sync":
        return _cmd_sync(args.repo, yes=args.yes, no_clean=args.no_clean)
    if args.command == "publish-steam":
        return _cmd_publish_steam(
            args.repo,
            changenote=args.changenote,
            yes=args.yes,
            dry_run=args.dry_run,
        )
    if args.command == "test":
        return _cmd_test(args.repo, unknown)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
