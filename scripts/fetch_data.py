#!/usr/bin/env python3
"""Download reference data into ``data/`` (git-ignored).

* Swiss Ephemeris files covering 1800-2399 CE (planets, Moon, main asteroids)
  plus the fixed-star catalogue (needed for star-based ayanamsas such as
  True Chitra / Spica).
* GeoNames: ``cities500`` (all places with population >= 500),
  ``alternateNamesV2`` (alternate names in every language, used for Hindi place
  search), admin1/admin2 codes (state and district names) and country info.

Standard library only, so it runs before any project dependencies are
installed::

    python scripts/fetch_data.py                 # everything
    python scripts/fetch_data.py --only ephe     # just the ephemeris
    python scripts/fetch_data.py --force         # re-download even if present
    python scripts/fetch_data.py --verify        # check files against MANIFEST.json

Downloads are idempotent: a file already recorded in ``data/MANIFEST.json``
with a matching SHA-256 is skipped.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

USER_AGENT = "kundali-engine-fetch-data/1.0"
CHUNK = 1 << 20  # 1 MiB
RETRIES = 3

SWISSEPH_MIRRORS = (
    "https://raw.githubusercontent.com/aloistr/swisseph/master/ephe/",
    "https://www.astro.com/ftp/swisseph/ephe/",
)
GEONAMES_BASE = "https://download.geonames.org/export/dump/"


@dataclass(frozen=True)
class Source:
    """One downloadable file.

    ``extract`` lists the zip members to keep (anything else in the archive is
    ignored, which also blocks path-traversal entries). ``min_bytes`` is a
    sanity floor for each resulting file.
    """

    group: str
    name: str
    urls: tuple[str, ...]
    subdir: str
    min_bytes: int
    extract: tuple[str, ...] = field(default_factory=tuple)


def _swisseph(name: str, min_bytes: int) -> Source:
    return Source("ephe", name, tuple(m + name for m in SWISSEPH_MIRRORS), "ephe", min_bytes)


def _geonames(name: str, min_bytes: int, extract: tuple[str, ...] = ()) -> Source:
    return Source("geonames", name, (GEONAMES_BASE + name,), "geonames", min_bytes, extract)


SOURCES: tuple[Source, ...] = (
    # 600-year blocks starting 1800: sepl_18 = planets, semo_18 = Moon,
    # seas_18 = main asteroids (Chiron etc., required by some swe calls).
    _swisseph("sepl_18.se1", 400_000),
    _swisseph("semo_18.se1", 1_000_000),
    _swisseph("seas_18.se1", 200_000),
    _swisseph("sefstars.txt", 50_000),
    _geonames("cities500.zip", 5_000_000, ("cities500.txt",)),
    _geonames(
        "alternateNamesV2.zip", 100_000_000, ("alternateNamesV2.txt", "iso-languagecodes.txt")
    ),
    _geonames("admin1CodesASCII.txt", 50_000),
    _geonames("admin2Codes.txt", 1_000_000),
    _geonames("countryInfo.txt", 20_000),
)


# ---------------------------------------------------------------- helpers


def sha256_of(path: Path) -> str:
    """SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(CHUNK), b""):
            h.update(chunk)
    return h.hexdigest()


def human(n: float) -> str:
    """Format a byte count."""
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def load_manifest(path: Path) -> dict[str, dict[str, object]]:
    """Read ``MANIFEST.json`` (empty if missing or corrupt)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def save_manifest(path: Path, manifest: dict[str, dict[str, object]]) -> None:
    """Write ``MANIFEST.json`` atomically."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def outputs_of(src: Source) -> tuple[str, ...]:
    """Final file names a source produces (extracted members or the file itself)."""
    return src.extract or (src.name,)


def download(url: str, dest: Path) -> None:
    """Stream ``url`` to ``dest`` via a temp file, with simple progress output."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    tmp = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(req, timeout=60) as resp, tmp.open("wb") as out:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        last = 0.0
        while chunk := resp.read(CHUNK):
            out.write(chunk)
            done += len(chunk)
            now = time.monotonic()
            if sys.stderr.isatty() and now - last > 0.5:
                pct = f" {100 * done / total:5.1f}%" if total else ""
                print(f"\r    {human(done)}{pct}", end="", file=sys.stderr)
                last = now
        if sys.stderr.isatty():
            print("\r" + " " * 30 + "\r", end="", file=sys.stderr)
    if total and done != total:
        tmp.unlink(missing_ok=True)
        raise OSError(f"incomplete download: got {done} of {total} bytes")
    tmp.replace(dest)


def download_with_fallback(src: Source, dest: Path) -> str:
    """Try each mirror with retries; return the URL that worked."""
    errors: list[str] = []
    for url in src.urls:
        for attempt in range(1, RETRIES + 1):
            try:
                print(f"  GET {url}")
                download(url, dest)
                return url
            except (urllib.error.URLError, OSError, TimeoutError) as exc:
                errors.append(f"{url} (attempt {attempt}): {exc}")
                time.sleep(2 * attempt)
    raise RuntimeError(f"all downloads failed for {src.name}:\n  " + "\n  ".join(errors))


def extract_members(archive: Path, members: tuple[str, ...], out_dir: Path) -> None:
    """Extract only the named members of a zip (safe against path traversal)."""
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"{archive.name}: corrupt member {bad}")
        names = set(zf.namelist())
        for member in members:
            if member not in names:
                raise RuntimeError(f"{archive.name}: expected member {member} not found")
            target = out_dir / Path(member).name
            tmp = target.with_name(target.name + ".part")
            with zf.open(member) as src_f, tmp.open("wb") as dst_f:
                shutil.copyfileobj(src_f, dst_f, CHUNK)
            tmp.replace(target)


# ---------------------------------------------------------------- main steps


def is_current(src: Source, data_dir: Path, manifest: dict[str, dict[str, object]]) -> bool:
    """True when every output exists and matches the manifest checksum."""
    for out in outputs_of(src):
        key = f"{src.subdir}/{out}"
        path = data_dir / key
        entry = manifest.get(key)
        if not path.exists() or not entry or entry.get("sha256") != sha256_of(path):
            return False
    return True


def fetch(
    src: Source,
    data_dir: Path,
    manifest: dict[str, dict[str, object]],
    *,
    force: bool,
    keep_archives: bool,
) -> None:
    """Download (and extract) one source, then record it in the manifest."""
    out_dir = data_dir / src.subdir
    out_dir.mkdir(parents=True, exist_ok=True)
    if not force and is_current(src, data_dir, manifest):
        print(f"  ok  {src.subdir}/{src.name} (already present)")
        return

    dest = out_dir / src.name
    url = download_with_fallback(src, dest)
    if src.extract:
        print(f"  unzip {src.name} -> {', '.join(src.extract)}")
        extract_members(dest, src.extract, out_dir)
        if not keep_archives:
            dest.unlink()

    fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
    for out in outputs_of(src):
        path = out_dir / out
        size = path.stat().st_size
        # iso-languagecodes.txt is a tiny side file inside the alternate-names zip.
        floor = 1_000 if out == "iso-languagecodes.txt" else src.min_bytes
        if size < floor:
            raise RuntimeError(f"{path} is only {human(size)}; expected >= {human(floor)}")
        manifest[f"{src.subdir}/{out}"] = {
            "source": url,
            "bytes": size,
            "sha256": sha256_of(path),
            "fetched_at": fetched_at,
        }
        print(f"  ok  {src.subdir}/{out} ({human(size)})")


def verify(data_dir: Path, manifest: dict[str, dict[str, object]], groups: set[str]) -> int:
    """Check every expected file against the manifest. Returns a process exit code."""
    failures = 0
    for src in SOURCES:
        if src.group not in groups:
            continue
        for out in outputs_of(src):
            key = f"{src.subdir}/{out}"
            path = data_dir / key
            entry = manifest.get(key)
            if not path.exists():
                print(f"  MISSING  {key}")
                failures += 1
            elif not entry or entry.get("sha256") != sha256_of(path):
                print(f"  CHANGED  {key} (checksum differs from MANIFEST.json)")
                failures += 1
            else:
                print(f"  ok       {key}")
    return 1 if failures else 0


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse command-line arguments."""
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--data-dir", type=Path, default=Path(__file__).resolve().parent.parent / "data")
    p.add_argument("--only", choices=["ephe", "geonames"], help="fetch only one group")
    p.add_argument("--force", action="store_true", help="re-download even if present")
    p.add_argument("--keep-archives", action="store_true", help="keep .zip files after extracting")
    p.add_argument("--verify", action="store_true", help="only verify files against MANIFEST.json")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    args = parse_args(argv)
    data_dir: Path = args.data_dir
    data_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = data_dir / "MANIFEST.json"
    manifest = load_manifest(manifest_path)
    groups = {args.only} if args.only else {"ephe", "geonames"}

    if args.verify:
        return verify(data_dir, manifest, groups)

    for src in SOURCES:
        if src.group not in groups:
            continue
        print(f"[{src.group}] {src.name}")
        try:
            fetch(src, data_dir, manifest, force=args.force, keep_archives=args.keep_archives)
        except (RuntimeError, OSError, zipfile.BadZipFile) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        finally:
            save_manifest(manifest_path, manifest)
    print(f"Done. Manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
