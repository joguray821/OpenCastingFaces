"""Measure one YuNet face and optionally frame it as a 1024 x 1536 PNG."""
import argparse
import json
import math
from pathlib import Path

WIDTH, HEIGHT = 1024, 1536
GRAY = (214, 218, 223)


def geometry(face, width, height):
    """YuNet returns a box followed by the eyes, nose and mouth corners."""
    x, y, w, h, lx, ly, rx, ry = map(float, face[:8])
    if not all(map(math.isfinite, (x, y, w, h, lx, ly, rx, ry, width, height))):
        raise ValueError("Non-finite landmarks")
    if not (w > 0 and h > 0 and 0 <= lx < rx < width
            and 0 <= ly < height and 0 <= ry < height):
        raise ValueError("Invalid face box or eye coordinates")
    return {
        "iodRatio": math.hypot(rx - lx, ry - ly) / width,
        "eyeXRatio": (lx + rx) / (2 * width),
        "eyeYRatio": (ly + ry) / (2 * height),
        "faceHRatio": h / height,
        "bboxAspectWH": w / h,
        "headRollDeg": math.degrees(math.atan2(ry - ly, rx - lx)),
    }


def solve_crop(metrics, width, height):
    """Return the inverse affine map used by Pillow, in source pixels."""
    ex = metrics["eyeXRatio"] * width
    ey = metrics["eyeYRatio"] * height
    angle = math.radians(metrics["headRollDeg"])
    c, s = math.cos(angle), math.sin(angle)
    if not (0 < ex < width and 0 < ey < height and metrics["iodRatio"] > 0
            and abs(angle) < math.pi / 4):
        raise ValueError("Expected an upright portrait with two visible eyes")

    # Target a 19.7% eye separation. The lowest source coordinate sampled
    # along the output bottom occurs at one of the two corners after rotation.
    # Allow a small eye-line shift before increasing magnification.
    tx = WIDTH / 2
    margin = abs(s) * tx
    scale = max(0.197 * WIDTH / (metrics["iodRatio"] * width),
                (0.565 * HEIGHT * c + margin) / (height - ey))
    ty = max(0.415 * HEIGHT, HEIGHT - (scale * (height - ey) - margin) / c)
    a, b = c / scale, s / scale
    return (a, -b, ex - a * tx + b * ty,
            b, a, ey - b * tx - a * ty)


def render(image, transform):
    from PIL import Image

    return image.transform((WIDTH, HEIGHT), Image.Transform.AFFINE, transform,
                           resample=Image.Resampling.BICUBIC, fillcolor=GRAY)


def detect_face(detector, bgr):
    """Return a single face in original coordinates, even on large inputs."""
    import cv2

    h, w = bgr.shape[:2]
    scale = min(1.0, 960 / max(w, h))
    size = max(1, round(w * scale)), max(1, round(h * scale))
    small = cv2.resize(bgr, size, interpolation=cv2.INTER_AREA) if scale < 1 else bgr
    detector.setInputSize(size)
    _, faces = detector.detect(small)
    count = 0 if faces is None else len(faces)
    if count != 1:
        raise ValueError(f"Expected one face, detected {count}")
    face = faces[0].copy()
    face[:14:2] *= w / size[0]
    face[1:14:2] *= h / size[1]
    return face


def measure(detector, image):
    import cv2
    import numpy as np

    bgr = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
    return geometry(detect_face(detector, bgr), *image.size)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--yunet-model", type=Path, required=True, help="YuNet ONNX file")
    parser.add_argument("--output", type=Path, help="Aligned PNG")
    parser.add_argument("--report-json", type=Path, help="Also save the JSON printed to stdout")
    parser.add_argument("--check-only", action="store_true", help="Measure without writing an image")
    args = parser.parse_args(argv)
    if not args.check_only and (not args.output or args.output.suffix.lower() != ".png"):
        parser.error("Supply --output FILE.png or --check-only")
    paths = [p.resolve() for p in (args.input, args.yunet_model, args.output, args.report_json) if p]
    if len(paths) != len(set(paths)):
        parser.error("Use distinct input, model and output files")
    try:
        import cv2
        from PIL import Image, ImageOps
    except ImportError as exc:
        parser.error(f"{exc}. Install requirements.txt")
    try:
        detector = cv2.FaceDetectorYN.create(str(args.yunet_model), "", (320, 320), 0.85)
        with Image.open(args.input) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
        report = {"inputSize": image.size, "geometry": measure(detector, image)}
        if not args.check_only:
            transform = solve_crop(report["geometry"], *image.size)
            aligned = render(image, transform)
            report["alignedGeometry"] = measure(detector, aligned)
            report["outputSize"] = aligned.size
            args.output.parent.mkdir(parents=True, exist_ok=True)
            aligned.save(args.output, format="PNG")
        payload = json.dumps(report, indent=2, allow_nan=False)
        if args.report_json:
            args.report_json.parent.mkdir(parents=True, exist_ok=True)
            args.report_json.write_text(payload + "\n", encoding="utf-8")
        print(payload)
    except (OSError, ValueError, cv2.error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
