"""
del_vscode.core

공통 utility function 및 global state를 제공함.

주요 구성:
- logging 설정
- dry-run mode 및 failure counter (global state)
- command_exists: command 존재 여부 확인
- get_os_name: 현재 OS 이름 반환
- run_command: 외부 command 실행
- expand_path: environment variable 및 ~ expand
- remove_path: file, symbolic link, directory 삭제
"""

from __future__ import annotations

import logging
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


# -----------------------------------------------------------
# Logging 설정
# -----------------------------------------------------------
logger = logging.getLogger("del_vscode")


def setup_logging(verbose: bool = False) -> None:
    """
    logging module을 설정함.

    Parameters
    ----------
    verbose : bool
        True이면 DEBUG level까지 출력.
        False이면 INFO level까지 출력.
    """
    level = (
        logging.DEBUG if verbose else logging.INFO
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter(
            "[%(levelname)s] %(message)s"
        )
    )
    logger.setLevel(level)
    logger.addHandler(handler)


# -----------------------------------------------------------
# global state: dry-run mode 여부 및 failure counter
# -----------------------------------------------------------
_dry_run: bool = False
_failure_count: int = 0


def set_dry_run(enabled: bool) -> None:
    """dry-run mode를 설정함."""
    global _dry_run
    _dry_run = enabled


def is_dry_run() -> bool:
    """현재 dry-run mode 여부를 반환함."""
    return _dry_run


def record_failure() -> None:
    """failure counter를 1 증가시킴."""
    global _failure_count
    _failure_count += 1


def get_failure_count() -> int:
    """누적된 failure 횟수를 반환함."""
    return _failure_count


# -----------------------------------------------------------
# utility functions
# -----------------------------------------------------------

def get_os_name() -> str:
    """
    현재 OS 이름을 반환함.

    platform.system()의 대표 return value:
    - Windows : Windows
    - macOS   : Darwin
    - Linux   : Linux

    Returns
    -------
    str
        현재 실행 중인 OS 이름.
    """
    return platform.system()


def command_exists(command: str) -> bool:
    """
    특정 command가 현재 system에서
    실행 가능한지 확인함.

    - 내부적으로 shutil.which()를 사용함.
    - PATH에 해당 command가 잡혀 있으면
      True 반환.

    Parameters
    ----------
    command : str
        확인할 command 이름.

    Returns
    -------
    bool
        command가 존재하면 True, 없으면 False.
    """
    return shutil.which(command) is not None


def run_command(
    command: list[str],
    ignore_error: bool = True,
) -> subprocess.CompletedProcess | None:
    """
    외부 command를 실행함.

    - dry-run mode에서는 실제 실행 없이
      command만 출력함.

    Parameters
    ----------
    command : list[str]
        실행할 command 및 argument list.

    ignore_error : bool
        - True: command 실패 시에도
          script 계속 진행.
        - False: command 실패 시
          exception 발생.

    Returns
    -------
    subprocess.CompletedProcess | None
        command 실행 결과.
        dry-run mode이면 None 반환.

    Notes
    -----
    capture_output=True:
        stdout, stderr를 capture하여
        출력하기 위함.

    shell=False:
        - shell injection risk를 줄이고,
          command와 argument를 명확히
          분리하기 위함.
        - 참고: Windows의 where command는
          shell built-in이 아니라 where.exe로
          존재하므로 shell=False에서도
          정상 동작함.

    encoding="utf-8":
        - text=True 사용 시 system default
          encoding이 적용됨.
        - 한글 Windows에서는 cp949가 default이나,
          winget 등 일부 tool은 UTF-8로
          output을 내보냄.
        - cp949로 UTF-8 byte를 decode하면
          UnicodeDecodeError 발생함
          (예: 0xe2=em-dash, 0xec=한글).
        - 명시적으로 utf-8을 지정하여 해결.

    errors="replace":
        - UTF-8로도 decode 불가능한 byte가
          있을 수 있으므로 안전장치로 사용.
        - decode 실패 시 U+FFFD(replacement
          character)로 대체하여 crash 방지.
    """
    cmd_str = " ".join(command)

    if _dry_run:
        logger.info(
            f"[DRY-RUN] would run: {cmd_str}"
        )
        return None

    logger.info(f"Running: {cmd_str}")

    try:
        result = subprocess.run(
            command,
            check=not ignore_error,
            text=True,
            capture_output=True,
            shell=False,
            encoding="utf-8",
            errors="replace",
        )

        if result.stdout:
            logger.debug(result.stdout.strip())

        # 일부 program은 정상 동작 중에도
        # stderr를 사용할 수 있음.
        if result.stderr:
            logger.debug(result.stderr.strip())

        return result

    except subprocess.CalledProcessError as e:
        logger.error(f"Command failed: {e}")

        if e.stdout:
            logger.debug(e.stdout.strip())
        if e.stderr:
            logger.debug(e.stderr.strip())

        record_failure()
        return None

    except FileNotFoundError:
        # command 자체가 없는 경우.
        logger.warning(
            f"Command not found: {command[0]}"
        )
        return None


def expand_path(path: str | Path) -> Path:
    """
    environment variable과 ~를 모두 expand한
    Path object를 반환함.

    처리 예:
    - Windows:
        %APPDATA%\\Code
        -> C:\\Users\\username\\AppData\\Roaming\\Code

    - macOS/Linux:
        ~/.vscode
        -> /Users/username/.vscode
        -> /home/username/.vscode

    Parameters
    ----------
    path : str | Path
        expand할 경로.

    Returns
    -------
    Path
        environment variable과 ~가 expand된
        Path object.

    Notes
    -----
    - Path object에는 expanduser()는 있지만
      expandvars()는 없음.
    - 따라서 environment variable expand는
      os.path.expandvars()로 먼저 수행함.
    """
    return Path(
        os.path.expandvars(str(path))
    ).expanduser()


def remove_path(path: str | Path) -> None:
    """
    file, symbolic link, directory를 삭제함.

    - dry-run mode에서는 실제 삭제 없이
      대상 경로만 출력함.

    Parameters
    ----------
    path : str | Path
        삭제할 경로.

    동작 방식
    --------
    1. 경로의 environment variable과 ~를 expand.
    2. 경로가 없으면 skip.
    3. 일반 directory이면
       shutil.rmtree()로 recursive 삭제.
    4. file 또는 symbolic link이면
       unlink()로 삭제.

    주의
    ----
    directory symbolic link는 shutil.rmtree()가
    아닌 unlink()로 삭제해야 함.

    이유:
    - symbolic link가 directory를 가리킬 수 있음.
    - rmtree() 사용 시 link 자체가 아니라
      target directory를 건드릴 위험이 있음.
    - symbolic link는 link 자체만
      unlink()로 제거하는 것이 안전함.
    """
    expanded_path = expand_path(path)

    # exists()는 broken symbolic link에 대해
    # False를 반환할 수 있음.
    # 따라서 is_symlink()도 같이 확인함.
    if (
        not expanded_path.exists()
        and not expanded_path.is_symlink()
    ):
        logger.debug(
            "Path does not exist, skipping: "
            f"{expanded_path}"
        )
        return

    if _dry_run:
        logger.info(
            "[DRY-RUN] would remove: "
            f"{expanded_path}"
        )
        return

    logger.info(f"Removing: {expanded_path}")

    try:
        if (
            expanded_path.is_dir()
            and not expanded_path.is_symlink()
        ):
            shutil.rmtree(expanded_path)
        else:
            expanded_path.unlink()

        logger.info(f"Removed: {expanded_path}")

    except PermissionError:
        logger.error(
            f"Permission denied: {expanded_path}"
        )
        record_failure()

    except OSError as e:
        # PermissionError는 OSError의 subclass이므로
        # 여기서는 Permission 이외의
        # OS-level error만 catch됨.
        logger.error(
            f"Failed to remove "
            f"{expanded_path}: {e}"
        )
        record_failure()
