"""Resolve and install releases from xbox/cli on GitHub-hosted runners."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZipFile


PLATFORMS = {
    ("Linux", "X64"): "linux-x64",
    ("macOS", "ARM64"): "osx-arm64",
    ("macOS", "X64"): "osx-x64",
    ("Windows", "X64"): "win-x64",
}
TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.-]+)*")


def append_line(file, line):
    with Path(os.environ[file]).open("a", encoding="utf-8") as stream:
        print(line, file=stream)


def resolve():
    platform = (os.environ["RUNNER_OS"], os.environ["RUNNER_ARCH"])
    if platform not in PLATFORMS:
        raise ValueError(f"No Xbox CLI binary for {' '.join(platform)}")
    version = os.environ["XBOX_VERSION"]
    endpoint = "latest"
    if version != "latest":
        version = version if version.startswith("v") else "v" + version
        if not TAG.fullmatch(version):
            raise ValueError("Expected latest or a release version such as v0.6.1")
        endpoint = "tags/" + version
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.environ.get("RELEASE_TOKEN"):
        headers["Authorization"] = "Bearer " + token
    request = Request("https://api.github.com/repos/xbox/cli/releases/" + endpoint, headers=headers)
    with urlopen(request, timeout=60) as response:
        release = json.load(response)
    tag = release["tag_name"]
    if not TAG.fullmatch(tag) or (version != "latest" and version != tag):
        raise ValueError(f"Unexpected upstream release tag {tag!r}")
    name = f"xbox-{PLATFORMS[platform]}.zip"
    asset = next((a for a in release["assets"] if a["name"] == name), None)
    if not asset:
        raise ValueError(f"{tag} has no {name} asset")
    digest = re.fullmatch(r"sha256:([a-f0-9]{64})", asset.get("digest") or "")
    if not digest:
        raise ValueError(f"No SHA-256 digest published for {name}")
    sha256 = digest[1]
    archive = Path(os.environ["RUNNER_TEMP"]) / "setup-xbox-cli" / sha256 / name
    for key, value in dict(version=tag, asset=name, archive=archive, sha256=sha256).items():
        append_line("GITHUB_OUTPUT", f"{key}={value}")


def install():
    archive = Path(os.environ["ARCHIVE"])
    if os.environ.get("CACHE_HIT") != "true":
        archive.parent.mkdir(parents=True, exist_ok=True)
        tag, asset = os.environ["RELEASE_TAG"], os.environ["RELEASE_ASSET"]
        url = f"https://github.com/xbox/cli/releases/download/{tag}/{asset}"
        with urlopen(url, timeout=120) as response, archive.open("wb") as target:
            shutil.copyfileobj(response, target)
    checksum = hashlib.sha256()
    with archive.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            checksum.update(chunk)
        if checksum.hexdigest() != os.environ["SHA256"]:
            raise ValueError(f"SHA-256 mismatch for {archive.name}")
        binary = "xbox.exe" if os.name == "nt" else "xbox"
        directory = Path(tempfile.mkdtemp(prefix="xbox-cli-", dir=os.environ["RUNNER_TEMP"]))
        executable = directory / binary
        with ZipFile(source) as bundle, bundle.open(binary) as src, executable.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    executable.chmod(0o755)
    append_line("GITHUB_PATH", str(directory))


if __name__ == "__main__":
    {"resolve": resolve, "install": install}[sys.argv[1]]()
