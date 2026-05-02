"""
del_vscode

Windows, macOS, Linux(Debian/Ubuntu 계열)에서
VS Code를 최대한 완전 제거하는 package.

제거 대상:
- VS Code application 본체
- VS Code Insiders
- user settings (사용자 설정)
- extensions
- cache
- workspace storage
- CLI launcher 또는 symbolic link

주의:
- VS Code settings 및 extensions를 실제로 삭제함.
- ~/.vscode, %USERPROFILE%\\.vscode 등을 삭제 시
  extensions가 모두 사라짐.
- Code user data directory 삭제 시
  settings.json, keybindings.json, snippets,
  workspace storage, global storage 등이
  모두 사라짐.

사용법:
    python -m del_vscode
    python -m del_vscode --dry-run
    python -m del_vscode --yes

동작 환경:
    Python 3.7 이상.
"""

from __future__ import annotations

# -----------------------------------------------------------
# Python version check
# -----------------------------------------------------------
# from __future__ import annotations (PEP 563):
#   - Python 3.7에서 도입됨.
#   - 모든 type annotation을 string으로
#     lazy evaluation하게 만듦.
#   - 이를 통해 PEP 604 union type (X | Y, 3.10+)과
#     PEP 585 built-in generic (list[str], 3.9+)을
#     Python 3.7+에서도 사용 가능함.
#
# 아래 version check는 3.7 미만에서 실행 시
# 명확한 error message를 출력하기 위함.
import sys

_MINIMUM_VERSION = (3, 7)

if sys.version_info < _MINIMUM_VERSION:
    sys.exit(
        f"[ERROR] Python "
        f"{_MINIMUM_VERSION[0]}"
        f".{_MINIMUM_VERSION[1]}"
        f"+ required. "
        f"Current: {sys.version}"
    )
