#!/usr/bin/env python3
"""
Arno (com.Z4ki.Arno) challenge solver.

The Unity IL2CPP build stores the AES key, IV and encrypted flag as compiler
generated static-array blobs in global-metadata.dat.  FlagControl.GetKey(),
GetIV() and GetFlag() copy those exact blobs at runtime and DecryptFlag()
decrypts them with System.Security.Cryptography.Aes (AES-256-CBC, PKCS#7).

By default the script reads the decoded metadata if it exists, otherwise it
reads global-metadata.dat directly from Arno.apk.

The decrypted flag is redacted by default.  Pass --reveal to print the real
value locally.

Usage:
    python3 solve.py                    # redacted output
    python3 solve.py --reveal           # local-only: show real flag
    python3 solve.py /path/to/global-metadata.dat
"""

import argparse
import zipfile
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

DEFAULT_METADATA = Path(
    "Arno/assets/bin/Data/Managed/Metadata/global-metadata.dat"
)
DEFAULT_APK = Path("Arno.apk")
METADATA_IN_APK = "assets/bin/Data/Managed/Metadata/global-metadata.dat"

# Offsets/sizes inside global-metadata.dat, taken from the
# <PrivateImplementationDetails> field-default table in the Il2CppDumper output.
KEY_OFFSET, KEY_SIZE = 0x3EBAB0, 32
IV_OFFSET, IV_SIZE = 0x3EBA48, 16
CT_OFFSET, CT_SIZE = 0x3EBA78, 48


def load_metadata(metadata_path: str | None, apk_path: str) -> tuple[bytes, str]:
    if metadata_path:
        path = Path(metadata_path)
        return path.read_bytes(), str(path)

    if DEFAULT_METADATA.exists():
        return DEFAULT_METADATA.read_bytes(), str(DEFAULT_METADATA)

    apk = Path(apk_path)
    with zipfile.ZipFile(apk) as archive:
        return archive.read(METADATA_IN_APK), f"{apk}!{METADATA_IN_APK}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "metadata",
        nargs="?",
        help="optional path to global-metadata.dat",
    )
    parser.add_argument(
        "--apk",
        default=str(DEFAULT_APK),
        help="APK to read metadata from when the decoded tree is absent",
    )
    parser.add_argument(
        "--reveal",
        action="store_true",
        help="print the real decrypted flag instead of HTB{REDACTED}",
    )
    args = parser.parse_args()

    data, source = load_metadata(args.metadata, args.apk)

    key = data[KEY_OFFSET : KEY_OFFSET + KEY_SIZE]
    iv = data[IV_OFFSET : IV_OFFSET + IV_SIZE]
    ciphertext = data[CT_OFFSET : CT_OFFSET + CT_SIZE]

    print(f"[*] metadata : {source}")
    print(f"[*] key       : {key.hex()}")
    print(f"[*] iv        : {iv.hex()}")
    print(f"[*] ciphertext: {ciphertext.hex()}")

    decryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()

    # Validate and strip PKCS#7 padding.
    pad = padded[-1]
    if pad < 1 or pad > 16 or padded[-pad:] != bytes([pad]) * pad:
        raise SystemExit("[-] Unexpected PKCS#7 padding; key/IV mapping is wrong")
    flag = padded[:-pad].decode("utf-8")

    print(f"[*] padding   : {pad} x 0x{pad:02x}")
    print(f"[*] flag len  : {len(flag)}")
    print(f"[+] flag      : {flag if args.reveal else 'HTB{REDACTED}'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
