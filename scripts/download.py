"""Select OpenCastingFaces portraits from a local or remote JSONL manifest."""
import argparse
import hashlib
import json
import re
import shutil
import tempfile
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

DEFAULT_REPO = "joguray821/OpenCastingFaces"
DEFAULT_HF_REPO = "VibeGenLab/OpenCastingFaces"
TAG = "v1.0.0"
ARCHIVE = f"OpenCastingFaces-{TAG}-pngs.zip"
PNG = b"\x89PNG\r\n\x1a\n"
NAME = r"[A-Za-z0-9_-][A-Za-z0-9_.-]*"
FILE = re.compile(rf"(?:{NAME}/)*{NAME}\.png")


def matches(row, heritage=None, era=None, hair=None):
    """Match exact heritage and era tags, and part of a hair color or style."""
    return ((not heritage or heritage.casefold() == row["heritageGroup"].casefold())
            and (not era or era.casefold() == row["eraAesthetic"].casefold())
            and (not hair or any(hair.casefold() in row[key].casefold()
                                 for key in ("hairColor", "hairStyle"))))


def select_rows(lines, *, heritage=None, era=None, hair=None, limit=None):
    if limit is not None and limit < 0:
        raise ValueError("Limit must be nonnegative")
    selected, seen = [], set()
    for number, line in enumerate(lines, 1):
        if len(selected) == limit:
            break
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not matches(row, heritage, era, hair):
                continue
            path = row["hfFilePath"]
            if not FILE.fullmatch(path):
                raise ValueError("Invalid PNG path")
            if not re.fullmatch(r"[0-9a-fA-F]{64}", row["sha256"]):
                raise ValueError("Invalid SHA-256 digest")
            if path.casefold() in seen:
                raise ValueError("Duplicate PNG path")
            seen.add(path.casefold())
            selected.append(row)
        except (KeyError, AttributeError, TypeError, ValueError) as exc:
            raise ValueError(f"Metadata line {number}: {exc}") from exc
    return selected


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
    header = stream.read(len(PNG))
    if header != PNG:
        raise ValueError(f"Missing PNG signature for {destination.name}")
    digest = hashlib.sha256(header)
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        pending = Path(folder) / "portrait.png"
        with pending.open("wb") as temp:
            temp.write(header)
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
                temp.write(block)
        if digest.hexdigest() != expected.lower():
            raise ValueError(f"SHA-256 mismatch for {destination.name}")
        pending.replace(destination)


def destination(row, root):
    path = row["hfFilePath"]
    if not FILE.fullmatch(path):
        raise ValueError("Invalid PNG path")
    target = root / path
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError("Destination escapes the output directory")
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


def release_url(release):
    if re.fullmatch(rf"{NAME}/{NAME}", release):
        return f"https://github.com/{release}/releases/download/{TAG}/{ARCHIVE}"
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
        path = Path(directory) / ARCHIVE
        with open_source(url) as source, path.open("wb") as output:
            shutil.copyfileobj(source, output, 1024 * 1024)
        with ZipFile(path) as archive:
            counts = Counter(archive.namelist())
            for row, _ in targets:
                name = row["hfFilePath"]
                if counts[name] != 1:
                    raise ValueError(f"Expected exactly one archive entry for {name}")
                if archive.getinfo(name).file_size > 32 * 1024 * 1024:
                    raise ValueError(f"Oversized portrait: {name}")
            for row, target in targets:
                with archive.open(row["hfFilePath"]) as stream:
                    verified_copy(stream, target, row["sha256"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", default="metadata.jsonl", help="Local path or HTTP(S) URL")
    parser.add_argument("--source", choices=("github", "hf"),
                        help="Download source: github or hf (default: github).")
    parser.add_argument("--github-release", help="GitHub release as owner/name or a full ZIP URL.")
    parser.add_argument("--hf-repo", help="Hugging Face repository ID.")
    parser.add_argument("--output", type=Path, default=Path("downloads"))
    parser.add_argument("--heritage", help="Exact heritageGroup")
    parser.add_argument("--era", help="Exact eraAesthetic")
    parser.add_argument("--hair", help="Substring of hairColor or hairStyle")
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
        repo = args.hf_repo or DEFAULT_HF_REPO
        if source == "github":
            repo = DEFAULT_REPO if args.github_release is None else args.github_release
            url = release_url(repo)
            repo = repo.split("?")[0]
        with open_source(args.metadata) as lines:
            rows = select_rows(lines, heritage=args.heritage, era=args.era,
                               hair=args.hair, limit=args.limit)
        if not args.dry_run:
            if source == "github":
                download_release(rows, url, args.output)
            else:
                for row in rows:
                    download(row, repo, args.output, args.use_hub)
        print(json.dumps({"source": source, "repo": repo, "dryRun": args.dry_run, "count": len(rows),
                          "files": [r["hfFilePath"] for r in rows]}, indent=2))
    except (OSError, ValueError, ImportError, BadZipFile, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
