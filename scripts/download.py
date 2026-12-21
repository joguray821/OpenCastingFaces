"""Select OpenCastingFaces assets from a local or remote JSONL manifest."""
import argparse
import hashlib
import json
import re
import tempfile
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

DEFAULT_REPO = "joguray821/OpenCastingFaces"
DEFAULT_HF_REPO = "VibeGenLab/OpenCastingFaces"
TAG = "v3.0.0"
PART_SIZE = 500
LOCK_TAG = "v2.0.0"
ARCHIVES = {
    "portraits": (TAG, f"OpenCastingFaces-{TAG}-portraits-part{{part}}-{PART_SIZE}.zip"),
    "lock-cards-raw": (LOCK_TAG, f"OpenCastingFaces-{LOCK_TAG}-lock-cards-raw-480.zip"),
    "lock-cards-labeled": (LOCK_TAG, f"OpenCastingFaces-{LOCK_TAG}-lock-cards-labeled-480.zip"),
    "overviews": (LOCK_TAG, f"OpenCastingFaces-{LOCK_TAG}-overviews-160.zip"),
}
MAX_FILE_SIZE = 32 * 1024**2
PNG = b"\x89PNG\r\n\x1a\n"
JPEG = b"\xff\xd8\xff"
NAME = r"[A-Za-z0-9_-][A-Za-z0-9_.-]*"
PNG_PATH = re.compile(rf"(?:{NAME}/)*{NAME}\.png")
JPEG_PATH = re.compile(rf"(?:{NAME}/)*{NAME}\.jpg")


def matches(row, heritage=None, era=None, hair=None, lock_cards_only=False):
    """Match exact heritage and era tags, and part of a hair color or style."""
    return ((not lock_cards_only or row.get("lockCards") is not None)
            and (not heritage or heritage.casefold() == (row.get("heritageGroup") or "").casefold())
            and (not era or era.casefold() == (row.get("eraAesthetic") or "").casefold())
            and (not hair or any(hair.casefold() in (row.get(key) or "").casefold()
                                 for key in ("hairColor", "hairStyle"))))


def asset_files(row, pack):
    """Expose a single path/digest pair per file for both download sources."""
    if pack == "portraits":
        yield row
        return
    lock = row["lockCards"]
    if lock is None:
        return
    if lock["standard"] != "texture-v3":
        raise ValueError("Invalid lock card standard")
    if pack == "overviews":
        yield lock["overview"]
        return
    prefix = {"lock-cards-raw": "raw", "lock-cards-labeled": "card"}[pack]
    for key in ("face01", "body01", "hair01"):
        sheet = lock["sheets"][key]
        if sheet["status"] != "PASS":
            raise ValueError(f"Unapproved sheet: {key}")
        yield {"hfFilePath": sheet[prefix + "Path"], "sha256": sheet[prefix + "Sha256"]}


def select_indexed(lines, *, heritage=None, era=None, hair=None, limit=None,
                   lock_cards_only=False, packs=("portraits",)):
    """Keep each nonblank record's original position through filtering and limiting."""
    if limit is not None and limit < 0:
        raise ValueError("Limit must be nonnegative")
    selected, seen = [], set()
    position = 0
    for number, line in enumerate(lines, 1):
        if len(selected) == limit:
            break
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            index = position
            position += 1
            if not matches(row, heritage, era, hair, lock_cards_only):
                continue
            # Validate the entire selected record before any archive is requested.
            local = set()
            for pack in ARCHIVES:
                pattern = JPEG_PATH if pack == "overviews" else PNG_PATH
                for asset in asset_files(row, pack):
                    path = asset["hfFilePath"]
                    if not pattern.fullmatch(path):
                        raise ValueError(f"Invalid path for {pack}")
                    if not re.fullmatch(r"[0-9a-fA-F]{64}", asset["sha256"]):
                        raise ValueError("Invalid SHA-256 digest")
                    if path.casefold() in local or (pack in packs and path.casefold() in seen):
                        raise ValueError(f"Duplicate path: {path}")
                    local.add(path.casefold())
                    if pack in packs:
                        seen.add(path.casefold())
            selected.append((index, row))
        except (KeyError, AttributeError, TypeError, ValueError) as exc:
            raise ValueError(f"Metadata line {number}: {exc}") from exc
    return selected


def select_rows(lines, **filters):
    return [row for _, row in select_indexed(lines, **filters)]


@contextmanager
def open_source(source):
    if urlsplit(source).scheme in ("http", "https"):
        with urlopen(source, timeout=60) as response:
            yield response
    else:
        with Path(source).open("rb") as stream:
            yield stream


def verified_copy(stream, destination, expected):
    """Check the original bytes before publishing a file, including on retries."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    magic = JPEG if destination.suffix == ".jpg" else PNG
    header = stream.read(len(magic))
    if header != magic:
        raise ValueError(f"Invalid image signature for {destination.name}")
    digest = hashlib.sha256(header)
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        pending = Path(folder) / "pending"
        with pending.open("wb") as temp:
            temp.write(header)
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                if temp.tell() + len(block) > MAX_FILE_SIZE:
                    raise ValueError(f"Oversized file: {destination.name}")
                digest.update(block)
                temp.write(block)
        if digest.hexdigest() != expected.lower():
            raise ValueError(f"SHA-256 mismatch for {destination.name}")
        pending.replace(destination)


def destination(row, root):
    path = row["hfFilePath"]
    if not (PNG_PATH.fullmatch(path) or JPEG_PATH.fullmatch(path)):
        raise ValueError("Invalid image path")
    target = root / path
    # replace() writes to the parent directory, even if the final name is a link.
    if target.is_symlink() or not target.parent.resolve().is_relative_to(root.resolve()):
        raise ValueError("Unsafe destination in the output directory")
    return target


def download(row, repo, root, use_hub=False):
    target = destination(row, root)
    path = row["hfFilePath"]
    if use_hub:
        from huggingface_hub import hf_hub_download

        source = hf_hub_download(repo_id=repo, filename=path, repo_type="dataset")
    else:
        source = f"https://huggingface.co/datasets/{repo}/resolve/main/{path}"
    with open_source(source) as stream:
        verified_copy(stream, target, row["sha256"])


def release_url(release, pack="portraits", part=1):
    if re.fullmatch(rf"{NAME}/{NAME}", release):
        tag, filename = ARCHIVES[pack]
        if pack == "portraits" and part not in (1, 2):
            raise ValueError("Portrait index exceeds the two release parts")
        filename = filename.format(part=part)
        return f"https://github.com/{release}/releases/download/{tag}/{filename}"
    url = urlsplit(release)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or not url.path.lower().endswith(".zip") or url.fragment):
        raise ValueError("--github-release must be owner/name or an HTTPS ZIP URL")
    return release


def download_release(rows, url, root):
    """Use only manifest paths and digests, never extraction paths supplied by the ZIP."""
    if not rows:
        return
    targets = [(row, destination(row, root)) for row in rows]
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "release.zip"
        with open_source(url) as source, path.open("wb") as output:
            for block in iter(lambda: source.read(1024 * 1024), b""):
                if output.tell() + len(block) >= 2**31:
                    raise ValueError("Archive must be smaller than 2 GiB")
                output.write(block)
        with ZipFile(path) as archive:
            counts = Counter(archive.namelist())
            for row, _ in targets:
                name = row["hfFilePath"]
                if counts[name] != 1 or archive.getinfo(name).orig_filename != name:
                    raise ValueError(f"Expected exactly one archive entry for {name}")
                if archive.getinfo(name).file_size > MAX_FILE_SIZE:
                    raise ValueError(f"Oversized file: {name}")
            for row, target in targets:
                with archive.open(row["hfFilePath"]) as stream:
                    verified_copy(stream, target, row["sha256"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", default="metadata.jsonl", help="Local path or HTTP(S) URL")
    parser.add_argument("--assets", choices=(*ARCHIVES, "all"), default="portraits")
    parser.add_argument("--source", choices=("github", "hf"),
                        help="Download source: github or hf (default: github).")
    parser.add_argument("--github-release", help="GitHub release as owner/name or a full ZIP URL.")
    parser.add_argument("--hf-repo", help="Hugging Face repository ID.")
    parser.add_argument("--output", type=Path, default=Path("downloads"))
    parser.add_argument("--heritage", help="Exact heritageGroup")
    parser.add_argument("--era", help="Exact eraAesthetic")
    parser.add_argument("--hair", help="Substring of hairColor or hairStyle")
    parser.add_argument("--lock-cards-only", action="store_true")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--use-hub", action="store_true", help="Download using the Hugging Face Hub client.")
    parser.add_argument("--dry-run", action="store_true", help="Read metadata only and print the selection")
    args = parser.parse_args(argv)
    hf_options = args.use_hub or args.hf_repo is not None
    source = args.source or ("hf" if hf_options else "github")
    if (source == "github" and hf_options) or (source == "hf" and args.github_release is not None):
        parser.error("Conflicting GitHub and Hugging Face options")
    if args.hf_repo is not None and not re.fullmatch(rf"{NAME}/{NAME}", args.hf_repo):
        parser.error("--hf-repo must be owner/name")
    try:
        packs = tuple(ARCHIVES) if args.assets == "all" else (args.assets,)
        repo = args.hf_repo or DEFAULT_HF_REPO
        if source == "github":
            repo = DEFAULT_REPO if args.github_release is None else args.github_release
            release_url(repo)  # Validate overrides even for an empty selection.
        with open_source(args.metadata) as lines:
            rows = select_indexed(lines, heritage=args.heritage, era=args.era, hair=args.hair,
                                  limit=args.limit, lock_cards_only=args.lock_cards_only, packs=packs)
        files, archives = [], {}
        for pack in packs:
            for index, row in rows:
                for asset in asset_files(row, pack):
                    files.append(asset["hfFilePath"])
                    if source == "github":
                        # An explicit ZIP maps all requested files to a single URL.
                        url = release_url(repo, pack, index // PART_SIZE + 1)
                        archives.setdefault(url, []).append(asset)
                    elif not args.dry_run:
                        download(asset, repo, args.output, args.use_hub)
        if not args.dry_run:
            for url, assets in archives.items():
                download_release(assets, url, args.output)
        print(json.dumps({"assets": args.assets, "source": source, "repo": repo.split("?")[0],
                          "dryRun": args.dry_run, "count": len(rows),
                          "fileCount": len(files), "files": files}, indent=2))
    except (OSError, ValueError, ImportError, BadZipFile, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
