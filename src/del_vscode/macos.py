"""
del_vscode.macos

macOS에서 VS Code를 제거하는 module.
"""

from __future__ import annotations

from pathlib import Path

from .core import (
    command_exists,
    logger,
    remove_path,
    run_command,
)


def uninstall_vscode_macos() -> None:
    """
    macOS에서 VS Code를 제거함.

    처리 대상:
    - 실행 중인 VS Code 종료
    - Homebrew Cask로 install된 VS Code 제거
    - /Applications의 app bundle 삭제
    - Application Support의 user data 삭제
    - cache 삭제
    - preference plist 삭제
    - saved application state 삭제
    - extensions 삭제
    - code CLI symbolic link 삭제
    """
    logger.info("macOS detected")

    home = Path.home()

    # 1. 실행 중인 VS Code 종료
    #
    # macOS에서는 process name이 충분히
    # specific하므로 false positive risk가 낮음.
    run_command(
        ["pkill", "-f", "Visual Studio Code"]
    )
    run_command(["pkill", "-f", "Code Helper"])

    # 2. Homebrew Cask로 install한 경우 제거
    if command_exists("brew"):
        run_command(
            [
                "brew", "uninstall",
                "--cask", "visual-studio-code",
            ]
        )
        run_command(
            [
                "brew", "uninstall", "--cask",
                "visual-studio-code-insiders",
            ]
        )
    else:
        logger.warning(
            "brew not found — "
            "skipping cask uninstall"
        )

    # 3. VS Code 관련 file 및 directory 삭제
    paths_to_remove = [
        # Stable app bundle
        "/Applications/Visual Studio Code.app",

        # Insiders app bundle
        (
            "/Applications/"
            "Visual Studio Code - Insiders.app"
        ),

        # Stable user data
        home / "Library/Application Support/Code",

        # Insiders user data
        home / (
            "Library/Application Support/"
            "Code - Insiders"
        ),

        # Stable cache
        home / (
            "Library/Caches/"
            "com.microsoft.VSCode"
        ),

        # Stable updater cache
        home / (
            "Library/Caches/"
            "com.microsoft.VSCode.ShipIt"
        ),

        # Insiders cache
        home / (
            "Library/Caches/"
            "com.microsoft.VSCodeInsiders"
        ),

        # Insiders updater cache
        home / (
            "Library/Caches/"
            "com.microsoft.VSCodeInsiders.ShipIt"
        ),

        # Stable preference file
        home / (
            "Library/Preferences/"
            "com.microsoft.VSCode.plist"
        ),

        # Insiders preference file
        home / (
            "Library/Preferences/"
            "com.microsoft.VSCodeInsiders.plist"
        ),

        # Stable saved application state
        home / (
            "Library/Saved Application State/"
            "com.microsoft.VSCode.savedState"
        ),

        # Insiders saved application state
        home / (
            "Library/Saved Application State/"
            "com.microsoft.VSCodeInsiders"
            ".savedState"
        ),

        # Stable extensions
        home / ".vscode",

        # Insiders extensions
        home / ".vscode-insiders",

        # CLI symlink — Intel Mac Homebrew
        # 또는 수동 설치
        "/usr/local/bin/code",

        # CLI symlink — Apple Silicon Homebrew
        "/opt/homebrew/bin/code",

        # Insiders CLI symlink
        "/usr/local/bin/code-insiders",
        "/opt/homebrew/bin/code-insiders",
    ]

    for path in paths_to_remove:
        remove_path(path)

    # 4. code command 잔여 확인
    run_command(["which", "code"])
