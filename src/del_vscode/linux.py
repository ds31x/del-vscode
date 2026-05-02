"""
del_vscode.linux

Linux Debian/Ubuntu 계열에서 VS Code를 제거하는 module.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .core import (
    command_exists,
    logger,
    remove_path,
    run_command,
)


def _check_privileges() -> None:
    """
    Linux에서 sudo privilege를 사전 확인함.

    - apt 등 제거 시 sudo 권한이 필요함.
    - non-interactive 환경에서 password prompt로
      hang되는 것을 방지하기 위해 미리 확인함.
    - sudo 사용 불가 시 warning 출력.
    - 이미 root이면 sudo 불필요하므로 skip.
    """
    if os.geteuid() == 0:
        logger.info(
            "Running as root — sudo not required"
        )
        return

    # sudo -n: non-interactive mode.
    # password 입력 없이 sudo 가능한지 확인.
    try:
        result = subprocess.run(
            ["sudo", "-n", "true"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode != 0:
            logger.warning(
                "sudo requires a password. "
                "Package-level uninstall (apt) "
                "may fail. "
                "Consider running with: "
                "sudo python -m del_vscode"
            )
    except FileNotFoundError:
        logger.warning("sudo command not found")


def uninstall_vscode_linux() -> None:
    """
    Linux Debian/Ubuntu 계열에서 VS Code를 제거함.

    고려하는 install 방식:
    - apt package

    처리 대상:
    - 실행 중인 VS Code 종료
    - apt install된 code / code-insiders 제거
    - user data 삭제
    - cache 삭제
    - extensions 삭제
    - Code - OSS / VSCodium 계열 흔적 삭제
    """
    logger.info("Linux detected")

    # sudo privilege 사전 확인
    _check_privileges()

    home = Path.home()

    # 1. 실행 중인 VS Code 종료
    #
    # 기존 pkill -f "code"는 encode, unicode,
    # barcode 등 무관한 process까지
    # kill할 수 있으므로 specific pattern 사용.
    #
    # /code$ : path가 /code로 끝나는 경우
    #          (예: /usr/bin/code)
    # /code-insiders$ :
    #          /code-insiders로 끝나는 경우
    # /codium$ : VSCodium binary
    #
    # 참고: Electron 기반 VS Code는 실제로
    # /usr/share/code/code 형태의 path로
    # 실행되므로 이 pattern이 의도대로 동작함.
    run_command(["pkill", "-f", r"/code$"])
    # code 뒤에 argument가 오는 경우
    run_command(["pkill", "-f", r"/code "])
    run_command(["pkill", "-f", r"/code-insiders"])
    run_command(["pkill", "-f", r"/codium"])

    # 2. apt install된 VS Code 제거
    if command_exists("apt"):
        run_command(
            ["sudo", "apt", "purge", "-y", "code"]
        )
        run_command(
            ["sudo", "apt", "purge", "-y",
             "code-insiders"]
        )
        run_command(
            ["sudo", "apt", "autoremove", "-y"]
        )
    else:
        logger.warning(
            "apt not found — "
            "skipping apt uninstall"
        )

    # 3. VS Code 관련
    #    user data, cache, extensions 삭제
    #
    # 기존 .vscode-oss 중복 항목 제거함.
    # VSCodium extensions path는
    # ~/.config/VSCodium 내부에 포함되므로
    # 별도 등록 불필요.
    paths_to_remove = [
        # Microsoft VS Code Stable
        home / ".config/Code",      # user data
        home / ".cache/Code",       # cache
        home / ".vscode",           # extensions

        # VS Code Insiders
        home / ".config/Code - Insiders",  # data
        home / ".cache/Code - Insiders",   # cache
        home / ".vscode-insiders",         # ext

        # Code - OSS (open-source build 계열)
        home / ".config/Code - OSS",  # data
        home / ".cache/Code - OSS",   # cache
        home / ".vscode-oss",         # extensions

        # VSCodium
        home / ".config/VSCodium",    # data
        home / ".cache/VSCodium",     # cache
        # 참고: VSCodium은 extensions를
        # ~/.vscode-oss 또는 자체 path를
        # 사용할 수 있으나, 위에서 이미 삭제했으므로
        # 중복 등록 안 함.
    ]

    for path in paths_to_remove:
        remove_path(path)

    # 4. Microsoft repository config file 삭제
    #    (선택적)
    #
    # apt source list와 GPG key가 남아 있으면
    # apt update 시 불필요한 warning 발생할 수 있음.
    ms_repo_paths = [
        "/etc/apt/sources.list.d/vscode.list",
        "/etc/apt/keyrings/microsoft.gpg",
        "/etc/apt/trusted.gpg.d/microsoft.gpg",
    ]
    for path in ms_repo_paths:
        remove_path(path)

    # 5. 잔여 CLI 확인
    run_command(["which", "code"])
    run_command(["which", "code-insiders"])
    run_command(["which", "codium"])
