"""Integrity and syntax validation for CK3 mod files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import ConstructorConfig, parse_descriptor


@dataclass(frozen=True)
class ValidationIssue:
    path: str
    message: str


def check_balanced_braces(text: str) -> str | None:
    """Check that `{` and `}` are balanced outside `#` comments and quoted strings."""
    return _check_balanced_braces_lines(text)


def _check_balanced_braces_lines(text: str) -> str | None:
    depth = 0
    for line_num, line in enumerate(text.splitlines(), start=1):
        in_quotes = False
        escaped = False
        for ch in line:
            if in_quotes:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    in_quotes = False
                continue
            if ch == "#":
                break
            if ch == '"':
                in_quotes = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    return f"Unexpected closing brace '}}' at line {line_num}"
    if depth != 0:
        return f"Unbalanced braces: {depth} unclosed '{{' block(s) at end of file"
    return None


def validate_mod(config: ConstructorConfig) -> list[ValidationIssue]:
    """Validate mod directory layout, descriptor.mod metadata, and script brace balance."""
    issues: list[ValidationIssue] = []

    if not config.mod_root.is_dir():
        return [ValidationIssue(str(config.mod_root), "Mod directory does not exist")]

    for rel_file in config.required_files:
        target = config.mod_root / rel_file
        if not target.is_file():
            issues.append(ValidationIssue(rel_file, "Required file is missing"))

    descriptor_path = config.mod_root / "descriptor.mod"
    if descriptor_path.is_file():
        fields = parse_descriptor(descriptor_path)
        for required_key in ("name", "version", "supported_version"):
            if not fields.get(required_key):
                issues.append(
                    ValidationIssue("descriptor.mod", f"Missing required field '{required_key}'")
                )

    for path in sorted(config.mod_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(config.mod_root).as_posix()
        if path.suffix.lower() not in config.script_extensions:
            continue
        try:
            content = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            issues.append(ValidationIssue(rel, f"Invalid UTF-8 encoding: {exc}"))
            continue

        brace_error = _check_balanced_braces_lines(content)
        if brace_error:
            issues.append(ValidationIssue(rel, brace_error))

    return issues
