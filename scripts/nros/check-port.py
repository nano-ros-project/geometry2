#!/usr/bin/env python3
"""A port's manifest, its headers and its install list agree.

Every package this repository ports has an `UPSTREAM.toml` beside its
`package.xml` (nano-ros RFC-0156 D2). It names the upstream release the port
starts from, and each ported header under the package's `include/`, as either:

- CARRIED: upstream's file, byte for byte, with its SHA-256; or
- AUTHORED: nano-ros's file at upstream's path, with a note saying what it
  keeps and what it leaves out.

This branch is upstream's tree at that release plus nano-ros's commits, so a
carried file must also be identical to the release tag's copy.

Refuses:
  1. a manifest missing `package`, `version`, `distro`, `source` or `license`;
  2. a path listed both carried and authored, or a listed file that does not
     exist;
  3. a carried file whose SHA-256 is not the recorded one;
  4. a carried file that differs from the upstream release tag (`upstream_tag`
     in the manifest), when that tag is fetched;
  5. a package whose CMakeLists.txt install list (between the
     `nros:headers-begin` and `nros:headers-end` markers) is not exactly the
     carried and authored headers;
  6. a file under a ported package's `include/` that the manifest does not
     list. That directory is what a consumer puts on its include path, so an
     unported upstream header left there is reachable, and an include of it
     fails later on a target instead of failing to resolve. Upstream's full
     tree stays on the upstream tags for diffing; this branch keeps only the
     ported subset.

A negative control runs first, on the normal path: an in-memory manifest with
a wrong hash, an unlisted install entry and an unlisted header must produce
all three refusals, so a
checker that stopped checking fails here instead of passing every tree.

Run: python3 scripts/nros/check-port.py
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = ("package", "version", "distro", "source", "license", "upstream_tag")
BEGIN = "# nros:headers-begin"
END = "# nros:headers-end"


def install_list(cmake_text: str) -> list[str] | None:
    lines = cmake_text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == BEGIN)
        stop = next(i for i, line in enumerate(lines) if line.strip() == END)
    except StopIteration:
        return None
    return [line.strip() for line in lines[start + 1 : stop] if line.strip() and not line.strip().startswith("#")]


def check(name: str, manifest: dict, files: dict[str, bytes], installed: list[str] | None,
          at_tag: dict[str, bytes | None] | None, present: list[str]) -> list[str]:
    errs: list[str] = []
    for key in REQUIRED:
        if not manifest.get(key):
            errs.append(f"{name}: UPSTREAM.toml has no `{key}`")
    carried = manifest.get("carried", {})
    authored = manifest.get("authored", {})
    for path in sorted(set(carried) & set(authored)):
        errs.append(f"{name}: `{path}` is listed both carried and authored")
    for path in sorted(set(carried) | set(authored)):
        if path not in files:
            errs.append(f"{name}: listed `{path}` does not exist")
    for path, want in sorted(carried.items()):
        data = files.get(path)
        if data is None:
            continue
        got = hashlib.sha256(data).hexdigest()
        if got != want:
            errs.append(f"{name}: carried `{path}` is not upstream's (sha256 {got}, recorded {want}); "
                        "a carried file is never edited")
        if at_tag is not None and at_tag.get(path) != data:
            errs.append(f"{name}: carried `{path}` differs from upstream tag {manifest.get('upstream_tag')}")
    if installed is None:
        errs.append(f"{name}: CMakeLists.txt has no `{BEGIN}` ... `{END}` install list")
    else:
        want = sorted(set(carried) | set(authored))
        if sorted(installed) != want:
            extra = sorted(set(installed) - set(want))
            missing = sorted(set(want) - set(installed))
            errs.append(f"{name}: the CMake install list is not the ported headers "
                        f"(not in the manifest: {extra}; not installed: {missing})")
    for path in sorted(set(present) - set(carried) - set(authored)):
        errs.append(f"{name}: `{path}` is under include/ but not in UPSTREAM.toml; "
                    "list it (carried or authored) or remove it from this branch")
    return errs


def negative_control() -> None:
    manifest = {k: "x" for k in REQUIRED}
    manifest["carried"] = {"include/a.h": "0" * 64}
    errs = check("control", manifest, {"include/a.h": b"a"}, ["include/a.h", "include/b.h"], None,
                 ["include/a.h", "include/c.h"])
    if (not any("is not upstream's" in e for e in errs) or not any("install list" in e for e in errs)
            or not any("`include/c.h` is under include/" in e for e in errs)):
        sys.exit(f"check-port: the negative control was not refused: {errs}")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


def main() -> int:
    negative_control()
    manifests = sorted(ROOT.glob("*/UPSTREAM.toml"))
    if not manifests:
        print("check-port: no */UPSTREAM.toml found -- nothing would be checked", file=sys.stderr)
        return 1
    errs: list[str] = []
    for mpath in manifests:
        pkg = mpath.parent
        name = pkg.name
        manifest = tomllib.loads(mpath.read_text())
        listed = set(manifest.get("carried", {})) | set(manifest.get("authored", {}))
        files = {p: (pkg / p).read_bytes() for p in listed if (pkg / p).is_file()}
        cmake = pkg / "CMakeLists.txt"
        installed = install_list(cmake.read_text()) if cmake.is_file() else None
        tag = manifest.get("upstream_tag", "")
        at_tag = None
        if tag and git("rev-parse", "--verify", "--quiet", f"refs/tags/{tag}").returncode == 0:
            at_tag = {}
            for p in manifest.get("carried", {}):
                r = git("show", f"{tag}:{name}/{p}")
                at_tag[p] = r.stdout if r.returncode == 0 else None
        else:
            print(f"check-port: {name}: tag {tag!r} is not fetched; skipping the tag comparison "
                  "(the hashes are still checked)", file=sys.stderr)
        tracked = git("ls-files", "-z", "--", f"{name}/include").stdout.decode().split("\0")
        present = [t[len(name) + 1 :] for t in tracked if t]
        errs += check(name, manifest, files, installed, at_tag, present)
    for e in errs:
        print(f"ERROR: {e}", file=sys.stderr)
    if errs:
        return 1
    print(f"OK: {len(manifests)} port manifest(s) agree with their headers, include trees "
          "and install lists")
    return 0


if __name__ == "__main__":
    sys.exit(main())
