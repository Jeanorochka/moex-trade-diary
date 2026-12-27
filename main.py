import os
from pathlib import Path
import sys


# Windowed PyInstaller apps can start without a terminal, even for --analyze.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


from trade_exporter.cli import main
from trade_exporter.config import frozen_config_dir


ROOT_DIR = frozen_config_dir() if getattr(sys, "frozen", False) else Path(__file__).resolve().parent


def run():
    args = sys.argv[1:]
    if args == ["--self-test"]:
        from trade_exporter.gui import run_gui

        run_gui(ROOT_DIR, self_test=True)
    elif not args or (sys.platform == "darwin" and len(args) == 1 and args[0].startswith("-psn_")):
        from trade_exporter.gui import run_gui

        run_gui(ROOT_DIR)
    else:
        main()


if __name__ == "__main__":
    run()
