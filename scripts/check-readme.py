"""Run the committed proctail README in an independent Blood project."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/magimetal/blood-proctail.git"
CAPS = "[.Clock, .Process, .Scheduler]"


def block(readme, heading):
    section = re.search(rf"(?ms)^## {heading}\n(.*?)(?=^## |\Z)", readme)
    blocks = re.findall(r"(?ms)^\x60{3}blood\n(.*?)^\x60{3}$", section[1]) if section else []
    if len(blocks) != 1:
        raise SystemExit(f"Expected one Blood block under ## {heading}")
    return blocks[0]


def validate_caps(manifest):
    # Match from left to right so // inside a string does not start a comment.
    declarations = re.sub(
        r'//[^\n]*|\br(?P<hashes>#*)".*?"(?P=hashes)|""".*?"""|"(?:\\.|[^"\\])*"',
        " ", manifest, flags=re.DOTALL,
    )
    grants = re.findall(r"\bcaps:\s*(\[[^\]]*\])", declarations)
    if grants != [CAPS, CAPS] or re.search(r"\b(?:grants|test_caps|ffi|allow_ffi|allow_callbacks):", declarations):
        raise SystemExit(f"Install must use only {CAPS} for the project and dependency")


def validate_lock(locked, url, pin):
    records = re.findall(r"LockedDep\s*\{([^{}]*)\}", locked)
    expected = {"name": '"proctail"', "version": '"0.1.1"', "url": f'"{url}"',
                "commit": f'"{pin}"', "caps": CAPS}
    if len(records) == 1:
        fields = re.findall(r"(?m)^\s+(\w+): (.+)$", records[0])
        source = {k: v for k, v in fields if k != "hash"}
        if len(fields) == len(dict(fields)) and source in (expected, {**expected, "path": '"."'}):
            return
    raise SystemExit(f"Unexpected dependency version, source or grants in the consumer lock:\n{locked}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--local", action="store_true", help="use a disposable Git copy of HEAD")
    mode.add_argument("--public", action="store_true", help="fetch HEAD from the canonical HTTPS URL")
    args = parser.parse_args()

    # Keep the selected compiler, but ignore Git URL rewrites, credential helpers,
    # other Blood overrides and the caller's package cache.
    env = {k: v for k, v in os.environ.items()
           if k == "BLOOD_CC" or not k.startswith(("GIT_", "BLOOD_"))}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
               GIT_ALLOW_PROTOCOL="https:file" if args.local else "https", BLOOD_TOOLCHAIN_AUTO="0")

    def git(*argv):
        return subprocess.check_output(["git", *argv], cwd=ROOT, env=env, text=True)

    pin = git("rev-parse", "HEAD").strip()
    readme = git("show", f"{pin}:README.md")
    manifest = block(readme, "Install")
    if manifest.count(URL) != 1 or manifest.count("FULL_COMMIT_SHA") != 1:
        raise SystemExit("Expected one canonical URL and one full-commit placeholder in Install")
    validate_caps(manifest)
    manifest = manifest.replace("FULL_COMMIT_SHA", pin)

    with tempfile.TemporaryDirectory(prefix="proctail-readme-") as scratch:
        folder = Path(scratch).resolve()
        if any((p / name).exists() for p in folder.parents
               for name in (".git", "package.blood", "workspace.blood")):
            raise SystemExit("Set TMPDIR outside any Git checkout or Blood workspace")
        env.update(BLOOD_PKG_CACHE=str(folder / "cache"), BLOOD_DB=str(folder / "store"))
        url = URL
        if args.local:
            bare = folder / "source.git"
            url = bare.as_uri()
            if "%" in url:
                raise SystemExit("Blood 0.0.30 needs a TMPDIR without spaces or special characters for local Git")
            git("clone", "--quiet", "--bare", "--no-local", str(ROOT), str(bare))
            manifest = manifest.replace(URL, url)
            env["BLOOD_PKG_ALLOW_LOCAL"] = "1"

        demo = folder / "demo"
        demo.mkdir()
        package = demo / "package.blood"
        package.write_text(manifest, encoding="utf-8")
        (demo / "main.blood").write_text(block(readme, "Example"), encoding="utf-8")
        print(f"README consumer: {url} @ {pin}; project: {demo}; fresh package cache", flush=True)

        def blood(*argv, capture=False):
            cmd = ["blood", *argv]
            print("+", " ".join(cmd), flush=True)
            result = subprocess.run(cmd, cwd=demo, env=env, stdin=subprocess.DEVNULL, text=True,
                                    stdout=subprocess.PIPE if capture else None,
                                    stderr=subprocess.STDOUT if capture else None)
            if capture:
                print(result.stdout, end="", flush=True)
            print(f"exit={result.returncode}", flush=True)
            if not capture:
                result.check_returncode()
            return result

        blood("pkg", "lock")
        lock = demo / "package.lock"
        locked = lock.read_text(encoding="utf-8")
        validate_lock(locked, url, pin)
        print(locked, end="", flush=True)

        if args.local:
            # The local fixture must not be able to resolve a source-free unknown package.
            package.write_text(manifest.replace("deps: [", 'deps: [Dep { name: "proctail_readme_missing_dependency" }, ', 1), encoding="utf-8")
            result = blood("pkg", "lock", capture=True)
            if result.returncode == 0 or "proctail_readme_missing_dependency" not in result.stdout:
                raise SystemExit("Expected the source-free unknown dependency to fail resolution")
            package.write_text(manifest, encoding="utf-8")
            blood("pkg", "lock")
            if lock.read_text(encoding="utf-8") != locked:
                raise SystemExit("Consumer lock changed after removing the negative control")

        blood("check")
        blood("run", "--release", "--frozen")


if __name__ == "__main__":
    main()
