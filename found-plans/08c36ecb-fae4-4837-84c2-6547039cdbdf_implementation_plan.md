# Windows Compatibility & Test Suite Resolution Plan

Comprehensive technical plan to ensure the repository builds, runs, passes all tests, and handles cross-platform execution on Windows (Win32 / PowerShell / Command Prompt).

## User Review Required

> [!IMPORTANT]
> - Python 3.8.10 is installed on this machine. Several files used Python 3.9+ type hint syntax (`list[list[int]]`) without `from __future__ import annotations`. Adding future annotations makes the codebase fully compatible with Python 3.8+.
> - Standard file writing in Python on Windows defaults to CP1252 encoding, which causes `UnicodeEncodeError` when writing UTF-8 characters like math symbols (`\u2248`) or emojis (`\u2705`). We will ensure explicit `encoding='utf-8'` is used across file operations.
> - POSIX-specific calls (`signal.SIGALRM`, `signal.alarm`, `import resource`, `os.killpg`, `termios`) will be guarded with cross-platform alternatives (`sys.platform != 'win32'`).

## Proposed Changes

### 1. File Encoding Fixes (CP1252 -> UTF-8)

#### [MODIFY] [benchmark_reporter.py](file:///c:/Users/jerem/octotetrahedral-agi/benchmarks/benchmark_reporter.py)
- Explicitly pass `encoding="utf-8"` when writing report markdown and JSON files to prevent `UnicodeEncodeError`.

#### [MODIFY] [run_all_benchmarks.py](file:///c:/Users/jerem/octotetrahedral-agi/benchmarks/run_all_benchmarks.py)
- Wrap `import resource` with `if sys.platform != "win32"` fallback.
- Ensure logger file handlers write with `encoding="utf-8"`.

---

### 2. Python 3.8 Generic Type Annotation Compatibility

#### [MODIFY] [ccl_unified_benchmark.py](file:///c:/Users/jerem/octotetrahedral-agi/ccl_unified_benchmark.py)
- Add `from __future__ import annotations` at the top of the file to support `list[list[int]]` on Python 3.8.

---

### 3. Cross-Platform OS & Signal Adaptations

#### [MODIFY] [omega_engine.py](file:///c:/Users/jerem/octotetrahedral-agi/transcendplex_omega/omega_engine.py)
- Guard `signal.SIGALRM` and `signal.alarm` calls with `hasattr(signal, "SIGALRM")` so Windows does not throw `AttributeError`.

#### [MODIFY] [ngvt_startup.py](file:///c:/Users/jerem/octotetrahedral-agi/ngvt_startup.py)
- Replace `os.killpg` with `os.kill(pid, signal.SIGTERM)` or Windows process termination logic when running on `sys.platform == 'win32'`.

#### [MODIFY] [hardened_sandbox.py](file:///c:/Users/jerem/octotetrahedral-agi/security-monitor/src/browser/hardened_sandbox.py)
- Guard `import resource` with `try...except ImportError` so it safely degrades on Windows.

---

### 4. Test & Integration Fixes

#### [MODIFY] [test_openclaw_integration.py](file:///c:/Users/jerem/octotetrahedral-agi/tests/test_openclaw_integration.py)
- Replace hardcoded Mac path `/Users/evanpieser/.openclaw/identity/device.json` and `/tmp/farts_oc_benchmark` with mock structures or `tempfile.gettempdir()` / `Path.home()`.

#### [MODIFY] [inference_service.py](file:///c:/Users/jerem/octotetrahedral-agi/inference_service.py) / [test_production_pipeline.py](file:///c:/Users/jerem/octotetrahedral-agi/tests/test_production_pipeline.py)
- Support re-assigning or updating `monitor` on `InferenceService` instance so `test_coherence_monitoring_records_and_alerts` succeeds.

#### [MODIFY] [test_metrics_recorder.py](file:///c:/Users/jerem/octotetrahedral-agi/tests/test_metrics_recorder.py) & [test_monitoring_integration.py](file:///c:/Users/jerem/octotetrahedral-agi/tests/test_monitoring_integration.py)
- Fix global wrapper attribute access for `forward` patching during test runs.

---

## Verification Plan

### Automated Tests
- Run full pytest suite across root and `tests/` directory:
  ```powershell
  python -m pytest tests/ test_*.py
  ```
- Run diagnostic health check:
  ```powershell
  python health_check.py
  ```

### Manual Verification
- Verify clean pass without any `UnicodeEncodeError`, `AttributeError`, or `TypeError` under Windows environment.
