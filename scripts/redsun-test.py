#!/usr/bin/env python3
"""Prepare an isolated copy of the supplied RedSun engine and optionally test it on Windows."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

ARCHIVE_SHA = "9faba5d0b55c930742f0992183a9ae501fadccca2ff6eeb8f75a07ba8f214213"
ENGINE_SHA = "0fa10baba3d8d8b34462f701654b77475a8df3612ba1c6889f01406ce441a52c"
def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("data", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--sevenzip", default="7z")
    p.add_argument("--cell", default="Seyda Neen")
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--launch", action="store_true")
    a = p.parse_args()
    if a.smoke and a.launch:
        p.error("Choose only one runtime mode")
    if (a.smoke or a.launch) and os.name != "nt":
        p.error("Runtime requires Windows")
    archive, data, root = a.archive.resolve(strict=True), a.data.resolve(strict=True), a.output.resolve()
    if digest(archive) != ARCHIVE_SHA:
        raise SystemExit("Unexpected RedSun archive checksum")
    expected_data = {
        "Morrowind.esm": "5c3c8c2cbd20e25901b59b3ece33d36b7ef0e3d60ad8d11828bcc61a5ead1647",
        "Morrowind.bsa": "3dcd5e6bfa08245521a53374bf733ee5c920df49103898a15aa31144ad64cf48",
    }
    for n, expected in expected_data.items():
        if not (data / n).is_file():
            raise SystemExit("Missing base-game asset: " + n)
        if digest(data / n) != expected:
            raise SystemExit("Base-game asset checksum differs from reference: " + n)
    if root.exists():
        raise SystemExit("Choose a new test directory")
    root.mkdir(parents=True)
    engine = root / "engine"
    engine.mkdir()
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staging = Path(tmp)
        subprocess.run([a.sevenzip, "x", "-y", "-o" + str(staging), str(archive)], check=True, stdout=subprocess.DEVNULL)
        for f in staging.iterdir():
            if f.is_file() and (f.suffix.lower() == ".dll" or f.name.lower() in {"openmw.exe", "defaults.bin", "gamecontrollerdb.txt"}):
                shutil.copy2(f, engine / f.name)
            elif f.is_dir() and f.name in {"osgPlugins-3.6.5", "platforms", "imageformats", "iconengines", "styles"}:
                shutil.copytree(f, engine / f.name)
        if digest(engine / "openmw.exe") != ENGINE_SHA:
            raise SystemExit("Unexpected engine executable checksum")
        subprocess.run([a.sevenzip, "x", "-y", "-o" + str(engine), str(staging / "resources.7z")], check=True, stdout=subprocess.DEVNULL)
        fallback = [s for s in (staging / "openmw.cfg").read_text(encoding="utf-8-sig").splitlines() if s.startswith("fallback=")]
    resources = engine / "resources"
    required_dlls = ("OpenAL32.dll", "SDL2.dll", "MyGUIEngine.dll", "osg.dll", "osgViewer.dll", "OpenThreads.dll", "avcodec-62.dll")
    dll_names = {p.name.lower() for p in engine.glob("*.dll")}
    missing = [n for n in required_dlls if n.lower() not in dll_names]
    if missing:
        raise SystemExit("Missing packaged runtime DLLs: " + ", ".join(missing))
    if a.smoke or a.launch:
        system32 = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"
        for n in ("MSVCP140.dll", "VCRUNTIME140.dll", "VCRUNTIME140_1.dll"):
            if not (system32 / n).is_file() and n.lower() not in dll_names:
                raise SystemExit("Install Microsoft Visual C++ x64 Redistributable: missing " + n)
    if not (resources / "vfs").is_dir() or not (resources / "vfs-mw").is_dir() or not fallback:
        raise SystemExit("Incomplete engine resources/configuration")
    profile, user = root / "profile", root / "userdata"
    profile.mkdir()
    user.mkdir()
    (user / "data").mkdir()
    def q(path):
        return '"' + path.as_posix() + '"'
    # Do not reuse the supplied machine-specific config or prior mod list.
    (engine / "openmw.cfg").write_text("\n".join([
        "config=" + q(profile), "user-data=" + q(user),
        "data-local=" + q(user / "data"), "resources=" + q(resources),
        *fallback]) + "\n", encoding="utf-8")
    lines = ["replace=config", "replace=data", "replace=content", "replace=fallback-archive",
             "encoding=win1252", "data=" + q(resources / "vfs-mw"), "data=" + q(data),
             "fallback-archive=Morrowind.bsa", "content=Morrowind.esm"]
    if not (resources / "vfs-mw").is_dir():
        lines.remove("data=" + q(resources / "vfs-mw"))
    for game in ("Tribunal", "Bloodmoon"):
        if (data / (game + ".esm")).is_file() and (data / (game + ".bsa")).is_file():
            lines += ["fallback-archive=" + game + ".bsa", "content=" + game + ".esm"]
    (profile / "openmw.cfg").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (profile / "settings.cfg").write_text("[Video]\nresolution x = 1280\nresolution y = 720\nfullscreen = false\nframerate limit = 30\n[General]\nscreenshot format = png\n[GUI]\ncontroller menus = true\n", encoding="utf-8")
    exe = engine / "openmw.exe"
    command = [str(exe), "--replace", "config", "--config", str(profile),
               "--user-data", str(user), "--data-local", str(user / "data"),
               "--resources", str(resources), "--skip-menu", "--start", a.cell, "--no-sound"]
    print("RedSun isolated profile prepared; old mods and saves excluded.")
    if a.launch:
        subprocess.run(command, cwd=engine, check=True)
        return
    if not a.smoke:
        return
    evidence = root / "evidence"
    evidence.mkdir()
    report = {"engine_sha256": ENGINE_SHA, "requested_cell": a.cell,
              "result": "FAILED_OR_UNVERIFIED", "screenshot": False}
    child = None
    try:
        child = subprocess.Popen(command, cwd=engine, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Require a genuine engine-produced PNG. Never capture the desktop or another window.
        deadline = time.monotonic() + 90
        first = time.monotonic()
        last_key = 0
        u32 = ctypes.windll.user32
        while time.monotonic() < deadline:
            if child.poll() is not None:
                raise RuntimeError("RedSun exited before screenshot; code " + str(child.returncode))
            if time.monotonic() - first > 30 and time.monotonic() - last_key > 5:
                pid = ctypes.c_ulong()
                u32.GetWindowThreadProcessId(u32.GetForegroundWindow(), ctypes.byref(pid))
                if pid.value == child.pid:
                    u32.keybd_event(0x7B, 0, 0, 0)  # F12
                    u32.keybd_event(0x7B, 0, 2, 0)
                    last_key = time.monotonic()
            for shot in (user / "screenshots").glob("*.png"):
                try:
                    raw = shot.read_bytes()
                    if len(raw) > 1024 and raw[:8] == b"\x89PNG\r\n\x1a\n" and raw[-8:] == b"IEND\xaeB\x60\x82":
                        shutil.copy2(shot, evidence / "redsun-candidate.png")
                        report.update(result="SCREENSHOT_CAPTURED_REVIEW_REQUIRED", screenshot=True)
                        return
                except OSError:
                    pass
            time.sleep(1)
        raise RuntimeError("No engine screenshot: interactive desktop, graphics or startup may be unavailable")
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        (evidence / "result.json").write_text(json.dumps(report, indent=2) + "\n")
if __name__ == "__main__":
    main()
