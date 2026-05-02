"""
del_vscode.__main__

package entry point.
python -m del_vscode 로 실행됨.
"""

from __future__ import annotations

import platform
import sys

from .cli import confirm_execution, parse_args
from .core import (
    get_failure_count,
    get_os_name,
    is_dry_run,
    logger,
    set_dry_run,
    setup_logging,
)
from .linux import uninstall_vscode_linux
from .macos import uninstall_vscode_macos
from .windows import uninstall_vscode_windows


def main() -> int:
    """
    OS를 판별한 뒤, 해당 OS에 맞는
    VS Code uninstall function을 호출함.

    Returns
    -------
    int
        - 0: 모든 작업 성공.
        - 1: 일부 failure 있음.
    """
    args = parse_args()

    setup_logging(verbose=args.verbose)
    set_dry_run(args.dry_run)

    

    # 현재 OS 확인
    os_name = get_os_name()

    logger.info(f"platform.system(): {os_name}")
    logger.info(
        "platform.platform(): "
        f"{platform.platform()}"
    )

    if is_dry_run():
        logger.info(
            "*** DRY-RUN MODE — "
            "no files will be deleted ***"
        )

    # confirmation prompt
    # (--yes 또는 --dry-run이면 skip)
    if not args.yes and not is_dry_run():
        if not confirm_execution():
            logger.info("Aborted by user")
            return 0

    # uninstall 수행.
    if os_name == "Windows":
        uninstall_vscode_windows()

    elif os_name == "Darwin":
        uninstall_vscode_macos()

    elif os_name == "Linux":
        uninstall_vscode_linux()

    else:
        logger.error(
            f"Unsupported OS: {os_name}"
        )
        return 1

    # result summary
    failures = get_failure_count()
    if failures > 0:
        logger.warning(
            f"Completed with {failures} error(s). "
            "Check the log above for details."
        )
        return 1

    logger.info(
        "VS Code removal completed successfully"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
