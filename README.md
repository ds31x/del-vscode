# del_vscode

Windows, macOS, Linux(Debian/Ubuntu 계열)에서
VS Code를 최대한 완전 제거하는 CLI tool.

## 주요 특징 (Features)

- cross-platform 지원: Windows, macOS, Linux
- VS Code Stable 및 Insiders 동시 제거
- `--dry-run` mode: 실제 삭제 없이 대상 미리 확인
- `--yes` flag: 비대화형(non-interactive) 환경 대응
- `--verbose` flag: DEBUG level log 출력
- exit code 반환: 자동화 script 연동 가능

## 제거 대상 (What Gets Removed)

| 항목                | Windows    | macOS          | Linux    |
|---------------------|------------|----------------|----------|
| application 본체    | V (winget) | V (brew cask)  | V (apt)  |
| Insiders            | V          | V              | V        |
| user settings       | V          | V              | V        |
| extensions          | V          | V              | V        |
| cache               | V          | V              | V        |
| workspace storage   | V          | V              | V        |
| CLI symlink         | V (where)  | V              | V        |
| preference plist    | —          | V              | —        |
| Code-OSS / VSCodium | —          | —              | V        |
| MS apt repository   | —          | —              | V        |

## 요구 사항 (Requirements)

- Python 3.7+
- [uv](https://docs.astral.sh/uv/) (권장)

## 설치 및 실행 (Installation & Usage)

### uv로 직접 실행 (install 없이)

```bash
# 확인 prompt 후 삭제
uv run del-vscode

# 삭제 대상만 미리 확인 (실제 삭제 안 함)
uv run del-vscode --dry-run

# 확인 없이 바로 삭제
uv run del-vscode --yes

# DEBUG level verbose 출력
uv run del-vscode --dry-run --verbose
```

### uv tool로 global install

```bash
uv tool install .
del-vscode --dry-run
```

### python -m 으로 실행

```bash
uv run python -m del_vscode --dry-run
```

### CLI options

| option | 설명 |
|--------|------|
| `--dry-run` | 실제 삭제 없이 대상 경로만 출력 |
| `--yes`, `-y` | confirmation prompt skip |
| `--verbose`, `-v` | DEBUG level log 출력 |

### exit code

| code | 의미 |
|------|------|
| 0 | 모든 작업 성공 |
| 1 | 일부 작업 실패 또는 미지원 OS |

## 프로젝트 구조 (Project Structure)

```
del_vscode/
├── pyproject.toml          # project metadata, entry point
├── README.md
├── .python-version         # uv Python version pin
├── .gitignore
└── src/
    └── del_vscode/
        ├── __init__.py     # Python version check (3.7+)
        ├── __main__.py     # entry point, OS dispatch
        ├── cli.py          # argparse, user confirmation
        ├── core.py         # logging, run_command,
        │                   # expand_path, remove_path
        ├── windows.py      # Windows uninstall logic
        ├── macos.py        # macOS uninstall logic
        └── linux.py        # Linux uninstall logic
```

## 개발 (Development)

```bash
# dependency 동기화
uv sync

# dev dependency 추가 예시
uv add --dev pytest ruff mypy

# test 실행
uv run pytest

# linting
uv run ruff check src/

# type checking
uv run mypy src/
```

## 주의 사항 (Caution)

- 이 tool은 VS Code의 settings, extensions,
  workspace storage를 **실제로 삭제** 함.
- 삭제된 data는 복구 불가능함.
- 반드시 `--dry-run`으로 대상을 먼저 확인할 것을 권장함.

## License

MIT
