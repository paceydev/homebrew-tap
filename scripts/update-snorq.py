#!/usr/bin/env python3
"""Update the Snorq cask from Snorq's signed update feed.

The feed's signature is checked with the public key Snorq itself trusts, and the
disk image against the checksum the feed gives, before the cask changes."""
import argparse
import base64
import datetime
import hashlib
import json
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

BASE = "https://downloads.snorq.app/snorq/macos-arm64/"
# Minisign public keys, as in Snorq's own list. To replace one, list both until
# every feed is signed with the new one.
KEYS = ["RWTxlDEckBe/ZVupzDJas1+rWqGei0WuQ+4U6w8km1xbE98iFgxSx7Ii"]
CASK = Path(__file__).resolve().parent.parent / "Casks/snorq.rb"
SPKI = bytes.fromhex("302a300506032b6570032100")  # an Ed25519 public key in DER


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def keys():
    found = {}
    for line in KEYS:
        raw = base64.b64decode(line, validate=True)
        require(len(raw) == 42 and raw[:2] == b"Ed", "Invalid public key")
        found[raw[2:10][::-1].hex().upper()] = raw[10:]
    return found


def signed_by(public, message, signature, openssl="openssl"):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "key").write_bytes(SPKI + public)
        (tmp / "message").write_bytes(message)
        (tmp / "signature").write_bytes(signature)
        return subprocess.run(
            [openssl, "pkeyutl", "-verify", "-pubin", "-keyform", "DER", "-inkey", tmp / "key",
             "-rawin", "-in", tmp / "message", "-sigfile", tmp / "signature"],
            capture_output=True).returncode == 0


def read_feed(data, trusted, now, openssl="openssl"):
    """The version and disk image in a feed, if it is genuine and current."""
    envelope = json.loads(data)
    public = trusted.get(envelope["signature"]["keyId"])
    require(public, "The feed is signed with an unknown key")
    signature = base64.b64decode(envelope["signature"]["ed25519"], validate=True)
    require(signed_by(public, envelope["signed"].encode(), signature, openssl),
            "The feed's signature is wrong")
    feed = json.loads(envelope["signed"])
    require(feed["schema"] == 1 and feed["platform"] == "macos-arm64", "Not the macOS feed")
    expires = datetime.datetime.fromisoformat(feed["expires"].replace("Z", "+00:00"))
    require(now < expires, "The feed has expired")
    version, dmg = feed["version"], feed["downloads"]["dmg"]
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version), "Not a stable version")
    require(dmg["path"] == f"{version}/snorq-{version}-arm64.dmg", "Unexpected disk image")
    require(re.fullmatch(r"[a-f0-9]{64}", dmg["sha256"]), "Invalid checksum")
    return version, dmg


def render(cask, version, sha256):
    """The cask with a newer version, or None if it has this one already."""
    current = re.search(r'^  version "([^"]+)"$', cask, re.M)[1]
    if current == version:
        return None
    number = lambda v: tuple(map(int, v.split(".")))
    require(number(version) > number(current), "Refusing to downgrade")
    cask, a = re.subn(r'^  version "[^"]+"$', f'  version "{version}"', cask, flags=re.M)
    cask, b = re.subn(r'^  sha256 "[^"]+"$', f'  sha256 "{sha256}"', cask, flags=re.M)
    require(a == b == 1, "Unexpected cask")
    return cask


def fetch(path, limit):
    request = urllib.request.Request(BASE + path, headers={"User-Agent": "homebrew-tap"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(limit + 1)
    require(len(data) <= limit, f"{path} is too large")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openssl", default="openssl", help="OpenSSL 3 (not LibreSSL)")
    args = parser.parse_args()
    now = datetime.datetime.now(datetime.timezone.utc)
    version, dmg = read_feed(fetch("latest.json", 1 << 20), keys(), now, args.openssl)
    cask = render(CASK.read_text(), version, dmg["sha256"])
    if cask is None:
        return
    image = fetch(dmg["path"], 200 << 20)
    require(len(image) == dmg["size"] and hashlib.sha256(image).hexdigest() == dmg["sha256"],
            "The disk image doesn't match the feed")
    CASK.write_text(cask)
    print(version)


if __name__ == "__main__":
    main()
