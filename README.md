# OpenCastingFaces

Curated, geometry-aligned synthetic female casting portraits, 22-view Texture-v3 Character Lock Cards, and identity-consistency evaluation tools by **[VibeGenLab](https://vibegenlab.com/en/)**.


[![Release](https://img.shields.io/github/v/release/joguray821/OpenCastingFaces?label=release&color=7c5cff)](https://github.com/joguray821/OpenCastingFaces/releases)
[![Dataset](https://img.shields.io/badge/identities-160%20%C2%B7%20480%20lock%20cards-blue)](https://github.com/joguray821/OpenCastingFaces/releases)
[![QA](https://img.shields.io/badge/YuNet%2BSFace%20QA-480%2F480%20PASS-green)](#whats-new-in-v200)
[![License](https://img.shields.io/github/license/joguray821/OpenCastingFaces?color=orange)](LICENSE)

**⬇ [Download v2.0.0 from Releases](https://github.com/joguray821/OpenCastingFaces/releases)** — 160 identities · 480 Texture-v3 lock-card sheets · 100% synthetic, no real people.

![Texture-v3 3-Sheet Character Lock Cards](assets/preview-lock-cards.webp)

![Hero Comparison Matrix](assets/preview-matrix.webp)

`OpenCastingFaces` (`v2.0.0`) provides **160** permanent fictional adult female identities (`130` v1 + `30` v2 upgraded identities) across 5 `heritageGroup` cohorts. Every subject is 100% synthetic—zero real people, zero portrait-rights or GDPR ambiguity—and is treated as a versioned virtual character rather than an unlabeled face image.

In `v2.0.0`, all 160 original lossless `1024×1536` neutral-gray studio portraits from `v1.0.0` are preserved unchanged and paired with **480 full Texture-v3 Character Lock Card sheets** (`3` sheets / `22` views per character) in both text-free raw training and editorial labeled formats, plus `160` 22-view JPEG overview contact sheets.

## What's New in v2.0.0

- **3-Sheet Character Lock Cards (22 views per character)**:
  - **`FACE-01` (8-angle head turnaround)**: Front, 3/4 left/right, profile left/right, slight up/down, and expression reference — `160/160` PASS, median SFace cosine similarity `0.8648` (range `0.7317–0.9344`).
  - **`BODY-01` (6-view full-body proportion turnaround)**: Fitted studio basics with standardized ~7.5-head athletic-slender `170cm` editorial proportions — `160/160` PASS, median SFace cosine similarity `0.7905`.
  - **`HAIR-01` (8-hairstyle identity matrix)**: Facial invariance benchmark across 8 studio hairstyles — `160/160` PASS, median SFace cosine similarity `0.8285`.
- **Dual Formats for Training & Art Direction**:
  - **480 Text-Free Raw Sheets** (`1536×1024` lossless PNG): Clean multi-panel grids without text overlays, suited for LoRA, IP-Adapter, PuLID, Kontekst, and multi-view training.
  - **480 Editorial Labeled Sheets** (lossless PNG with panel header & angle-label framing: `1554×1186` for `FACE-01` & `HAIR-01`, `1536×1132` for `BODY-01`): Panel headers and angle labels included for art direction, casting bibles, and human inspection.
  - **160 Overview Sheets**: 22-view JPEG contact sheets combining `FACE-01`, `BODY-01`, and `HAIR-01` per character.
- **Unified Texture-v3 QA**: All `480` sheets (`100%`) pass automated YuNet + SFace identity consistency verification and full visual audit on the Texture-v3 studio photography standard (natural skin micro-texture, studio lighting, zero plastic smoothing).
- **Backward Compatibility**: All `160` original `v1.0.0` studio portraits and all 15 top-level `metadata.jsonl` fields remain intact (`v1.0.0` release assets remain available on GitHub Releases).

## Why This Dataset

Most public face datasets mix real-person likenesses with inconsistent crops, heavy shadows, and erratic head angles, and rarely provide standardized multi-angle, full-body, and hairstyle invariance references for the same subject. `OpenCastingFaces` provides a calibrated studio baseline:

- **100% Fictional Adult Identities**: Zero real individuals; licensed under CC BY 4.0 for commercial R&D and open evaluation.
- **5-Dimension Geometry Alignment (`v1.0` Studio Portraits)**: All `160` lossless `1024×1536` portraits are filtered and aligned against strict framing tolerances (measured `|headRollDeg| <= 2.14°`):
  - Inter-ocular distance ratio
  - Eye-line vertical height
  - Face height ratio
  - Face aspect ratio
  - Roll angle `<= 3°`
- **Verified Identity & Surface QA**:
  - Portraits: `spotScore = 0` across all `160` portraits; max pairwise SFace cosine similarity `0.6938` across all `12,720` pairs (distinct subjects).
  - Character Lock Cards: `480/480` (`100%`) pass YuNet + SFace identity verification and Texture-v3 visual audit.
- **Standardized Studio Baseline**: Neutral `#d6dadf` studio background and clean white crew-neck tee on portraits, plus fitted studio basics on `BODY-01`, so downstream identity encoders do not overfit on wardrobe or scene lighting.
- **Subset Composition (`160` Identities across 5 `heritageGroup` cohorts)**:
  - `64` East Asian editorial (`east_asian`)
  - `40` Slavic / Eastern European porcelain glamour (`slavic_eastern_europe`)
  - `24` 1970s–80s Italian / Mediterranean cinema (`italian_mediterranean`)
  - `24` 1970s–80s Classic Western / French cinema (`classic_70s_80s_western`)
  - `8` Eurasian mixed (`eurasian_mixed`)
  - Editorial makeup aesthetic without heavy freckles or modern over-filled synthetic look.
- **Versioned Identity Schema**: Every character maps to schema-validated fields in `metadata.jsonl` (`15` core portrait fields + `lockCards` record).

![Regional Pillars](assets/preview-pillars.webp)

## Dual-Hosting Architecture

To keep Git clones fast while preserving lossless originals across all `v2.0.0` assets:

| Host | Contents | Size |
| :--- | :--- | :--- |
| **GitHub Repository (`joguray821/OpenCastingFaces`)** | `metadata.jsonl`, `schema/metadata.schema.json`, compact WebP previews, Python alignment/evaluation/download toolkit (`scripts/`), ComfyUI workflow JSONs, and docs | Lightweight clone |
| **GitHub Releases (`v2.0.0`)** | `OpenCastingFaces-v2.0.0-portraits-160.zip` (`298 MB`), `OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip` (`1.07 GB`), `OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip` (`1.01 GB`), `OpenCastingFaces-v2.0.0-overviews-160.zip` (`96 MB`), and `SHA256SUMS.txt` (`v1.0.0` archive also retained) | 4 archives + checksums |
| **Hugging Face Mirror (`VibeGenLab/OpenCastingFaces`)** | Mirror of all lossless `v2.0.0` portraits, Character Lock Cards, and overview sheets + interactive Dataset Viewer (`--source hf`) | Full v2.0.0 dataset |

## Repository Contents

- `metadata.jsonl` — Schema-validated per-character records (`schema/metadata.schema.json`).
- `scripts/download.py` — CLI utility to download and SHA-256 verify `v2.0.0` portraits, raw lock sheets, labeled lock sheets, or 22-view overviews from GitHub Releases (default `--source github`) or Hugging Face (`--source hf`), with filtering by heritage, era, or hair attributes.
- `scripts/align_casting.py` — Standalone YuNet-based framing alignment tool enforcing the 5-dimension casting baseline on custom reference portraits.
- `scripts/eval_identity_sface.py` — SFace-based benchmark script for measuring same-person identity consistency across generated lookbooks.
- `workflows/comfyui-flux-pulid-lookbook.json` — **FLUX + PuLID** consistent-face natural-light lookbook workflow.
- `workflows/comfyui-ipadapter-portrait.json` — **SDXL + IP-Adapter FaceID Plus V2** consistent-face portrait workflow.

## Quickstart

### 1. Clone the Repo & Download Assets (`v2.0.0`)

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces

python scripts/download.py                                # portraits (default, v2.0.0)
python scripts/download.py --assets lock-cards-raw        # 480 text-free PNG lock sheets
python scripts/download.py --assets lock-cards-labeled    # 480 labeled PNG lock sheets
python scripts/download.py --assets overviews             # 160 22-view overview JPEGs
python scripts/download.py --assets all                   # full v2.0.0 bundle
python scripts/download.py --source hf --assets lock-cards-raw --heritage east_asian --limit 10
```

### 2. Python API (`datasets`)

```python
from datasets import load_dataset

ds = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
sample = ds[0]

print(sample["id"], sample["identityVersion"], sample["heritageGroup"])
print(sample["geometry"], sample["lockCards"]["standard"])
sample["image"].save(f"{sample['id']}.png")
```

### 3. Alignment & Identity Consistency Toolkit

```bash
# Align custom reference portraits to the 5-dimension casting geometry via YuNet
python scripts/align_casting.py --help

# Benchmark same-person cosine similarity across generated outputs via SFace
python scripts/eval_identity_sface.py --help
```

### 4. ComfyUI Workflows

Import either workflow JSON directly into ComfyUI using any portrait or Character Lock Card from the dataset as a locked reference:

- `workflows/comfyui-flux-pulid-lookbook.json` — **FLUX + PuLID** consistent-face natural-light lookbook workflow
- `workflows/comfyui-ipadapter-portrait.json` — **SDXL + IP-Adapter FaceID Plus V2** consistent-face portrait workflow

## Metadata Schema (`metadata.jsonl`)

Each line in `metadata.jsonl` is validated against `schema/metadata.schema.json`. It preserves all 15 `v1.0` top-level fields and adds `lockCards` for `v2.0.0` sheets (illustrative example values shown below):

```json
{
  "id": "example-character-001",
  "identityVersion": 2,
  "heritageGroup": "east_asian",
  "ethnicityRegion": "east_asian_editorial",
  "eraAesthetic": "contemporary_studio",
  "skinFinish": "natural_satin",
  "makeupTier": "editorial_minimal",
  "hairColor": "espresso_black",
  "hairStyle": "sleek_low_bun",
  "eyeColor": "dark_brown",
  "archetype": "refined_editorial",
  "geometry": {
    "iodRatio": 0.145,
    "eyeXRatio": 0.5,
    "eyeYRatio": 0.36,
    "faceHRatio": 0.34,
    "bboxAspectWH": 0.78,
    "headRollDeg": 0.4
  },
  "license": "CC-BY-4.0",
  "hfFilePath": "portraits/example-character-001.png",
  "sha256": "0000000000000000000000000000000000000000000000000000000000000000",
  "lockCards": {
    "standard": "texture-v3",
    "overview": {
      "hfFilePath": "overviews/example-character-001.jpg",
      "sha256": "0000000000000000000000000000000000000000000000000000000000000000"
    },
    "sheets": {
      "face01": {
        "rawPath": "lock-cards/raw/example-character-001_FACE-01.png",
        "rawSha256": "0000000000000000000000000000000000000000000000000000000000000000",
        "cardPath": "lock-cards/labeled/example-character-001_FACE-01.png",
        "cardSha256": "0000000000000000000000000000000000000000000000000000000000000000",
        "width": 1536,
        "height": 1024,
        "sfaceMain": 0.8648,
        "sfaceMin": 0.7317,
        "status": "PASS"
      },
      "body01": {
        "rawPath": "lock-cards/raw/example-character-001_BODY-01.png",
        "rawSha256": "0000000000000000000000000000000000000000000000000000000000000000",
        "cardPath": "lock-cards/labeled/example-character-001_BODY-01.png",
        "cardSha256": "0000000000000000000000000000000000000000000000000000000000000000",
        "width": 1536,
        "height": 1024,
        "sfaceMain": 0.7905,
        "sfaceMin": 0.7200,
        "status": "PASS"
      },
      "hair01": {
        "rawPath": "lock-cards/raw/example-character-001_HAIR-01.png",
        "rawSha256": "0000000000000000000000000000000000000000000000000000000000000000",
        "cardPath": "lock-cards/labeled/example-character-001_HAIR-01.png",
        "cardSha256": "0000000000000000000000000000000000000000000000000000000000000000",
        "width": 1536,
        "height": 1024,
        "sfaceMain": 0.8285,
        "sfaceMin": 0.7400,
        "status": "PASS"
      }
    }
  }
}
```

| Field | Type / Format | Description |
| :--- | :--- | :--- |
| `id` | `string` | Permanent character identifier (`^[A-Za-z0-9][A-Za-z0-9_-]*$`). |
| `identityVersion` | `integer >= 1` | Revision number tracking identity updates without breaking backward compatibility. |
| `heritageGroup` | `enum` | One of `east_asian`, `slavic_eastern_europe`, `italian_mediterranean`, `classic_70s_80s_western`, `eurasian_mixed`. |
| `ethnicityRegion` | `tag` | Specific regional descriptor tag. |
| `eraAesthetic` | `tag` | Era and cinematic styling classification. |
| `skinFinish` | `tag` | Skin texture and finish descriptor. |
| `makeupTier` | `tag` | Editorial makeup level. |
| `hairColor` | `tag` | Hair color tag. |
| `hairStyle` | `tag` | Hair styling tag. |
| `eyeColor` | `tag` | Eye color tag. |
| `archetype` | `tag` | Visual casting archetype tag. |
| `geometry` | `object` | Required 5-dimension alignment metrics: `iodRatio`, `eyeXRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, `headRollDeg`. |
| `license` | `"CC-BY-4.0"` | Fixed dataset license identifier. |
| `hfFilePath` | `string` | Relative `.png` path of the studio portrait inside the release archive and Hugging Face mirror. |
| `sha256` | `64-char hex` | SHA-256 checksum of the lossless portrait PNG (`^[a-fA-F0-9]{64}$`). |
| `lockCards` | `object` | Texture-v3 3-sheet Character Lock Card manifest: `standard` (`"texture-v3"`), `overview` (`hfFilePath`, `sha256`), and `sheets` (`face01`, `body01`, `hair01`, each containing `rawPath`, `rawSha256`, `cardPath`, `cardSha256`, `width`, `height`, `sfaceMain`, `sfaceMin`, `status`). |

## Full Platform

Need the full virtual casting archive? Browse **[VibeGenLab](https://vibegenlab.com/en/)** online to inspect **1,500 active fictional characters**, **4,500 natural-light lookbooks**, and **4,500 Texture-v3 Character Lock Cards** (3 sheets per character), along with optional studio workflows.

## Ethical & Synthetic Use Policy

All subjects in `OpenCastingFaces` are **100% fictional synthetic adult portraits and character sheets** unrelated to any real individual. By downloading or using this dataset and toolkit, you agree NOT to use any asset for:

- Impersonation of real individuals or deceptive identity creation
- Non-consensual deepfakes or synthetic likeness abuse
- Illegal, harassing, defamatory, or otherwise harmful content

## License

`OpenCastingFaces` uses a dual license separating code from dataset assets:

- **Code, Scripts, and ComfyUI Workflows**: [MIT License](LICENSE)
- **Portrait Images, Character Lock Cards & `metadata.jsonl`**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — attribution required with a link back to [joguray821/OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) and **[https://vibegenlab.com/en/](https://vibegenlab.com/en/)**.
