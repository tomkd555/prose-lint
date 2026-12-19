"""setup.py - install the linters prose-lint drives into ~/.prose-lint.

    python setup.py

Copies the textlint and vale configs from assets/ to ~/.prose-lint (or
$PROSE_LINT_HOME), runs `npm install` for textlint and `vale sync` for the vale
packages, and copies the sample registers to vocabulary.md, academic.md,
translationese.md, slop.md and remnants.md unless they are already there. The directory
sits outside the plugin, so an update of the plugin keeps it; a register that
differs from the shipped sample is named so the new rows can be merged. Safe to run again: package.json, the prh rule file, the fukushi dictionary
and the AISigns and JaEnglish vale styles are refreshed, while a config file already in place (.textlintrc*.json,
.vale.ini) is kept as edited.

When vale or npm is not on PATH, the pinned release below is downloaded from
its official site, checked against its SHA-256 and unpacked under the home:
vale to bin/, Node with npm to node/. A failed download or a failing npm or
vale is reported and skipped. On success the plugin version goes to
.setup-version, which the plugin's SessionStart hook compares to decide on a
rerun.
"""

import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
HOME = Path(os.environ.get("PROSE_LINT_HOME") or Path.home() / ".prose-lint")
PLUGIN_JSON = Path(__file__).resolve().parents[3] / ".claude-plugin" / "plugin.json"
WINDOWS = sys.platform == "win32"

VALE = "3.29.0"
NODE = "v26.14.0"
# SHA-256 from vale_<VALE>_checksums.txt and node's SHASUMS256.txt.
SHA256 = {
    f"vale_{VALE}_Linux_64-bit.tar.gz": "00356ae1bacd1160aa415664f3ed0d34ce9ef5319c61d31123a97366ea1a2f64",
    f"vale_{VALE}_Linux_arm64.tar.gz": "ffff63b3aaf97ca3c7e0a0c5226a8ddf7c21f21f1695e40461b0037d2189ba74",
    f"vale_{VALE}_Windows_64-bit.zip": "5977efcb833248b69c870759c74d368cdaf8845103ac59b986cad1467affc1a0",
    f"vale_{VALE}_Windows_arm64.zip": "139641ed5ef31b6a4b05b93570aa1be4246e64816c55fe20724abd07821d2c7c",
    f"vale_{VALE}_macOS_64-bit.tar.gz": "5c983d634074ea0a7a9b40e6450dff1035f2b406a3f79b130ec4cddd8ff14675",
    f"vale_{VALE}_macOS_arm64.tar.gz": "62b0eb911aa9255ad4520afa5284d0b8a27f11eea5ffe40390a1eaaca9baab73",
    f"node-{NODE}-darwin-arm64.tar.gz": "1c65aaa7d4f1a86e3448f09c536ea45f6e23e2ef472390eee080e9a8deb9a1fe",
    f"node-{NODE}-darwin-x64.tar.gz": "beb83702da2b17cef03a9b714ece776ccdc4cc424c21d6403e4f5d12d9a74ce8",
    f"node-{NODE}-linux-arm64.tar.gz": "206121672327663b8b41d73a3a72bd412f4e5d336aad55cbdb3abe4af06787c7",
    f"node-{NODE}-linux-x64.tar.gz": "a7fa9204c3f21869de0e3e6658ad8fbd119ade99de373d5791c3b72a7f34341c",
    f"node-{NODE}-win-arm64.zip": "0ac064b041fe012ca8f95ee97f021f1d9538bb01b891d069a26a1874d1a17c20",
    f"node-{NODE}-win-x64.zip": "3a86e25cddbf8d669289f91130c59ba6b0d4a0f4726a5a1d85f26ea50806920c",
}


def arm() -> bool:
    return platform.machine().lower() in ("arm64", "aarch64")


def fetch(url: str, name: str) -> bytes:
    """Download url and return its bytes once they match the pinned SHA-256 of name."""
    print(f"download: {url}")
    with urllib.request.urlopen(url, timeout=120) as resp:
        data = resp.read()
    if hashlib.sha256(data).hexdigest() != SHA256[name]:
        raise ValueError(f"SHA-256 mismatch for {name}")
    return data


def unpack(data: bytes, name: str, dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    if name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            z.extractall(dest)
    else:
        with tarfile.open(fileobj=io.BytesIO(data)) as t:
            if hasattr(tarfile, "data_filter"):
                t.extractall(dest, filter="data")
            else:
                t.extractall(dest)


def ensure_vale():
    """Put the pinned vale in HOME/bin when no vale is on PATH."""
    exe = HOME / "bin" / ("vale.exe" if WINDOWS else "vale")
    if shutil.which("vale") or exe.exists():
        return
    osname = "Windows" if WINDOWS else "macOS" if sys.platform == "darwin" else "Linux"
    name = f"vale_{VALE}_{osname}_{'arm64' if arm() else '64-bit'}.{'zip' if WINDOWS else 'tar.gz'}"
    try:
        data = fetch(
            f"https://github.com/vale-cli/vale/releases/download/v{VALE}/{name}", name
        )
        tmp = HOME / "bin" / ".vale-unpack"
        shutil.rmtree(tmp, ignore_errors=True)
        unpack(data, name, tmp)
        shutil.move(str(tmp / exe.name), exe)
        shutil.rmtree(tmp, ignore_errors=True)
        exe.chmod(0o755)
    # aislop-ignore-next-line ai-slop/swallowed-exception -- setup goes on; the vale layer then reports "skip"
    except (OSError, ValueError, KeyError) as exc:
        print(f"fail: vale download: {exc}")


def ensure_node():
    """Put the pinned Node with npm in HOME/node when no npm is on PATH."""
    if shutil.which("npm") or (HOME / "node").exists():
        return
    osname = "win" if WINDOWS else "darwin" if sys.platform == "darwin" else "linux"
    stem = f"node-{NODE}-{osname}-{'arm64' if arm() else 'x64'}"
    name = stem + (".zip" if WINDOWS else ".tar.gz")
    try:
        data = fetch(f"https://nodejs.org/dist/{NODE}/{name}", name)
        unpack(data, name, HOME)
        (HOME / stem).rename(HOME / "node")
    # aislop-ignore-next-line ai-slop/swallowed-exception -- setup goes on; the npm steps then report "skip"
    except (OSError, ValueError, KeyError) as exc:
        print(f"fail: node download: {exc}")


def tool_path():
    """Put HOME/bin and the downloaded Node in front of PATH for npm and vale."""
    dirs = [HOME / "bin", HOME / "node" if WINDOWS else HOME / "node" / "bin"]
    os.environ["PATH"] = os.pathsep.join([*map(str, dirs), os.environ.get("PATH", "")])


def run(tool, args, cwd) -> bool:
    exe = shutil.which(tool)
    if not exe:
        print(f"skip: {tool} not found on PATH")
        return False
    print(f"run: {tool} {' '.join(args)} in {cwd}")
    try:
        subprocess.run([exe, *args], cwd=cwd, check=True)
    except subprocess.CalledProcessError as exc:
        print(
            f"fail: {tool} exited {exc.returncode}; rerun setup.py once the cause is fixed"
        )
        return False
    return True


def same(a: Path, b: Path) -> bool:
    """Compare two text files, ignoring CRLF against LF from a git checkout."""
    return a.read_bytes().replace(b"\r\n", b"\n") == b.read_bytes().replace(
        b"\r\n", b"\n"
    )


def copy_tree(src: Path, dst: Path):
    """Copy src into dst; a dotfile the user edited is kept, everything else is refreshed."""
    for path in src.rglob("*"):
        if path.is_dir():
            continue
        target = dst / path.relative_to(src)
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.name.startswith("."):
            # The copy of the last shipped config tells an untouched config from an edited one.
            shipped = target.with_name(target.name + ".shipped")
            edited = target.exists() and not (
                shipped.exists() and same(shipped, target)
            )
            shutil.copy(path, shipped)
            if edited and not same(target, path):
                # A kept config can name a rule package this release dropped.
                print(
                    f"kept: {target} differs from the shipped {path}; merge the changes by hand"
                )
                continue
        shutil.copy(path, target)


def main():
    HOME.mkdir(parents=True, exist_ok=True)
    for name in ("textlint", "vale"):
        copy_tree(ASSETS / name, HOME / name)
    tool_path()
    ensure_node()
    ensure_vale()
    ok = run("npm", ["install", "--no-audit", "--no-fund"], HOME / "textlint")
    ok &= run(
        "vale", ["--config", str(HOME / "vale" / ".vale.ini"), "sync"], HOME / "vale"
    )
    for sample, name in (
        ("vocabulary.sample.md", "vocabulary.md"),
        ("academic.sample.md", "academic.md"),
        ("translationese.sample.md", "translationese.md"),
        ("slop.sample.md", "slop.md"),
        ("remnants.sample.md", "remnants.md"),
    ):
        if not (HOME / name).exists():
            shutil.copy(ASSETS / sample, HOME / name)
        elif (HOME / name).read_bytes() != (ASSETS / sample).read_bytes():
            print(
                f"kept: {HOME / name} differs from the shipped {ASSETS / sample}; merge new rows by hand"
            )
    if ok:
        version = (
            json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))["version"]
            if PLUGIN_JSON.exists()
            else "manual"
        )
        (HOME / ".setup-version").write_text(version + "\n", encoding="utf-8")
    print(f"ready: {HOME}")


if __name__ == "__main__":
    sys.exit(main())
