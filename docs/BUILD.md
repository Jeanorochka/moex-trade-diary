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

Run `uv run --no-sync python docs/generate_demo.py` after changing the sample trades. It writes the trade rows, ticker subtotals and grand total from the application’s analysis to [demo.csv](demo.csv) and updates the CSV block in each README. Use [demo-trades.csv](demo-trades.csv) as the input for version 6.1.0, which treats every row as a trade.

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
