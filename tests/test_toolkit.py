"""Offline toolkit checks and distribution checks for OpenCastingFaces v3.0.0."""
import base64
import hashlib
import io
import json
import math
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from unittest.mock import Mock, patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import align_casting as align
import download
import eval_identity_sface as sface

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)
JPEG = b"\xff\xd8\xff\xe0overview\xff\xd9"
SHEETS = {"face01": "FACE-01", "body01": "BODY-01", "hair01": "HAIR-01"}
PACKS = {"portraits": 1000, "lock-cards-raw": 480, "lock-cards-labeled": 480, "overviews": 160}
ROW = {
    "id": "N0001", "identityVersion": 2, "heritageGroup": "east_asian",
    "ethnicityRegion": "east_asian_jp", "eraAesthetic": "modern_editorial",
    "skinFinish": "natural_clear", "makeupTier": "refined_daily", "hairColor": "dark_brown",
    "hairStyle": "long_waves", "eyeColor": "brown", "archetype": "atelier_curator",
    "geometry": {"iodRatio": .2, "eyeXRatio": .5, "eyeYRatio": .41, "faceHRatio": .39,
                 "bboxAspectWH": .73, "headRollDeg": -1.25},
    "license": "CC-BY-4.0", "hfFilePath": "portraits/N0001/v2.png",
    "sha256": hashlib.sha256(PNG).hexdigest(),
    "lockCards": {
        "standard": "texture-v3",
        "overview": {"hfFilePath": "lock-cards/overviews/N0001_LOCK-SHEET_overview.jpg",
                     "sha256": hashlib.sha256(JPEG).hexdigest()},
        "sheets": {key: {
            "rawPath": f"lock-cards/raw/N0001_{tag}_raw.png",
            "rawSha256": hashlib.sha256(PNG + tag.encode()).hexdigest(),
            "cardPath": f"lock-cards/cards/N0001_{tag}_card.png",
            "cardSha256": hashlib.sha256(PNG + tag.encode() + b"card").hexdigest(),
            "width": 1536, "height": 1024, "sfaceMain": 0.8, "sfaceMin": 0.7, "status": "PASS",
        } for key, tag in SHEETS.items()},
    },
}


def cli(name, *args):
    return subprocess.run([sys.executable, "-B", str(SCRIPTS / name), *args],
                          check=True, capture_output=True, text=True, timeout=20).stdout


class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((ROOT / "schema/metadata.schema.json").read_text())

    def test_v3_release_integrity(self):
        from collections import Counter
        lines = (ROOT / "metadata.jsonl").read_text(encoding="ascii").splitlines()
        self.assertEqual(len(lines), 1000)
        rows = download.select_rows(lines)
        ids = [r["id"] for r in rows]
        self.assertEqual(len(ids), 1000)
        self.assertEqual(ids, sorted(set(ids)))
        self.assertEqual(hashlib.sha256("".join(i + "\n" for i in ids).encode()).hexdigest(),
                         "90c7043d03c61176db949b0c976a67846000d13a3133a447580f586404abad0f")
        self.assertEqual(len({r["sha256"].lower() for r in rows}), 1000)
        self.assertEqual(Counter(r["identityVersion"] for r in rows), {1: 444, 2: 556})
        self.assertEqual(Counter(r["heritageGroup"] for r in rows), {
            "east_asian": 750, "slavic_eastern_europe": 100, "italian_mediterranean": 55,
            "classic_70s_80s_western": 71, "eurasian_mixed": 24,
        })
        nulls = Counter()
        for row in rows:
            self.assertEqual(row.keys(), ROW.keys())
            self.assertEqual(row["geometry"].keys(), ROW["geometry"].keys())
            self.assertTrue(all(math.isfinite(n) for n in row["geometry"].values()))
            self.assertRegex(row["id"], r"^N[0-9]{4}$")
            self.assertEqual(row["hfFilePath"], f"portraits/{row['id']}.png")
            for key in ("ethnicityRegion", "eraAesthetic", "skinFinish", "makeupTier",
                        "hairColor", "hairStyle", "eyeColor", "archetype"):
                if row[key] is None:
                    self.assertIsNone(row["lockCards"])
                    self.assertLess(row["id"], "N1401")
                    nulls[key] += 1
                else:
                    self.assertRegex(row[key], r"^[a-z0-9]+(_[a-z0-9]+)*$")
        self.assertEqual(nulls, dict(ethnicityRegion=489, hairColor=546, hairStyle=546,
                                     eyeColor=546, skinFinish=546, makeupTier=546))

    def test_v2_1_lines_are_byte_identical(self):
        lines = (ROOT / "metadata.jsonl").read_bytes().splitlines(keepends=True)
        frozen = [line for line in lines if json.loads(line)["lockCards"] is not None]
        self.assertEqual(len(frozen), 160)
        self.assertEqual(hashlib.sha256(b"".join(frozen)).hexdigest(),
                         "c390aad4e5e2a34971dcff7663420c2b615cb779bda6880a5de69ab3b57c49fe")
        rows = list(map(json.loads, frozen))
        self.assertEqual(sum("N1401" <= r["id"] <= "N1900" for r in rows), 130)
        for row in rows:
            self.assertEqual(row["identityVersion"], 2)
            if "N1401" <= row["id"] <= "N1900":
                self.assertEqual((row["skinFinish"], row["makeupTier"]), ("natural_clear", "refined_daily"))
                self.assertNotEqual(row["eraAesthetic"], "classic_porcelain_editorial")
            for key, low, high in (("iodRatio", .186, .208), ("eyeYRatio", .395, .432),
                                   ("faceHRatio", .345, .415), ("bboxAspectWH", .69, .79),
                                   ("headRollDeg", -2.5, 2.5)):
                self.assertTrue(low <= row["geometry"][key] <= high, (row["id"], key))

    def test_v2_0_lock_cards_and_id_order_are_unchanged(self):
        rows = list(map(json.loads, (ROOT / "metadata.jsonl").read_bytes().splitlines()))
        frozen = json.dumps([[r["id"], r["lockCards"]] for r in rows if r["lockCards"] is not None],
                            sort_keys=True, separators=(",", ":"))
        self.assertEqual(hashlib.sha256(frozen.encode()).hexdigest(),
                         "81b0e95a18f19cb8e15b7653c4e3acdd97cee42fe7128dbecb130cc3ba2c8128")

    def test_all_lock_cards(self):
        digests = set()
        for row in map(json.loads, (ROOT / "metadata.jsonl").read_bytes().splitlines()):
            uid, lock = row["id"], row["lockCards"]
            digests.add(row["sha256"])
            if lock is None:
                continue
            self.assertEqual(lock["standard"], "texture-v3")
            self.assertEqual(lock["overview"]["hfFilePath"], f"lock-cards/overviews/{uid}_LOCK-SHEET_overview.jpg")
            digests.add(lock["overview"]["sha256"])
            self.assertEqual(lock["sheets"].keys(), SHEETS.keys())
            for key, tag in SHEETS.items():
                sheet = lock["sheets"][key]
                self.assertEqual(sheet["rawPath"], f"lock-cards/raw/{uid}_{tag}_raw.png")
                self.assertEqual(sheet["cardPath"], f"lock-cards/cards/{uid}_{tag}_card.png")
                self.assertEqual((sheet["width"], sheet["height"], sheet["status"]), (1536, 1024, "PASS"))
                for field in ("sfaceMain", "sfaceMin"):
                    self.assertTrue(-1 <= sheet[field] <= 1)
                digests.update([sheet["rawSha256"], sheet["cardSha256"]])
        self.assertEqual(len({d.lower() for d in digests}), 2120)

    def test_schema_contract(self):
        self.assertEqual(self.schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for spec, record in ((self.schema, ROW), (self.schema["properties"]["geometry"], ROW["geometry"])):
            self.assertEqual(spec["type"], "object")
            self.assertFalse(spec["additionalProperties"])
            self.assertCountEqual(spec["required"], record)
            self.assertEqual(spec["properties"].keys(), record.keys())
            for key, field in spec["properties"].items():
                if "$ref" in field:
                    self.assertTrue(field["$ref"].startswith("#/$defs/"))
                    field = self.schema["$defs"][field["$ref"].split("/")[-1]]
                if "pattern" in field:
                    self.assertRegex(record[key], field["pattern"])
                if "const" in field:
                    self.assertEqual(record[key], field["const"])
                if "enum" in field:
                    self.assertIn(record[key], field["enum"])
                if "minimum" in field:
                    self.assertGreaterEqual(record[key], field["minimum"])
                if "exclusiveMinimum" in field:
                    self.assertGreater(record[key], field["exclusiveMinimum"])
                if "maximum" in field:
                    self.assertLessEqual(record[key], field["maximum"])

    def test_schema_constraints(self):
        fields = self.schema["properties"]
        self.assertEqual(fields["identityVersion"], {"type": "integer", "minimum": 1})
        self.assertEqual(fields["license"]["const"], "CC-BY-4.0")
        for path in ("../a.png", "/a.png", "a.jpeg", "foo/../a.png", "a.png?x"):
            self.assertNotRegex(path, fields["hfFilePath"]["pattern"])
        self.assertNotRegex("a" * 63, fields["sha256"]["pattern"])
        self.assertEqual(self.schema["$defs"]["ratio"],
                         {"type": "number", "exclusiveMinimum": 0, "maximum": 1})

    def test_draft_2020_12_validation(self):
        # The full validator can also be installed under the system Python
        # when the image-processing environment only contains vision packages.
        program = """
import json, sys
from jsonschema import Draft202012Validator
schema, sample, invalid, records = json.load(sys.stdin)
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)
validator.validate(sample)
for row in records:
    validator.validate(row)
for item in invalid:
    if validator.is_valid(item):
        raise AssertionError(item)
"""
        invalid = [dict(ROW, **{key: value}) for key, value in (
            ("identityVersion", 0), ("identityVersion", "v1"), ("license", "MIT"),
            ("sha256", "bad"), ("hfFilePath", "../f.png"), ("extra", True),
            ("geometry", {}), ("geometry", dict(ROW["geometry"], eyeYRatio=1.1)),
            ("geometry", dict(ROW["geometry"], bboxAspectWH=0)),
            ("geometry", dict(ROW["geometry"], headRollDeg=-91)),
        )]
        invalid.extend({k: v for k, v in ROW.items() if k != key} for key in ROW)
        nullable = {"ethnicityRegion", "eraAesthetic", "skinFinish", "makeupTier", "hairColor",
                    "hairStyle", "eyeColor", "archetype", "lockCards"}
        for key in nullable:
            ref = "lockCards" if key == "lockCards" else "tag"
            self.assertEqual(self.schema["properties"][key],
                             {"oneOf": [{"$ref": f"#/$defs/{ref}"}, {"type": "null"}]})
        invalid.extend(dict(ROW, **{key: None}) for key in ROW.keys() - nullable)
        invalid.extend(dict(ROW, geometry=dict(ROW["geometry"], **{key: None})) for key in ROW["geometry"])
        invalid.extend(dict(ROW, hairColor=value) for value in ("", "Dark", "dark-brown", "x__y", 3))
        lock = ROW["lockCards"]
        for path in ((), ("overview",), ("sheets",), ("sheets", "face01")):
            obj = lock
            for part in path:
                obj = obj[part]
            for field in (*obj, "extra"):
                item = deepcopy(ROW)
                target = item["lockCards"]
                for part in path:
                    target = target[part]
                if field == "extra":
                    target[field] = True
                else:
                    del target[field]
                invalid.append(item)
        invalid.append(dict(ROW, lockCards=dict(lock, standard="texture-v2")))
        for field, value in (("hfFilePath", "../a.jpg"), ("hfFilePath", "a.png"), ("sha256", "f" * 63)):
            invalid.append(dict(ROW, lockCards=dict(lock, overview=dict(lock["overview"], **{field: value}))))
        for field, value in (("rawPath", "a/../b.png"), ("cardPath", "/a.png"), ("cardPath", "a.jpg"),
                             ("rawSha256", "z" * 64), ("cardSha256", "f" * 65), ("width", 0), ("height", 1.5),
                             ("sfaceMain", 1.01), ("sfaceMin", -1.01), ("sfaceMain", "0.9"), ("status", "FAIL")):
            item = deepcopy(ROW)
            item["lockCards"]["sheets"]["hair01"][field] = value
            invalid.append(item)
        import importlib.util
        executable = sys.executable if importlib.util.find_spec("jsonschema") else "python3"
        records = list(map(json.loads, (ROOT / "metadata.jsonl").read_bytes().splitlines()))
        records.append(dict(ROW, **dict.fromkeys(nullable)))
        result = subprocess.run([executable, "-B", "-c", program], capture_output=True, text=True,
                                input=json.dumps([self.schema, ROW, invalid, records]), timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)


class AlignmentTests(unittest.TestCase):
    def test_geometry(self):
        metrics = align.geometry([350, 350, 300, 400, 400, 600, 600, 620], 1000, 1500)
        self.assertEqual(metrics.keys(), ROW["geometry"].keys())
        self.assertAlmostEqual(metrics["iodRatio"], math.hypot(.2, .02))
        self.assertEqual(metrics["eyeXRatio"], .5)
        self.assertAlmostEqual(metrics["eyeYRatio"], 610 / 1500)
        self.assertAlmostEqual(metrics["faceHRatio"], 400 / 1500)
        self.assertAlmostEqual(metrics["bboxAspectWH"], .75)
        self.assertAlmostEqual(metrics["headRollDeg"], math.degrees(math.atan(.1)))

    def test_invalid_landmarks(self):
        for face in ([0, 0, 20, 0, 5, 5, 15, 5], [0, 0, 20, 30, 5, 5, 5, 5],
                     [0, 0, 20, 30, 5, 5, 17, math.nan], [0, 0, 20, 30, 5, 5, 17, 101]):
            with self.assertRaises(ValueError):
                align.geometry(face, 100, 100)

    def test_rotation_and_eye_placement(self):
        metrics = align.geometry([200, 100, 300, 400, 350, 450, 510, 470], 1000, 1500)
        a, b, c, d, e, f = align.solve_crop(metrics, 1000, 1500)
        for sign, x, y in [(-1, 350, 450), (1, 510, 470)]:
            u, v = (.5 + sign * .197 / 2) * align.WIDTH, .415 * align.HEIGHT
            self.assertAlmostEqual(a * u + b * v + c, x)
            self.assertAlmostEqual(d * u + e * v + f, y)

    def test_bottom_edge_invariant(self):
        for w, h in ((1024, 1536), (600, 600), (700, 1100), (1920, 1080)):
            for roll in (-12, 0, 4, 15):
                for iod in (.14, .2, .31):
                    metrics = dict(ROW["geometry"], headRollDeg=roll, iodRatio=iod)
                    a, b, c, d, e, f = align.solve_crop(metrics, w, h)
                    for x in (0, align.WIDTH):
                        self.assertLessEqual(d * x + e * align.HEIGHT + f, h + 1e-8)
                    eye_y = (metrics["eyeYRatio"] * h - d * align.WIDTH / 2 - f) / e
                    self.assertTrue(.415 - 1e-8 <= eye_y / align.HEIGHT <= .435 + 1e-8)

    def test_gray_padding_does_not_float(self):
        from PIL import Image
        source = Image.new("RGB", (600, 900), "white")
        metrics = dict(ROW["geometry"], headRollDeg=0, iodRatio=.28, eyeYRatio=.25)
        result = align.render(source, align.solve_crop(metrics, *source.size))
        self.assertEqual(result.size, (1024, 1536))
        self.assertEqual(result.getpixel((512, 0)), align.GRAY)
        self.assertEqual(result.getpixel((512, 1535)), (255, 255, 255))

    def test_single_face_required(self):
        detector, image = Mock(), Mock(shape=(600, 400, 3))
        with patch.dict(sys.modules, {"cv2": Mock()}):
            for faces in (None, [], [[], []]):
                detector.detect.return_value = None, faces
                with self.assertRaises(ValueError):
                    align.detect_face(detector, image)

    def test_landmark_rescaling_preserves_confidence(self):
        import numpy as np
        cv, detector = Mock(), Mock()
        face = np.array([1., 2.] * 7 + [.93])
        detector.detect.return_value = None, [face]
        with patch.dict(sys.modules, {"cv2": cv}):
            result = align.detect_face(detector, Mock(shape=(1920, 1280, 3)))
        detector.setInputSize.assert_called_once_with((640, 960))
        self.assertEqual(result.tolist(), [2., 4.] * 7 + [.93])

    def test_alignment_help(self):
        help_text = cli("align_casting.py", "--help")
        for flag in ("--input", "--output", "--yunet-model", "--check-only", "--report-json"):
            self.assertIn(flag, help_text)


class IdentityTests(unittest.TestCase):
    def test_cosine(self):
        for vector, expected in (([3, 0], 1), ([0, 1], 0), ([-1, 0], -1), ([3, 4], .6)):
            self.assertAlmostEqual(sface.cosine_similarity([2, 0], vector), expected)
        self.assertAlmostEqual(sface.cosine_similarity([1e200], [1e200]), 1)

    def test_invalid_embeddings(self):
        for vector in ([], [0, 0], [1], [1, math.inf], [math.nan, 1]):
            with self.assertRaises(ValueError):
                sface.cosine_similarity([1, 0], vector)

    def test_threshold_errors_and_markdown(self):
        samples = {"ref.png": [1, 0], "dress|day.png": [1, math.sqrt(3)],
                   "coat.png": [-1, 0], "empty.png": [0, 0]}
        report = sface.benchmark(Path("ref.png"), list(map(Path, list(samples)[1:])),
                                 lambda p: samples[p.name])
        self.assertEqual(report["counts"], {"PASS": 1, "FAIL": 1, "ERROR": 1})
        self.assertIsNone(report["results"][2]["cosine"])
        self.assertEqual(json.loads(json.dumps(report, allow_nan=False)), report)
        md = sface.markdown_report(report)
        self.assertIn(r"| dress\|day.png | 0.500000 | PASS |", md)
        self.assertIn("| coat.png | -1.000000 | FAIL |", md)
        self.assertIn("| empty.png | — | ERROR |", md)

    def test_invalid_benchmark(self):
        for threshold in (1.1, -1.1, math.nan, .5):
            with self.assertRaises(ValueError):
                sface.benchmark(Path("ref.png"), [], lambda p: [1, 0], threshold)

    def test_help(self):
        help_text = cli("eval_identity_sface.py", "--help")
        for flag in ("--threshold", "--sface-model", "--yunet-model", "--report-md", "--report-json"):
            self.assertIn(flag, help_text)


class CommandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.reference = self.root / "reference.png"
        self.reference.write_bytes(PNG)
        self.cv = Mock(error=RuntimeError)

    def test_check_only_then_render(self):
        from PIL import Image
        Image.new("RGB", (800, 1200), align.GRAY).save(self.reference)
        target, report = self.root / "aligned.png", self.root / "report.json"
        args = ["--input", str(self.reference), "--yunet-model", "yunet.onnx",
                "--output", str(target), "--report-json", str(report)]
        before = ROW["geometry"]
        after = dict(before, headRollDeg=0)
        with patch.dict(sys.modules, {"cv2": self.cv}), redirect_stdout(io.StringIO()), \
                patch.object(align, "measure", side_effect=[before, before, after]) as measure:
            align.main(args + ["--check-only"])
            self.assertFalse(target.exists())
            self.assertEqual(json.loads(report.read_text())["geometry"], before)
            align.main(args)
            self.assertEqual(measure.call_count, 3)
        self.assertEqual(json.loads(report.read_text())["alignedGeometry"], after)
        with Image.open(target) as result:
            self.assertEqual((result.format, result.size), ("PNG", (1024, 1536)))

    def test_benchmark_writes_both_formats(self):
        import numpy as np
        (self.root / "outfit.png").write_bytes(PNG)
        (self.root / "ignored.txt").write_text("ignored")
        report, table = self.root / "scores.json", self.root / "scores.md"
        args = ["--input", str(self.root), "--reference", str(self.reference),
                "--yunet-model", "yunet.onnx", "--sface-model", "sface.onnx",
                "--report-json", str(report), "--report-md", str(table)]
        model = self.cv.FaceRecognizerSF.create.return_value
        model.feature.side_effect = [np.array([[1, 0]]), np.array([[3, 4]])]
        with patch.dict(sys.modules, {"cv2": self.cv}), patch.object(sface, "detect_face"), \
                redirect_stdout(io.StringIO()) as out:
            sface.main(args)
        data = json.loads(report.read_text())
        self.assertEqual(json.loads(out.getvalue()), data)
        self.assertEqual(model.alignCrop.call_count, 2)
        self.assertEqual(data["counts"], {"PASS": 1, "FAIL": 0, "ERROR": 0})
        self.assertIn("outfit.png | 0.600000 | PASS", table.read_text())

    def test_example_uses_image_edit(self):
        script = ROOT / "examples/openai_consistent_portrait.py"
        target = self.root / "outfit.png"
        sdk = Mock()
        edit = sdk.OpenAI.return_value.images.edit
        edit.return_value.data = [Mock(b64_json=base64.b64encode(PNG))]
        with patch.dict(sys.modules, {"openai": sdk}), patch.dict(os.environ, {"OPENAI_API_KEY": "mock"}), \
                patch.object(sys, "argv", [str(script), str(self.reference), str(target)]):
            runpy.run_path(str(script), run_name="__main__")
        sdk.OpenAI.assert_called_once_with(api_key="mock")
        self.assertEqual(edit.call_args.kwargs["image"].name, str(self.reference))
        self.assertEqual(edit.call_args.kwargs["size"], "1024x1536")
        self.assertEqual(target.read_bytes(), PNG)


class DownloadTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.lines = [json.dumps(r) + "\n" for r in (
            dict(ROW, heritageGroup="eurasian_mixed", hfFilePath="skip.png"),
            ROW, dict(ROW, hfFilePath="second.png"),
        )]
        self.manifest = self.root / "metadata.jsonl"
        self.manifest.write_text("".join(self.lines))
        self.out = self.root / "output"
        self.args = ["--metadata", str(self.manifest), "--output", str(self.out)]

    @staticmethod
    def archive(items):
        data = io.BytesIO()
        with ZipFile(data, "w") as archive:
            for name, body in items:
                archive.writestr(name, body)
        data.seek(0)
        return data

    def test_full_manifest_dry_run_counts(self):
        for pack, count in {**PACKS, "all": 2120}.items():
            with self.subTest(pack=pack), patch.object(download, "urlopen") as fetch, \
                    redirect_stdout(io.StringIO()) as out:
                download.main(["--metadata", str(ROOT / "metadata.jsonl"), "--assets", pack, "--dry-run"])
                result = json.loads(out.getvalue())
                self.assertEqual(result["count"], 1000)
                self.assertEqual(result["fileCount"], count)
                self.assertEqual(len(set(result["files"])), count)
                fetch.assert_not_called()

    def test_github_download_every_mode(self):
        bodies = {
            "portraits": {ROW["hfFilePath"]: PNG},
            "lock-cards-raw": {f"lock-cards/raw/N0001_{tag}_raw.png": PNG + tag.encode()
                               for tag in SHEETS.values()},
            "lock-cards-labeled": {f"lock-cards/cards/N0001_{tag}_card.png": PNG + tag.encode() + b"card"
                                   for tag in SHEETS.values()},
            "overviews": {ROW["lockCards"]["overview"]["hfFilePath"]: JPEG},
        }
        for mode in (*PACKS, "all"):
            packs = list(PACKS) if mode == "all" else [mode]
            urls = []
            for pack in packs:
                tag = "v3.0.0" if pack == "portraits" else "v2.0.0"
                suffix = "portraits-part1-500" if pack == "portraits" else f"{pack}-{PACKS[pack]}"
                filename = f"OpenCastingFaces-{tag}-{suffix}.zip"
                urls.append(f"https://github.com/A/B/releases/download/{tag}/{filename}")
                self.assertEqual(download.release_url("A/B", pack), urls[-1])
            archives = [self.archive(bodies[p].items()) for p in packs]
            target = self.out / mode
            with self.subTest(mode=mode), patch.object(download, "urlopen", side_effect=archives) as fetch, \
                    redirect_stdout(io.StringIO()) as out:
                download.main(self.args + ["--github-release", "A/B", "--assets", mode, "--output", str(target),
                                           "--heritage", "east_asian", "--limit", "1"])
                self.assertEqual([call.args[0] for call in fetch.call_args_list], urls)
                expected = {name: body for p in packs for name, body in bodies[p].items()}
                self.assertEqual(json.loads(out.getvalue()), {
                    "assets": mode, "source": "github", "repo": "A/B", "dryRun": False,
                    "count": 1, "fileCount": len(expected), "files": list(expected),
                })
                self.assertEqual({p.relative_to(target).as_posix(): p.read_bytes()
                                  for p in target.rglob("*") if p.is_file()}, expected)

    def test_hf_all_http_and_hub(self):
        self.manifest.write_text(self.lines[1])
        files = {ROW["hfFilePath"]: PNG, ROW["lockCards"]["overview"]["hfFilePath"]: JPEG}
        for tag in SHEETS.values():
            files[f"lock-cards/raw/N0001_{tag}_raw.png"] = PNG + tag.encode()
            files[f"lock-cards/cards/N0001_{tag}_card.png"] = PNG + tag.encode() + b"card"
        prefix = "https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces/resolve/main/"

        def fetch(url, timeout):
            self.assertTrue(url.startswith(prefix))
            return io.BytesIO(files[url[len(prefix):]])

        def cached(repo_id, filename, repo_type):
            self.assertEqual((repo_id, repo_type), ("VibeGenLab/OpenCastingFaces", "dataset"))
            cache = self.root / "cache"
            cache.write_bytes(files[filename])
            return str(cache)

        for use_hub in (False, True):
            hub = Mock()
            hub.hf_hub_download.side_effect = cached
            with self.subTest(use_hub=use_hub), patch.dict(sys.modules, {"huggingface_hub": hub}), \
                    patch.object(download, "urlopen", side_effect=fetch) as http, redirect_stdout(io.StringIO()) as out:
                download.main(self.args + ["--source", "hf", "--assets", "all"] + (["--use-hub"] if use_hub else []))
                result = json.loads(out.getvalue())
                self.assertEqual((result["source"], result["count"], result["fileCount"]), ("hf", 1, 8))
                self.assertEqual({p: (self.out / p).read_bytes() for p in result["files"]}, files)
                self.assertEqual((http.call_count, hub.hf_hub_download.call_count), (0, 8) if use_hub else (8, 0))

    def test_single_zip_url_redacts_query(self):
        url = "https://example.invalid/cards.zip?signature=example"
        name = ROW["lockCards"]["overview"]["hfFilePath"]
        with patch.object(download, "urlopen", return_value=self.archive([(name, JPEG)])) as fetch, \
                redirect_stdout(io.StringIO()) as out:
            args = self.args + ["--github-release", url, "--limit", "1", "--assets"]
            download.main(args + ["overviews"])
            fetch.assert_called_once_with(url, timeout=60)
            self.assertEqual(json.loads(out.getvalue())["repo"], url.split("?")[0])
            self.assertEqual((self.out / name).read_bytes(), JPEG)

    def test_portrait_parts_use_manifest_positions(self):
        # The two matching records straddle the split, with a blank line before them.
        filler = dict(ROW, lockCards=None, hairStyle=None, hairColor=None)
        before = dict(filler, hfFilePath="before.png", hairStyle="waves")
        after = dict(before, heritageGroup="eurasian_mixed", hfFilePath="after.png")
        self.manifest.write_text("\n" + (json.dumps(filler) + "\n") * 499
                                 + json.dumps(before) + "\n" + json.dumps(after) + "\n")
        prefix = "https://github.com/A/B/releases/download/v3.0.0/OpenCastingFaces-v3.0.0-portraits-"
        names = {1: "before.png", 2: "after.png"}
        for filters, parts in ((["--limit", "1"], [1]), (["--heritage", "eurasian_mixed", "--limit", "1"], [2]),
                               ([], [1, 2])):
            archives = [self.archive([(names[i], PNG)]) for i in parts]
            with self.subTest(parts=parts), patch.object(download, "urlopen", side_effect=archives) as fetch, \
                    redirect_stdout(io.StringIO()) as out:
                download.main(self.args + ["--github-release", "A/B", "--hair", "waves"] + filters)
                self.assertEqual([c.args[0] for c in fetch.call_args_list],
                                 [prefix + f"part{i}-500.zip" for i in parts])
                self.assertEqual(json.loads(out.getvalue())["files"], [names[i] for i in parts])
                for i in parts:
                    self.assertEqual((self.out / names[i]).read_bytes(), PNG)
        url = "https://example.invalid/combined.zip"
        archive = self.archive([(name, PNG) for name in names.values()])
        with patch.object(download, "urlopen", return_value=archive) as fetch, redirect_stdout(io.StringIO()):
            download.main(self.args + ["--github-release", url, "--hair", "waves"])
            fetch.assert_called_once_with(url, timeout=60)

    def test_nullable_filters_and_empty_card_packs(self):
        row = dict(ROW, lockCards=None, hairStyle=None, hairColor=None, eraAesthetic=None)
        self.assertTrue(download.matches(row))
        self.assertFalse(download.matches(row, hair="brown"))
        self.assertFalse(download.matches(row, era="modern_editorial"))
        self.assertFalse(download.matches(row, lock_cards_only=True))
        self.assertTrue(download.matches(ROW, lock_cards_only=True))
        self.manifest.write_text(json.dumps(row))
        for pack in ("lock-cards-raw", "lock-cards-labeled", "overviews"):
            self.assertEqual(list(download.asset_files(row, pack)), [])
            with patch.object(download, "urlopen") as fetch, redirect_stdout(io.StringIO()) as out:
                download.main(self.args + ["--assets", pack])
                self.assertEqual(json.loads(out.getvalue())["fileCount"], 0)
                fetch.assert_not_called()

    def test_lock_cards_only_cli(self):
        for mode, count in (("portraits", 160), ("all", 1280)):
            report = json.loads(cli("download.py", "--metadata", str(ROOT / "metadata.jsonl"),
                                    "--assets", mode, "--lock-cards-only", "--dry-run"))
            self.assertEqual((report["count"], report["fileCount"]), (160, count))
            self.assertEqual(report["files"][0], "portraits/N0601.png")

    def test_full_release_routes_mixed_rows(self):
        args = ["--metadata", str(ROOT / "metadata.jsonl"), "--assets", "all"]
        with patch.object(download, "download_release") as release, redirect_stdout(io.StringIO()):
            download.main(args)
            self.assertEqual([(call.args[1].rsplit("/", 1)[1], len(call.args[0]))
                              for call in release.call_args_list], [
                ("OpenCastingFaces-v3.0.0-portraits-part1-500.zip", 500),
                ("OpenCastingFaces-v3.0.0-portraits-part2-500.zip", 500),
                ("OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip", 480),
                ("OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip", 480),
                ("OpenCastingFaces-v2.0.0-overviews-160.zip", 160),
            ])
        with patch.object(download, "download") as hf, redirect_stdout(io.StringIO()) as out:
            download.main(args + ["--source", "hf"])
            self.assertEqual(hf.call_count, 2120)
            self.assertEqual([call.args[0]["hfFilePath"] for call in hf.call_args_list],
                             json.loads(out.getvalue())["files"])

    def test_single_zip_all_mixed_rows(self):
        row = dict(ROW, lockCards=None, hfFilePath="portrait.png")
        self.manifest.write_text(json.dumps(row) + "\n" + self.lines[1])
        files = {"portrait.png": PNG, ROW["hfFilePath"]: PNG, ROW["lockCards"]["overview"]["hfFilePath"]: JPEG}
        for tag in SHEETS.values():
            files[f"lock-cards/raw/N0001_{tag}_raw.png"] = PNG + tag.encode()
            files[f"lock-cards/cards/N0001_{tag}_card.png"] = PNG + tag.encode() + b"card"
        url = "https://example.invalid/all.zip"
        with patch.object(download, "urlopen", return_value=self.archive(files.items())) as fetch, \
                redirect_stdout(io.StringIO()) as out:
            download.main(self.args + ["--github-release", url, "--assets", "all"])
            fetch.assert_called_once_with(url, timeout=60)
            self.assertEqual(json.loads(out.getvalue())["fileCount"], 9)
            self.assertEqual({p: (self.out / p).read_bytes() for p in files}, files)

    def test_malformed_card_rejected_even_when_requesting_portraits(self):
        item = deepcopy(ROW)
        item["lockCards"]["sheets"]["body01"]["cardSha256"] = "xyz"
        self.manifest.write_text(json.dumps(dict(ROW, lockCards=None, hfFilePath="first.png"))
                                 + "\n" + json.dumps(item))
        for source in ("github", "hf"):
            with patch.object(download, "urlopen") as fetch, redirect_stderr(io.StringIO()) as err, \
                    self.assertRaises(SystemExit):
                download.main(self.args + ["--source", source])
            self.assertIn("SHA-256", err.getvalue())
            fetch.assert_not_called()

    def test_bad_signatures_and_digests_do_not_replace_files(self):
        for ext, good, wrong in (("jpg", JPEG, PNG), ("png", PNG, JPEG)):
            target = self.root / f"old.{ext}"
            target.write_bytes(b"previous")
            for body, expected, message in ((wrong, wrong, "signature"), (good + b"x", good, "SHA-256")):
                with self.assertRaisesRegex(ValueError, message):
                    download.verified_copy(io.BytesIO(body), target, hashlib.sha256(expected).hexdigest())
                self.assertEqual(target.read_bytes(), b"previous")

    def test_overview_entry_count_and_limits(self):
        name = ROW["lockCards"]["overview"]["hfFilePath"]
        self.assertEqual(download.MAX_FILE_SIZE, 32 * 1024**2)
        with self.assertWarns(UserWarning):
            duplicate = self.archive([(name, JPEG)] * 2)
        for data in (duplicate, self.archive([]), self.archive([(name, JPEG + b"x")]),
                     self.archive([(name, PNG)]), self.archive([(name, JPEG[:2] + b"z" + JPEG[3:])])):
            with patch.object(download, "MAX_FILE_SIZE", len(JPEG)), patch.object(download, "urlopen", return_value=data), \
                    redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                download.main(self.args + ["--assets", "overviews", "--limit", "1"])
            self.assertFalse((self.out / name).exists())
        with patch.object(download, "MAX_FILE_SIZE", len(JPEG)), \
                patch.object(download, "urlopen", return_value=io.BytesIO(JPEG + b"x")), \
                redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit):
            download.main(self.args + ["--assets", "overviews", "--limit", "1", "--source", "hf"])
        self.assertIn("Oversized", err.getvalue())

    def test_unsafe_or_unapproved_lock_cards_rejected_before_download(self):
        for field, value in (("rawPath", "../x.png"), ("cardPath", "a/../b.png"), ("cardPath", "x.jpg"),
                             ("rawPath", "a\\b.png"), ("cardPath", "x.png\n"), ("rawSha256", "a" * 63),
                             ("cardSha256", None), ("status", "HOLD"), ("standard", "texture-v2"),
                             ("hfFilePath", "/b.jpg"), ("hfFilePath", "x.png"), ("sha256", "x" * 64),
                             ("hfFilePath", "a/../b.jpg"), ("cardPath", "PORTRAITS/N0001/v2.png")):
            item = deepcopy(ROW)
            lock = item["lockCards"]
            target = lock if field == "standard" else (
                lock["overview"] if field in ("hfFilePath", "sha256") else lock["sheets"]["hair01"])
            target[field] = value
            self.manifest.write_text(json.dumps(item))
            with self.subTest(field=field, value=value), patch.object(download, "urlopen") as fetch, \
                    redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                download.main(self.args + ["--assets", "all"])
            fetch.assert_not_called()
            self.assertFalse(self.out.exists())

    def test_github_default_streams_once_and_filters(self):
        archive = self.archive([("skip.png", b"not selected"), ("../escape.png", PNG),
                                ("metadata.jsonl", b"untrusted"), (ROW["hfFilePath"], PNG),
                                ("second.png", PNG)])
        with patch.object(download, "urlopen", return_value=archive) as fetch, redirect_stdout(io.StringIO()) as out:
            download.main(self.args + ["--heritage", "east_asian"])
        fetch.assert_called_once_with("https://github.com/joguray821/OpenCastingFaces/releases/download/"
                                      "v3.0.0/OpenCastingFaces-v3.0.0-portraits-part1-500.zip", timeout=60)
        self.assertTrue(archive.closed)
        report = json.loads(out.getvalue())
        self.assertEqual((report["assets"], report["count"], report["fileCount"]), ("portraits", 2, 2))
        self.assertEqual(report["source"], "github")
        self.assertEqual(report["files"], [ROW["hfFilePath"], "second.png"])
        self.assertEqual({p.relative_to(self.out).as_posix(): p.read_bytes()
                          for p in self.out.rglob("*") if p.is_file()}, {name: PNG for name in report["files"]})
        self.assertFalse((self.root / "escape.png").exists())

    def test_release_override_and_empty_selection(self):
        url = "https://example.invalid/releases/test.zip"
        self.assertTrue(download.release_url("Example/Faces").startswith("https://github.com/Example/Faces/"))
        for invalid in ("../bad", "file:///a.zip", "https://example.invalid/page", "https://a:b@host/a.zip"):
            with self.assertRaises(ValueError):
                download.release_url(invalid)
        with patch.object(download, "urlopen", return_value=self.archive([("skip.png", PNG)])) as fetch, \
                redirect_stdout(io.StringIO()):
            download.main(self.args + ["--limit", "0"])
            download.main(self.args + ["--dry-run"])
            fetch.assert_not_called()
            download.main(self.args + ["--source", "github", "--github-release", url, "--limit", "1"])
            fetch.assert_called_once_with(url, timeout=60)
        self.assertEqual((self.out / "skip.png").read_bytes(), PNG)

    def test_release_rejects_missing_duplicate_corrupt_and_wrong_png(self):
        self.out.mkdir()
        previous = self.out / "skip.png"
        previous.write_bytes(b"previous")
        with self.assertWarns(UserWarning):
            duplicate = self.archive([("skip.png", PNG)] * 2)
        for data in (self.archive([]), duplicate, io.BytesIO(b"bad zip"),
                     self.archive([("skip.png", b"html")]), self.archive([("skip.png", PNG + b"bad")])):
            with patch.object(download, "urlopen", return_value=data), redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit) as error:
                download.main(self.args + ["--limit", "1"])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(previous.read_bytes(), b"previous")

    def test_hf_cli_and_conflicts(self):
        with patch.object(download, "download") as fetch, redirect_stdout(io.StringIO()):
            download.main(self.args + ["--source", "hf", "--hf-repo", "Example/Faces", "--limit", "1"])
            fetch.assert_called_once_with(json.loads(self.lines[0]), "Example/Faces", self.out, False)
        for args in (["--source", "github", "--use-hub"], ["--source", "hf", "--github-release", "A/B"]):
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                download.main(self.args + args)

    def test_matching(self):
        self.assertTrue(download.matches(ROW, "East_Asian", "modern_editorial", "WAVES"))
        self.assertTrue(download.matches(ROW, hair="Brown"))
        self.assertFalse(download.matches(ROW, era="modern"))
        self.assertFalse(download.matches(ROW, heritage="asian"))
        self.assertFalse(download.matches(ROW, hair="blonde"))
        self.assertEqual(download.select_rows(self.lines, limit=0), [])
        with self.assertRaises(ValueError):
            download.select_rows(self.lines, limit=-1)

    def test_dry_run(self):
        manifest = self.root / "metadata.jsonl"
        manifest.write_text("".join(self.lines))
        output = self.root / "images"
        report = json.loads(cli("download.py", "--metadata", str(manifest), "--output", str(output),
                                "--heritage", "east_asian", "--era", "modern_editorial",
                                "--hair", "dark", "--limit", "1", "--dry-run", "--use-hub"))
        self.assertEqual(report["repo"], "VibeGenLab/OpenCastingFaces")
        self.assertEqual(report["files"], [ROW["hfFilePath"]])
        self.assertEqual(report["count"], 1)
        self.assertTrue(report["dryRun"])
        self.assertFalse(output.exists())

    def test_remote_metadata_dry_run(self):
        url = "https://example.invalid/metadata.jsonl"
        stream = io.BytesIO(self.lines[1].encode())
        with patch.object(download, "urlopen", return_value=stream) as fetch, redirect_stdout(io.StringIO()):
            download.main(["--metadata", url, "--dry-run"])
        fetch.assert_called_once_with(url, timeout=60)

    def test_download_preserves_original_bytes(self):
        with patch.object(download, "urlopen", return_value=io.BytesIO(PNG)) as fetch:
            download.download(ROW, "Example/Faces", self.root)
        fetch.assert_called_once_with("https://huggingface.co/datasets/Example/Faces/resolve/main/"
                                      + ROW["hfFilePath"], timeout=60)
        self.assertEqual((self.root / ROW["hfFilePath"]).read_bytes(), PNG)

    def test_hub(self):
        cache = self.root / "cached.png"
        cache.write_bytes(PNG)
        hub = Mock()
        hub.hf_hub_download.return_value = str(cache)
        with patch.dict(sys.modules, {"huggingface_hub": hub}):
            download.download(ROW, "Example/Faces", self.root, use_hub=True)
        hub.hf_hub_download.assert_called_once_with(repo_id="Example/Faces", repo_type="dataset",
                                                   filename=ROW["hfFilePath"])
        self.assertEqual((self.root / ROW["hfFilePath"]).read_bytes(), PNG)

    def test_checksum_failure_preserves_previous_file(self):
        target = self.root / "old.png"
        target.write_bytes(b"previous")
        for body in (PNG + b"changed", b"<html>"):
            with self.assertRaises(ValueError):
                download.verified_copy(io.BytesIO(body), target, ROW["sha256"])
            self.assertEqual(target.read_bytes(), b"previous")
            self.assertCountEqual(self.root.iterdir(), [target, self.manifest])

    def test_invalid_manifest(self):
        for patch_row in ({"sha256": None}, {"sha256": "z" * 64}, {"hfFilePath": "../a.png"},
                          {"hfFilePath": "a/../../b.png"}, {"hfFilePath": "/b.png"},
                          {"hfFilePath": "a.jpg"}, {"hfFilePath": "https://example.invalid/a.png"}):
            with self.assertRaisesRegex(ValueError, "line 1"):
                download.select_rows([json.dumps(dict(ROW, **patch_row))])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            download.select_rows(self.lines * 2)
        with self.assertRaisesRegex(ValueError, "sha256"):
            download.select_rows(['{"hfFilePath":"example.png"}'])

    def test_output_boundary(self):
        out = self.root / "out"
        out.mkdir()
        (out / "portraits").symlink_to(self.root, target_is_directory=True)
        with patch.object(download, "urlopen") as fetch, self.assertRaises(ValueError):
            download.download(ROW, "Example/Faces", out)
        fetch.assert_not_called()
        with patch.object(download, "urlopen") as fetch, self.assertRaises(ValueError):
            download.download_release([ROW], "https://example.invalid/a.zip", out)
        fetch.assert_not_called()

    def test_overview_output_rejects_symlink_destination(self):
        overview = ROW["lockCards"]["overview"]
        target = self.out / overview["hfFilePath"]
        target.parent.mkdir(parents=True)
        target.symlink_to(self.out / "another.jpg")
        with patch.object(download, "urlopen") as fetch, self.assertRaises(ValueError):
            download.download(overview, "Example/Faces", self.out)
        fetch.assert_not_called()
        self.assertTrue(target.is_symlink())


class WorkflowTests(unittest.TestCase):
    def check_graph(self, name, adapter):
        graph = json.loads((ROOT / "workflows" / name).read_text())
        self.assertEqual(graph["version"], .4)
        nodes = {node["id"]: node for node in graph["nodes"]}
        links = {link[0]: link for link in graph["links"]}
        self.assertEqual(len(nodes), len(graph["nodes"]))
        self.assertEqual(len(links), len(graph["links"]))
        self.assertEqual(max(nodes), graph["last_node_id"])
        self.assertEqual(max(links), graph["last_link_id"])
        for link, src, i, dst, j, kind in links.values():
            self.assertGreaterEqual(i, 0)
            self.assertGreaterEqual(j, 0)
            output, port = nodes[src]["outputs"][i], nodes[dst]["inputs"][j]
            self.assertIn(link, output["links"])
            self.assertEqual((port["link"], port["type"], output["type"]), (link, kind, kind))
            self.assertLess(nodes[src]["order"], nodes[dst]["order"])
        for node in nodes.values():
            for i, port in enumerate(node["inputs"]):
                if port["link"] is not None:
                    self.assertEqual(links[port["link"]][3:5], [node["id"], i])
            for i, port in enumerate(node["outputs"]):
                for link in port["links"] or []:
                    self.assertEqual(links[link][1:3], [node["id"], i])

        def source(node_type, port_name):
            node, = [n for n in nodes.values() if n["type"] == node_type]
            port, = [p for p in node["inputs"] if p["name"] == port_name]
            return nodes[links[port["link"]][1]]["type"]

        self.assertEqual(source(adapter, "image"), "LoadImage")
        self.assertEqual(source("KSampler", "model"), adapter)
        self.assertEqual(source("VAEDecode", "samples"), "KSampler")
        self.assertEqual(source("SaveImage", "images"), "VAEDecode")
        self.assertTrue(any("natural-light" in str(n["widgets_values"]) for n in nodes.values()))
        self.assertTrue(any(n["type"] == "LoadImage" and n["widgets_values"][0].endswith(".png")
                            for n in nodes.values()))
        self.assertEqual({link[1] for link in links.values()},
                         {i for i, n in nodes.items() if n["type"] != "SaveImage"})
        return source

    def test_flux_pulid(self):
        source = self.check_graph("comfyui-flux-pulid-lookbook.json", "ApplyPulidFlux")
        for port, loader in (("model", "UNETLoader"), ("pulid_flux", "PulidFluxModelLoader"),
                             ("eva_clip", "PulidFluxEvaClipLoader"),
                             ("face_analysis", "PulidFluxInsightFaceLoader")):
            self.assertEqual(source("ApplyPulidFlux", port), loader)
        self.assertEqual(source("KSampler", "positive"), "FluxGuidance")
        self.assertEqual(source("KSampler", "latent_image"), "EmptySD3LatentImage")

    def test_ipadapter(self):
        source = self.check_graph("comfyui-ipadapter-portrait.json", "IPAdapterFaceID")
        for port in ("model", "ipadapter"):
            self.assertEqual(source("IPAdapterFaceID", port), "IPAdapterUnifiedLoaderFaceID")
        self.assertEqual(source("IPAdapterUnifiedLoaderFaceID", "model"), "CheckpointLoaderSimple")
        self.assertEqual(source("KSampler", "latent_image"), "EmptyLatentImage")


class DistributionTests(unittest.TestCase):
    def test_preview_assets_and_budget(self):
        from PIL import Image
        self.assertLess((ROOT / "assets/preview-lock-cards.webp").stat().st_size, 600_000)
        for name, size in (("matrix", (1920, 1440)), ("pillars", (1280, 2168)), ("lock-cards", (2400, 1980))):
            with Image.open(ROOT / "assets" / f"preview-{name}.webp") as image:
                self.assertEqual((image.format, image.size), ("WEBP", size))
                self.assertFalse(image.getexif())
                self.assertNotIn("xmp", image.info)
                image.load()
        self.assertLess(sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file()), 15_000_000)
        self.assertFalse(list(ROOT.rglob("*.png")))
        self.assertFalse(list(ROOT.rglob("*.zip")))

    def test_clean_tree(self):
        # Assemble forbidden tokens so this test can scan its own source.
        tokens = ["/" + name + "/" for name in ("Users", "Volumes", "home", "private", "mnt")]
        tokens += ["." + name + "/" for name in ("private", "local-site", "release-site")]
        tokens += ["x" + "hs", "xiao" + "hongshu", chr(23567) + chr(32418) + chr(20070),
                   "plan-" + "evidence", "visage-" + "trail",
                   "127.0." + "0.1", "local" + "host", "sk" + "-proj-",
                   "github" + "_pat_", "-----begin " + "private key-----"]
        for path in ROOT.rglob("*"):
            self.assertFalse(path.is_symlink(), path)
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            data = str(path.relative_to(ROOT)).encode() + b"\n" + path.read_bytes()
            data = data.lower().replace(b"\\", b"/")
            for token in tokens:
                self.assertFalse(token.lower().encode() in data, f"{path.relative_to(ROOT)} contains {token}")

    def test_license_scope(self):
        self.assertIn("Copyright (c) 2026 VibeGenLab", (ROOT / "LICENSE").read_text())
        data = (ROOT / "LICENSE-DATA.md").read_text()
        self.assertIn("https://vibegenlab.com/en/", data)
        self.assertIn("https://creativecommons.org/licenses/by/4.0/", data)
