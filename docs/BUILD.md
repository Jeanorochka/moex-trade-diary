# Building BrokerReport

[Русский](../README.md) · [English](../README.en.md) · [简体中文](../README.zh-CN.md)

## Local development

Use Python 3.12 and uv. Run from the repository root with the checked-in defaults. No broker account is needed.

```sh
uv sync --locked --extra dev --python 3.12
uv run --no-sync python -m pytest
uv run --no-sync python main.py
```

For headless tests set `QT_QPA_PLATFORM=offscreen`. To analyze the included example offline, run the following command.

```sh
uv run --no-sync python main.py --analyze docs/demo-trades.csv --starting-capital 250000 --output-dir analytics
```

The desktop app remembers the language selected in the top left of any window. CLI commands default to Russian independently of that preference. Pass `--language en` or `--language zh-CN` for English or Simplified Chinese. For example, to export the full demo with portfolio metrics in English, run

```sh
uv run --no-sync python main.py --language en --analyze docs/demo.xlsx --output-dir analytics
```

## Refresh the example

Run `uv run --no-sync python docs/generate_demo.py` from the repository root. The script analyzes [demo-trades.csv](demo-trades.csv), generates the CSV preview and calls the desktop exporter for [demo.xlsx](demo.xlsx) and [demo.json](demo.json). Only the broker snapshot is simulated. The account starts with ₽250,000, has no external flows and ends with all positions closed. Risk estimates use daily trading results.

To verify the export in a packaged build, keep the XLSX and JSON together and run `BrokerReport --analyze docs/demo.xlsx --starting-capital 250000 --output-dir analytics`. The app uses the JSON to recover portfolio data. The CSV alone contains only trades.

The [four screenshots](screenshots/) show the exported workbook in reading order. Refresh them from the open workbook if the sample data or layout changes.

## Desktop packages

Use a native Windows x64, Linux x86_64 or macOS machine with the desired CPU architecture. macOS packaging uses Apple's iconutil, codesign and hdiutil. On Linux install the Qt display libraries listed in [the workflow](../.github/workflows/build-desktop.yml). The application uses the Qt 6.12 runtime supplied by PySide6.

```sh
uv pip install pyinstaller==6.21.0
uv run --no-sync python packaging/desktop.py
```

The build script opens both windows in a test profile, analyzes a sample CSV and verifies the XLSX and JSON files. The distributable ZIP, tar.gz or DMG is in `dist/`. The Mac app has an ad hoc signature and is not notarized. The Windows executable is unsigned.

## Releases

Update the project version in `pyproject.toml`, refresh `uv.lock`, and add a new `docs/releases/vX.Y.Z.md` with links for all four packages and `SHA256SUMS`. Update the download links in each README. A push to main adding or updating the notes for an unpublished version triggers publication only after all four native builds pass. A matching version tag or the manual publish option on main can also trigger a release. Existing releases are preserved.

## macOS paths

The packaged app reads optional local overrides from `~/Library/Application Support/moex-trade-diary/config.toml` and `.env` in the same folder. It defaults to `~/BrokerReport/exports` for broker reports and `~/BrokerReport/analytics` for command-line file analysis. When upgrading, an existing report directory is reused unless the new directory is present. The GUI can analyze a file without creating a copy. Keep broker credentials out of the checkout and release packages.
