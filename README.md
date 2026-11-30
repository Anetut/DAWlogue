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
pip install -r requirements.txt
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

## Test
```
python -m unittest                  # Python core
cd frontend && npm run typecheck    # TypeScript
```

## How it works
Snapshots are kept in a hidden `.ableton-vcs/` folder inside your project. Every file is stored once
by its content hash, so unchanged samples cost no extra disk space between versions.

## Project layout
```
ableton_vcs/            Python core
  domain/               pure data and logic (snapshots, version labels, history graph)
  als/                  reading Ableton .als files (gzipped XML) into project summaries
  storage/              the on-disk history store
  services/             use cases: snapshot, restore, attach audio preview
  api/                  the bridge the frontend calls (window.pywebview.api)
  desktop/              the native window (pywebview)
  web/                  built frontend (generated, not committed)
frontend/               UI: plain TypeScript + HTML/CSS, built with Vite
tests/                  unittest suite, mirrors the package layout
```
