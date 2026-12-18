# Python

**Official docs:** https://docs.python.org/3/ · packaging: https://packaging.python.org/
**llms.txt:** Not checked from our build machine. Run `python3 ../mnc-llms-txt/scripts/llms.py fetch <docs URL>` to see if one exists today.

| Job | Default for a new project | Notes |
|---|---|---|
| Project and packages | uv with `pyproject.toml`, or the repo's pip, Poetry or PDM | one lockfile |
| Format and lint | Ruff (`ruff format`, `ruff check`) | replaces Black, isort and Flake8 |
| Types | type hints on public functions; mypy or Pyright in CI | |
| Tests | pytest | fixtures over setUp; `tmp_path` for files |
| Data models and validation | dataclasses inside; Pydantic at the edges | |
| HTTP client | httpx or requests | set timeouts |
| Docs | Google-style or NumPy-style docstrings; Sphinx or MkDocs | |

**Doc comments:** a docstring on every public module, class and function: one-line summary, `Args:`, `Returns:`, `Raises:`.

**Idioms:** follow PEP 8; `pathlib` over `os.path`; f-strings; context managers for files and locks; `logging` over `print` in libraries; `if __name__ == "__main__":` for scripts.

**Mistakes models make:** mutable default arguments; bare `except:`; no timeout on network calls; naive datetimes (use `zoneinfo` and aware times); Python 2 idioms; `pip install` into the system Python.
