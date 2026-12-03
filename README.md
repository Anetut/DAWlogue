# Ableton VCS

Version control for Ableton Live projects. Save snapshots, browse your project's history as a tree,
and roll back to any version. Everything stays local; samples are stored only once.

## Requirements
- Windows 10/11 (uses the built-in Edge WebView2)
- Python 3.12+
- Node.js 20+ (only for building the frontend)

## Setup
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
cd frontend && npm install && npm run build
```

## Run
```
python -m ableton_vcs
```

### Development (live-reloading frontend)
```
cd frontend && npm run dev          # terminal 1
python -m ableton_vcs --dev         # terminal 2 (also enables the web inspector)
```

## Test and check
Python (from the repository root, with the virtual environment active):
```
pytest                              # all tests
pytest tests/core -v                # one folder, listing every test by name
pytest -k label                     # only tests whose name contains "label"
ruff format . && ruff check .       # format and lint
mypy                                # strict type checking (app code and tests)
```

Frontend (inside `frontend/`):
```
npm run check                       # type-check + ESLint + Prettier format check
npm run format                      # fix formatting
```

Tests live in `tests/`, which mirrors the package: `tests/core/test_version_label.py` tests
`ableton_vcs/core/version_label.py`. They use pytest with plain `assert` statements; helpers that
build test data are in `tests/builders/`. Any warning raised during the tests counts as a failure.

## Versioning
The version follows [semantic versioning](https://semver.org) and lives in one place only:
`__version__` in `ableton_vcs/__init__.py`. `pyproject.toml` reads it from there, and the app shows it
in the window header. While below 1.0, each feature raises the minor number (0.2.0 → 0.3.0) and each
fix the patch number (0.2.0 → 0.2.1).

## How it works
Snapshots are kept in a hidden `.ableton-vcs/` folder inside your project. Every file is stored once
by its content hash, so unchanged samples cost no extra disk space between versions.

## Project layout
```
ableton_vcs/            Python core
  core/                 the rules: history graph, version labels, change summaries
    models/             the data: snapshots, file manifests, project summaries, branches
  als/                  reading Ableton .als files (gzipped XML) into project summaries
  storage/              the on-disk history store
  services/             use cases: snapshot, restore, attach audio preview
  api/                  the bridge the frontend calls (window.pywebview.api)
  desktop/              the native window (pywebview)
  web/                  built frontend (generated, not committed)
frontend/               UI: plain TypeScript + HTML/CSS, built with Vite
tests/                  pytest suite, mirrors the package layout
```
