"""
del_vscode.windows

Windows에서 VS Code를 제거하는 module.
"""

from __future__ import annotations

from .core import (
    command_exists,
    logger,
    remove_path,
    run_command,
)


def uninstall_vscode_windows() -> None:
    """
    Windows에서 VS Code를 제거함.

    처리 대상:
    - 실행 중인 Code.exe 종료
    - winget으로 Stable / Insiders 제거
    - User Installer install path 삭제
    - System Installer install path 삭제
    - user settings 삭제
    - local cache 삭제
    - extensions 삭제
    - code command 잔여 여부 확인
    """
    logger.info("Windows detected")

    # 1. 실행 중인 VS Code 종료
    #
    # taskkill /IM Code.exe /F:
    #   image name이 Code.exe인
    #   process를 force kill.
    #
    # Code - Insiders.exe:
    #   Insiders version의 process name.
    run_command(
        ["taskkill", "/IM", "Code.exe", "/F"]
    )
    run_command(
        ["taskkill", "/IM",
         "Code - Insiders.exe", "/F"]
    )

    # 2. winget으로 install된 VS Code 제거
    if command_exists("winget"):
        run_command(
            [
                "winget", "uninstall",
                "Microsoft.VisualStudioCode",
            ]
        )
        run_command(
            [
                "winget", "uninstall",
                "Microsoft.VisualStudioCode"
                ".Insiders",
            ]
        )
    else:
        logger.warning(
            "winget not found — "
            "skipping package uninstall"
        )

    # 3. VS Code 관련 directory 삭제
    paths_to_remove = [
        # VS Code app — User Installer
        r"%LOCALAPPDATA%\Programs"
        r"\Microsoft VS Code",

        # VS Code app — System Installer
        r"C:\Program Files\Microsoft VS Code",

        # VS Code Insiders — User Installer
        r"%LOCALAPPDATA%\Programs"
        r"\Microsoft VS Code Insiders",

        # VS Code Insiders — System Installer
        r"C:\Program Files"
        r"\Microsoft VS Code Insiders",

        # Stable user data
        # (settings.json, keybindings.json 등)
        r"%APPDATA%\Code",

        # Stable local cache / local state
        r"%LOCALAPPDATA%\Code",

        # Insiders user data
        r"%APPDATA%\Code - Insiders",

        # Insiders local cache / local state
        r"%LOCALAPPDATA%\Code - Insiders",

        # Stable extensions
        r"%USERPROFILE%\.vscode",

        # Insiders extensions
        r"%USERPROFILE%\.vscode-insiders",
    ]

    for path in paths_to_remove:
        remove_path(path)

    # 4. code command가 아직 PATH에 남아 있는지 확인
    #
    # where.exe는 shell built-in이 아니므로
    # shell=False에서 정상 동작함.
    run_command(["where", "code"])
