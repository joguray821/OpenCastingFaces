"""Compare one casting reference with a directory of generated scenes."""
import argparse
import html
import json
import math
from pathlib import Path

from align_casting import detect_face

EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif"}


def cosine_similarity(left, right):
    a, b = tuple(map(float, left)), tuple(map(float, right))
    if len(a) != len(b) or not a:
        raise ValueError("Expected two embeddings of the same nonzero length")
    na, nb = math.hypot(*a), math.hypot(*b)
    if not (0 < na < math.inf and 0 < nb < math.inf):
        raise ValueError("Invalid embedding norm")
    score = math.fsum((x / na) * (y / nb) for x, y in zip(a, b))
    return max(-1.0, min(1.0, score))


def benchmark(reference, images, embed, threshold=0.50):
    if not -1 <= threshold <= 1:
        raise ValueError("Threshold must be between -1 and 1")
    anchor = embed(reference)
    cosine_similarity(anchor, anchor)  # Fail early on an invalid reference.
    rows = []
    for image in images:
        try:
            score = cosine_similarity(anchor, embed(image))
            status = "PASS" if score >= threshold else "FAIL"
            rows.append({"file": image.name, "cosine": score, "status": status})
        except (ValueError, OSError) as exc:
            rows.append({"file": image.name, "cosine": None, "status": "ERROR", "error": str(exc)})
    if not rows:
        raise ValueError("No candidate images found")
    counts = {key: sum(r["status"] == key for r in rows) for key in ("PASS", "FAIL", "ERROR")}
    return {"reference": reference.name, "threshold": threshold, "counts": counts, "results": rows}


def markdown_report(report):
    def cell(value):
        return html.escape(value).replace("\\", "\\\\").replace("|", "\\|").replace(
            "\r", " ").replace("\n", " ")

    lines = [
        "# SFace identity consistency", "",
        f"Reference **{cell(report['reference'])}** · PASS ≥ {report['threshold']}", "",
        "| Image | Cosine | Result | Detail |", "| --- | ---: | --- | --- |",
    ]
    for row in report["results"]:
        score = "—" if row["cosine"] is None else f"{row['cosine']:.6f}"
        detail = cell(row.get("error", ""))
        lines.append(f"| {cell(row['file'])} | {score} | {row['status']} | {detail} |")
    lines.extend(["", " · ".join(f"{n} {key}" for key, n in report["counts"].items())])
    return "\n".join(lines) + "\n"


def make_embedder(cv2, yunet, sface):
    detector = cv2.FaceDetectorYN.create(str(yunet), "", (320, 320), 0.85)
    recognizer = cv2.FaceRecognizerSF.create(str(sface), "")

    def embed(path):
        try:
            image = cv2.imread(str(path))
            if image is None:
                raise ValueError(f"Cannot decode {path.name}")
            face = detect_face(detector, image)
            crop = recognizer.alignCrop(image, face)
            return recognizer.feature(crop).flatten().tolist()
        except cv2.error as exc:
            raise ValueError(f"OpenCV inference failed for {path.name}") from exc

    return embed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path, help="Directory of generated images")
    parser.add_argument("--yunet-model", required=True, type=Path)
    parser.add_argument("--sface-model", required=True, type=Path)
    parser.add_argument("--threshold", type=float, default=0.50)
    parser.add_argument("--report-json", type=Path, default=Path("sface.json"))
    parser.add_argument("--report-md", type=Path, default=Path("sface.md"))
    args = parser.parse_args(argv)
    if not args.input.is_dir():
        parser.error("--input must be a directory")
    if args.report_json.suffix.lower() != ".json" or args.report_md.suffix.lower() != ".md":
        parser.error("Report files must end in .json and .md")
    try:
        import cv2
    except ImportError as exc:
        parser.error(f"{exc}. Install requirements.txt")
    try:
        images = sorted(p for p in args.input.iterdir() if p.is_file()
                        and p.suffix.lower() in EXTENSIONS and p.resolve() != args.reference.resolve())
        embed = make_embedder(cv2, args.yunet_model, args.sface_model)
        report = benchmark(args.reference, images, embed, args.threshold)
        payload = json.dumps(report, indent=2, allow_nan=False)
        for path, body in ((args.report_json, payload + "\n"), (args.report_md, markdown_report(report))):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        print(payload)
    except (OSError, ValueError, cv2.error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
