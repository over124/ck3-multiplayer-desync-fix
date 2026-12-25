"""Automated integrity tests for the CK3 Multiplayer Desync Fix mod."""

from __future__ import annotations

from pathlib import Path

from mdf_constructor.config import load_config, parse_descriptor, resolve_host_path
from mdf_constructor.deploy import build_outer_mod_content
from mdf_constructor.validate import check_balanced_braces, validate_mod


def test_mod_passes_validation() -> None:
    cfg = load_config()
    issues = validate_mod(cfg)
    assert issues == [], f"Validation issues: {issues}"


def test_descriptor_has_expected_metadata() -> None:
    cfg = load_config()
    descriptor = parse_descriptor(cfg.mod_root / "descriptor.mod")
    assert descriptor["name"] == "Multiplayer Desync Fix"
    assert descriptor["version"]
    assert descriptor["supported_version"]


def test_expected_ck3_directories_exist() -> None:
    cfg = load_config()
    assert (cfg.mod_root / "common").is_dir()
    assert (cfg.mod_root / "events").is_dir()
    assert (cfg.mod_root / "gui").is_dir()
    assert (cfg.mod_root / "thumbnail.png").is_file()


def test_brace_checker_catches_errors() -> None:
    assert check_balanced_braces("foo = { bar = 1 } # } ignored") is None
    assert check_balanced_braces("foo = { bar = 1") is not None
    assert check_balanced_braces("foo = }") is not None


def test_outer_mod_descriptor_generation() -> None:
    cfg = load_config()
    content = build_outer_mod_content(cfg.mod_root / "descriptor.mod", "Multiplayer Desync Fix")
    assert 'path="mod/Multiplayer Desync Fix"' in content
    assert 'name="Multiplayer Desync Fix"' in content


def test_windows_to_wsl_path_resolution() -> None:
    resolved = resolve_host_path(r"C:\Games\Crusader Kings III")
    assert resolved == Path("/mnt/c/Games/Crusader Kings III")
