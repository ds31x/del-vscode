"""
del_vscode.cli

CLI argument parsing 및 user confirmation을 제공함.
"""

from __future__ import annotations

import argparse


def parse_args() -> argparse.Namespace:
    """
    command line argument를 parsing함.

    Returns
    -------
    argparse.Namespace
        parsing된 argument.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Completely remove VS Code "
            "from Windows, macOS, or Linux."
        ),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help=(
            "Show what would be removed "
            "without actually deleting anything."
        ),
    )
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="Skip confirmation prompt.",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help=(
            "Enable verbose (DEBUG level) output."
        ),
    )
    return parser.parse_args()


def confirm_execution() -> bool:
    """
    user에게 실행 확인을 받음.

    Returns
    -------
    bool
        'y' 또는 'yes' 입력 시 True, 그 외 False.
    """
    print()
    print("=" * 60)
    print("WARNING: This will permanently delete:")
    print("  - VS Code application")
    print("  - All extensions (~/.vscode)")
    print(
        "  - All settings "
        "(settings.json, keybindings.json)"
    )
    print("  - All workspace storage and cache")
    print("=" * 60)
    print()

    try:
        answer = (
            input("Proceed? (y/N): ").strip().lower()
        )
    except (EOFError, KeyboardInterrupt):
        print()
        return False

    return answer in ("y", "yes")
