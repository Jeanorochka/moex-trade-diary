from pathlib import Path
import sys
import tomllib


def frozen_config_dir() -> Path:
    """Keep local overrides outside the signed macOS application bundle."""
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "moex-trade-diary"
    return Path(sys.executable).resolve().parent


def report_dir(path: Path, relative_to: Path | None = None) -> Path:
    """Finder can launch from / or a read-only disk image."""
    if path.is_absolute():
        return path
    if sys.platform == "darwin" and getattr(sys, "frozen", False):
        home = Path.home()
        current = home / "BrokerReport"
        legacy = home / "TradeDiary"
        # Continue using the same report tree after an upgrade without moving files.
        if not current.is_dir() and legacy.is_dir():
            return legacy / path
        return current / path
    return relative_to / path if relative_to is not None else path


def load_config(path: str | Path = "config.toml") -> dict:
    path = Path(path)
    if not path.exists() and path.name == "config.toml" and getattr(sys, "frozen", False):
        bundled = Path(sys._MEIPASS) / "config.toml"
        if bundled.is_file():
            path = bundled
    if not path.exists():
        raise FileNotFoundError(f"Не найден config.toml: {path.resolve()}")
    with path.open("rb") as file:
        return tomllib.load(file)
