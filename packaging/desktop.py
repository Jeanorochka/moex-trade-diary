"""Build, test and package BrokerReport on a native desktop runner."""

import json
import os
from pathlib import Path
import platform
import plistlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
APP_NAME = "BrokerReport"
MAC = sys.platform == "darwin"
WINDOWS = sys.platform == "win32"
ARCH = platform.machine().lower().replace("amd64", "x86_64")


def desktop_icon(work):
    from PySide6.QtCore import QSize
    from PySide6.QtGui import QImageReader

    def render(path, size):
        reader = QImageReader(str(ROOT / "packaging/broker-report.svg"))
        reader.setScaledSize(QSize(size, size))
        if not reader.read().save(str(path)):
            raise RuntimeError(f"Could not render {path.name}")

    if WINDOWS:
        icon = work / f"{APP_NAME}.ico"
        render(icon, 256)
    else:
        icon = work / f"{APP_NAME}.icns"
        images = work / f"{APP_NAME}.iconset"
        images.mkdir()
        for size in (16, 32, 128, 256, 512):
            render(images / f"icon_{size}x{size}.png", size)
            render(images / f"icon_{size}x{size}@2x.png", size * 2)
        subprocess.run(["iconutil", "-c", "icns", images, "-o", icon], check=True)
    return icon


def build(work):
    # Only the public defaults and the application's SVGs belong in a release.
    settings = tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8"))
    if settings["app"].get("default_account_id") or any(
        section.get("token") for section in settings.values()
    ):
        raise ValueError("Build with the default config.toml, without broker credentials")
    options = [
        "--noconfirm", "--clean", "--noupx", "--name", APP_NAME,
        "--specpath", work, "--workpath", work / "build", "--distpath", DIST,
        "--paths", ROOT / "src", "--python-option", "X utf8",
        "--add-data", f"{ROOT / 'config.toml'}:.",
        "--add-data", f"{ROOT / 'src/trade_exporter/ui/icons/*.svg'}:trade_exporter/ui/icons",
        "--hidden-import", "PySide6.QtSvg",
    ]
    for package in ("polars", "_polars_runtime_32", "orjson", "primp", "fastexcel", "xlsxturbo"):
        options.extend(["--collect-all", package])
    if WINDOWS or MAC:
        options.extend(["--icon", desktop_icon(work)])
    if MAC:
        options.extend(["--onedir", "--windowed", "--target-arch", ARCH,
                        "--osx-bundle-identifier", "io.github.jeanorochka.moex-trade-diary"])
    else:
        options.append("--onefile")
    if WINDOWS:
        options.extend(["--hide-console", "hide-early", "--collect-data", "tzdata"])
    subprocess.run([sys.executable, "-m", "PyInstaller", *options, ROOT / "main.py"],
                   cwd=ROOT, check=True)


def smoke_test(program, work):
    # Run outside the checkout with a disposable user profile and sample data.
    home = work / "profile"
    home.mkdir()
    env = os.environ.copy()
    for key in ("QT_PLUGIN_PATH", "PYTHONHOME", "PYTHONPATH", "F.INVEST_TOKEN",
                "T.INVEST_TOKEN", "B.INVEST_TOKEN"):
        env.pop(key, None)
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_DATA_HOME", "XDG_CONFIG_HOME"):
        env[key] = str(home)
    env["QT_QPA_PLATFORM"] = "cocoa" if MAC else "offscreen"
    source = work / "sample.csv"
    source.write_text("date,ticker,entry_price,exit_price,gross_pnl,commission\n"
                      "2026-01-01,AAA,10,12,20,2\n", encoding="utf-8")

    def run(*args):
        print(f"Testing {program.name} {args[0]}", flush=True)
        subprocess.run([program, *args], env=env, cwd=work, check=True,
                       timeout=120, stdin=subprocess.DEVNULL)

    run("--help")
    run("--self-test")
    for language, sheet in (("ru", "Отчёт"), ("en", "Report"), ("zh-CN", "报表")):
        reports = work / language
        run("--analyze", source, "--language", language, "--output-dir", reports)
        workbook, = reports.glob("*.xlsx")
        sidecar, = reports.glob("*.json")
        with zipfile.ZipFile(workbook) as archive:
            if archive.testzip() is not None or sheet not in archive.read("xl/workbook.xml").decode():
                raise RuntimeError(f"Invalid XLSX export for {language}")
        if not json.loads(sidecar.read_bytes()):
            raise RuntimeError("Empty JSON export")


def package_mac(version, work):
    app = DIST / f"{APP_NAME}.app"
    plist = app / "Contents/Info.plist"
    info = plistlib.loads(plist.read_bytes())
    info.update(CFBundleDisplayName=APP_NAME, CFBundleName=APP_NAME,
                CFBundleShortVersionString=version, CFBundleVersion=version,
                CFBundleDevelopmentRegion="ru", LSApplicationCategoryType="public.app-category.finance",
                LSMinimumSystemVersion="15.0" if ARCH == "arm64" else "14.0")
    plist.write_bytes(plistlib.dumps(info))
    # PyInstaller signs nested libraries. Re-seal the bundle after editing its plist.
    subprocess.run(["codesign", "--force", "--sign", "-", "--timestamp=none", app], check=True)
    subprocess.run(["codesign", "--verify", "--verbose=2", app], check=True)
    smoke_test(app / "Contents/MacOS" / APP_NAME, work)
    stage = work / "image"
    stage.mkdir()
    shutil.copytree(app, stage / app.name, symlinks=True)
    (stage / "Applications").symlink_to("/Applications", target_is_directory=True)
    image = DIST / f"{APP_NAME}-{version}-macOS-{ARCH}.dmg"
    subprocess.run(["hdiutil", "create", "-volname", APP_NAME, "-srcfolder", stage,
                    "-format", "UDZO", "-ov", image], check=True)
    subprocess.run(["hdiutil", "verify", image], check=True)


def main():
    if not (MAC or WINDOWS or sys.platform == "linux") or ARCH not in (
        {"x86_64", "arm64"} if MAC else {"x86_64"}
    ):
        raise SystemExit(f"Unsupported platform: {sys.platform} {ARCH}")
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise SystemExit("Expected a release version in pyproject.toml")
    with tempfile.TemporaryDirectory(prefix="broker-report-") as directory:
        work = Path(directory)
        build(work)
        if MAC:
            package_mac(version, work)
            return
        program = DIST / (f"{APP_NAME}.exe" if WINDOWS else APP_NAME)
        smoke_test(program, work)
        if WINDOWS:
            with zipfile.ZipFile(DIST / f"{APP_NAME}-{version}-Windows-x64.zip", "w") as archive:
                archive.write(program, program.name)
        else:
            with tarfile.open(DIST / f"{APP_NAME}-{version}-Linux-x86_64.tar.gz", "w:gz") as archive:
                item = archive.gettarinfo(str(program), arcname=program.name)
                item.uid = item.gid = 0
                item.uname = item.gname = ""
                with program.open("rb") as binary:
                    archive.addfile(item, binary)


if __name__ == "__main__":
    main()
