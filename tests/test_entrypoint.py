import importlib.util
from pathlib import Path
import sys

import pytest

from trade_exporter import gui


def entrypoint():
    path = Path(__file__).resolve().parents[1] / "main.py"
    spec = importlib.util.spec_from_file_location("diary_entrypoint", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_plain_main_opens_the_form_with_the_application_root(monkeypatch):
    module = entrypoint()
    opened = []
    monkeypatch.setattr(sys, "argv", [str(module.ROOT_DIR / "main.py")])
    monkeypatch.setattr(gui, "run_gui", opened.append)
    monkeypatch.setattr(module, "main", lambda: (_ for _ in ()).throw(AssertionError("plain start used console input")))
    module.run()
    assert opened == [module.ROOT_DIR]


def test_command_arguments_keep_the_console_workflow(monkeypatch):
    module = entrypoint()
    ran = []
    monkeypatch.setattr(sys, "argv", [str(module.ROOT_DIR / "main.py"), "--portfolio"])
    monkeypatch.setattr(module, "main", lambda: ran.append(True))
    monkeypatch.setattr(gui, "run_gui", lambda *a: (_ for _ in ()).throw(AssertionError("CLI opened form")))
    module.run()
    assert ran == [True]


def test_macos_bundle_uses_user_settings_and_embedded_defaults(tmp_path, monkeypatch):
    from trade_exporter import cli

    bundle = tmp_path / "BrokerReport.app" / "Contents"
    resources = bundle / "Resources"
    resources.mkdir(parents=True)
    (resources / "config.toml").write_text('[app]\nbroker = "auto"\n', encoding="utf-8")
    home = tmp_path / "user"
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(resources), raising=False)
    monkeypatch.setattr(sys, "executable", str(bundle / "MacOS" / "BrokerReport"))
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(sys, "argv", [sys.executable, "-psn_0_12345"])
    module = entrypoint()
    settings = home / "Library" / "Application Support" / "moex-trade-diary"
    opened = []
    dotenv_paths = []
    monkeypatch.setattr(gui, "run_gui", opened.append)
    monkeypatch.setattr(gui, "load_dotenv", lambda dotenv_path: dotenv_paths.append(dotenv_path))
    module.run()
    assert opened == [settings]
    assert cli.parse_args([]).config == settings / "config.toml"
    assert gui._read_config(settings)["app"]["broker"] == "auto"
    assert dotenv_paths == [settings / ".env"]
    settings.mkdir(parents=True)
    (settings / "config.toml").write_text('[app]\nbroker = "finam"\n', encoding="utf-8")
    assert gui._read_config(settings)["app"]["broker"] == "finam"
    argv = gui.build_export_args(
        "finam", "demo", "01.01.25", "02.01.25", "100", config_path=settings / "config.toml",
    )
    assert Path(argv[argv.index("--output-dir") + 1]) == (home / "BrokerReport" / "exports").resolve()


@pytest.mark.parametrize("folder", ["exports", "analytics"])
def test_macos_report_directory_upgrade(tmp_path, monkeypatch, folder):
    from trade_exporter.config import report_dir

    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "darwin")
    current = tmp_path / "BrokerReport"
    legacy = tmp_path / "TradeDiary"
    relative = Path(folder)
    legacy.touch()
    assert report_dir(relative) == current / folder
    legacy.unlink()
    (legacy / folder).mkdir(parents=True)
    old_report = legacy / folder / "existing.xlsx"
    old_report.write_bytes(b"sample")
    assert report_dir(relative) == legacy / folder
    assert not current.exists()
    (current / folder).mkdir(parents=True)
    assert report_dir(relative) == current / folder
    assert report_dir(old_report) == old_report
    assert old_report.read_bytes() == b"sample"


def test_windowed_macos_analysis_writes_outside_source_directory(tmp_path, monkeypatch):
    source_dir = tmp_path / "volume"
    source_dir.mkdir()
    source = source_dir / "sample.csv"
    source.write_text(
        "date,ticker,entry_price,exit_price,gross_pnl,commission\n2026-01-01,AAA,10,12,20,2\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(source_dir)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(sys, "argv", ["BrokerReport", "--analyze", str(source)])
    with monkeypatch.context() as streams:
        streams.setattr(sys, "stdout", None)
        streams.setattr(sys, "stderr", None)
        module = entrypoint()
        try:
            module.run()
        finally:
            sys.stdout.close()
            sys.stderr.close()
    assert list(source_dir.iterdir()) == [source]
    result = tmp_path / "BrokerReport" / "analytics"
    assert {file.suffix for file in result.iterdir()} == {".json", ".xlsx"}


def test_self_test_opens_both_windows_without_user_credentials(monkeypatch):
    from trade_exporter.ui.windows import ExportWindow

    module = entrypoint()
    monkeypatch.setattr(sys, "argv", ["BrokerReport", "--self-test"])
    monkeypatch.setattr(gui, "create_broker", lambda *args: pytest.fail("self-test used a broker"))
    monkeypatch.setattr(ExportWindow, "prompt_for_tokens", lambda *args: pytest.fail("self-test asked for tokens"))
    monkeypatch.setattr("trade_exporter.ui.windows.load_tokens", lambda *args: pytest.fail("read credentials"))
    visible = []
    original = ExportWindow.open_analysis

    def track_windows(window):
        original(window)
        visible.append((window.isVisible(), window.analysis_window.isVisible()))
        assert window.token_path.parent == window.root_dir

    monkeypatch.setattr(ExportWindow, "open_analysis", track_windows)
    module.run()
    assert visible == [(True, True)]
