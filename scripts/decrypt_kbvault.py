#!/usr/bin/env python3
"""
Standalone offline decryptor for KeyBox `.kbvault` encrypted backups.

Format specification (compatible with KeyBox macOS & iOS v1 envelope):
- Outer JSON envelope:
    {
      "version": 1,
      "kdf": "PBKDF2-HMAC-SHA256",
      "iterations": 600000,
      "saltBase64": "<32-byte random salt>",
      "sealedBoxBase64": "<12-byte nonce || AES-256-GCM ciphertext || 16-byte tag>"
    }
- Key derivation: PBKDF2-HMAC-SHA256(passphrase_utf8, salt, iterations, dklen=32)
- Authenticated encryption: AES-256-GCM (Apple CryptoKit `AES.GCM.SealedBox.combined`)

Usage:
  pip install cryptography
  python3 scripts/decrypt_kbvault.py backup.kbvault --summary
  python3 scripts/decrypt_kbvault.py backup.kbvault --output decrypted.json
"""

from __future__ import annotations

import argparse
import base64
import getpass
import hashlib
import json
import os
import sys
from pathlib import Path

try:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError:
    sys.stderr.write(
        "Error: Missing 'cryptography' package. Install it with:\n"
        "  python3 -m pip install cryptography\n"
    )
    sys.exit(1)


def decrypt_kbvault(vault_path: Path, passphrase: str) -> dict:
    envelope = json.loads(vault_path.read_text(encoding="utf-8"))
    version = envelope.get("version")
    kdf = envelope.get("kdf")
    iterations = envelope.get("iterations")

    if version != 1 or kdf != "PBKDF2-HMAC-SHA256":
        raise ValueError(f"Unsupported .kbvault envelope: version={version}, kdf={kdf}")
    if not isinstance(iterations, int) or not (100_000 <= iterations <= 5_000_000):
        raise ValueError(f"Invalid PBKDF2 iteration count: {iterations}")

    salt = base64.b64decode(envelope["saltBase64"])
    combined = base64.b64decode(envelope["sealedBoxBase64"])
    if len(salt) < 16 or len(combined) < 12 + 16:
        raise ValueError("Corrupted salt or AES-GCM sealedBox payload")

    key = hashlib.pbkdf2_hmac(
        "sha256",
        passphrase.encode("utf-8"),
        salt,
        iterations,
        dklen=32,
    )
    nonce, ciphertext_and_tag = combined[:12], combined[12:]
    plaintext = AESGCM(key).decrypt(nonce, ciphertext_and_tag, None)
    return json.loads(plaintext.decode("utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Decrypt a KeyBox .kbvault backup offline without KeyBox installed."
    )
    parser.add_argument("vault", type=Path, help="Path to the .kbvault backup file")
    parser.add_argument(
        "--passphrase",
        help="Backup passphrase (omit to enter interactively via hidden prompt)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write decrypted JSON to file with 0600 permissions",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Verify passphrase and print entry slugs/counts without exposing raw secrets",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Print full decrypted JSON to stdout (use with caution)",
    )
    args = parser.parse_args()

    if not args.vault.is_file():
        sys.stderr.write(f"Error: File not found: {args.vault}\n")
        return 1

    if not (args.output or args.summary or args.stdout):
        args.summary = True

    passphrase = args.passphrase or getpass.getpass("Enter .kbvault passphrase: ")
    try:
        payload = decrypt_kbvault(args.vault, passphrase)
    except InvalidTag:
        sys.stderr.write("Error: Decryption failed (wrong passphrase or tampered file).\n")
        return 2
    except Exception as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1

    entries = payload.get("entries", [])
    if args.summary:
        print(f"Verified .kbvault backup (exportedAt={payload.get('exportedAt')}, entries={len(entries)}):")
        for item in entries:
            print(f"  - {item.get('slug')} [{item.get('kind')}] ({len(item.get('fields', []))} fields)")

    if args.output:
        formatted = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(formatted)
        os.chmod(args.output, 0o600)
        print(f"Wrote decrypted JSON (mode 0600) to {args.output}")

    if args.stdout:
        print(json.dumps(payload, indent=2, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
