#!/usr/bin/env python3
"""Create the field-encryption data key with AWS KMS (envelope encryption).

    AWS_PROFILE=kundali uv run python scripts/kms_data_key.py alias/kundali-field-encryption

Prints the base64 CiphertextBlob to store in Secrets Manager as
``KUNDALI_KMS_DATA_KEY`` (with ``KUNDALI_KMS_KEY_ID`` set to the same key).
The plaintext key is never printed or written anywhere: the API asks KMS to
decrypt the blob at start-up and keeps the key in memory only.

Rotation: run again, set the new blob as KUNDALI_KMS_DATA_KEY with a new
KUNDALI_FIELD_ENCRYPTION_KEY_ID, and move the old one to
KUNDALI_KMS_PREVIOUS_DATA_KEYS as "<old id>:<old blob>" so existing rows
stay readable (re-encrypt them, then drop it).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("key_id", help="KMS key id, ARN or alias (e.g. alias/kundali-field-encryption)")
    args = ap.parse_args(argv)

    from db.crypto import kms_client, new_data_key, unwrap_data_key

    client = kms_client()
    plaintext, blob = new_data_key(client, args.key_id)
    if unwrap_data_key(client, args.key_id, blob) != plaintext:  # round-trip check
        print("KMS round trip failed", file=sys.stderr)
        return 1
    print(blob)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
