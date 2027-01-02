"""Exercise the Snorq updater with a throwaway key, without the network."""
import base64
import datetime
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "update_snorq", Path(__file__).with_name("update-snorq.py"))
snorq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snorq)
OPENSSL = os.environ.get("OPENSSL", "openssl")
NOW = datetime.datetime(2027, 1, 2, tzinfo=datetime.timezone.utc)


class UpdateSnorq(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.tmp = Path(tmp.name)
        cls.key = cls.tmp / "key.pem"
        subprocess.run([OPENSSL, "genpkey", "-algorithm", "ed25519", "-out", cls.key], check=True)
        der = subprocess.run([OPENSSL, "pkey", "-in", cls.key, "-pubout", "-outform", "DER"],
                             check=True, capture_output=True).stdout
        cls.trusted = {"TEST": der[-32:]}

    def feed(self, key_id="TEST", tamper=False, **changes):
        signed = {"schema": 1, "platform": "macos-arm64", "version": "1.2.3",
                  "expires": "2027-02-01T00:00:00Z",
                  "downloads": {"dmg": {"path": "1.2.3/snorq-1.2.3-arm64.dmg", "size": 1,
                                        "sha256": "a" * 64}}}
        signed.update(changes)
        text = json.dumps(signed)
        (self.tmp / "message").write_text(text)
        signature = subprocess.run(
            [OPENSSL, "pkeyutl", "-sign", "-inkey", self.key, "-rawin", "-in", self.tmp / "message"],
            check=True, capture_output=True).stdout
        if tamper:
            text = text.replace("1.2.3", "1.2.4")
        return json.dumps({"signed": text, "signature": {
            "keyId": key_id, "ed25519": base64.b64encode(signature).decode()}})

    def read(self, data):
        return snorq.read_feed(data, self.trusted, NOW, OPENSSL)

    def test_genuine(self):
        version, dmg = self.read(self.feed())
        self.assertEqual((version, dmg["sha256"]), ("1.2.3", "a" * 64))

    def test_refused(self):
        other = {"dmg": {"path": "1.2.3/other.dmg", "size": 1, "sha256": "a" * 64}}
        for data in [self.feed(tamper=True), self.feed(key_id="OTHER"),
                     self.feed(platform="windows-x64"), self.feed(expires="2027-01-01T00:00:00Z"),
                     self.feed(version="1.2.3-beta"), self.feed(downloads=other)]:
            with self.assertRaises(SystemExit):
                self.read(data)

    def test_pinned_key_is_snorqs(self):
        self.assertEqual(list(snorq.keys()), ["65BF17901C3194F1"])

    def test_cask(self):
        cask = snorq.CASK.read_text()
        new = snorq.render(cask, "99.0.0", "b" * 64)
        self.assertIn('  version "99.0.0"\n  sha256 "' + "b" * 64 + '"\n', new)
        self.assertEqual(len(new.splitlines()), len(cask.splitlines()))
        self.assertIsNone(snorq.render(new, "99.0.0", "b" * 64))
        with self.assertRaises(SystemExit):
            snorq.render(new, "98.9.9", "b" * 64)


if __name__ == "__main__":
    unittest.main()
