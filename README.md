# OpenCastingFaces

Curated, geometry-aligned synthetic female casting portraits, 22-view Texture-v3 Character Lock Cards, and identity-consistency evaluation tools by **[VibeGenLab](https://vibegenlab.com/en/)**.

![Texture-v3 3-Sheet Character Lock Cards](assets/preview-lock-cards.webp)

![Hero Comparison Matrix](assets/preview-matrix.webp)

`OpenCastingFaces` (`v2.1.0`) provides **160** permanent fictional adult female identities across 5 `heritageGroup` cohorts. All portraits depict synthetic characters and are tracked as versioned identities.

The release pairs 160 lossless `1024×1536` studio portraits with **480 Texture-v3 Character Lock Card sheets** (`3` sheets / `22` views per character) in raw and labeled formats, plus `160` overview JPEGs. The lock cards and overviews are unchanged from `v2.0.0`.

## What's New in v2.1.0

- **Portraits:** 130 of 160 portraits, covering the open-subset characters in the `N1401`–`N1900` cohort, were re-shot from `identityVersion: 1` to `2`. The remaining 30 v2 identities are retained from `v1.0.0`/`v2.0.0`, so all 160 identities are now v2. Permanent IDs and cohort distribution are unchanged.
- **Studio texture:** The portraits replace matte, airbrushed polish with an unretouched 85mm full-frame DSLR documentary studio-flash look: fine skin pores, subtle specular sheen, hydrated sheer lips, wispy flyaway hairs, and ribbed heavy-cotton crew-neck T-shirts against the same neutral `#d6dadf` backdrop.
- **Portrait QA:** All 160 lossless `1024×1536` PNGs pass strict five-dimension YuNet geometry alignment (`iodRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, and head roll); measured `|headRollDeg| <= 2.47°` against a `<= 2.5°` tolerance. All 130 re-shot portraits were checked against their character anchors with OpenCV SFace (median cosine similarity `0.8744`). The full audit of `12,720` portrait pairs found a maximum native-resolution SFace cosine similarity of `0.7680`.
- **Metadata:** Updated records use `identityVersion: 2`, `skinFinish: "natural_clear"`, `makeupTier: "refined_daily"` or `"classic_editorial"` (replacing `"classic_porcelain_editorial"`), and fresh `geometry` and `sha256` values.
- **Retained references:** All 480 Texture-v3 `FACE-01`, `BODY-01`, and `HAIR-01` sheets in raw and labeled formats and all 160 22-view overview JPEGs from `v2.0.0` remain unchanged and referenced in `metadata.jsonl`. `assets/preview-matrix.webp` and `assets/preview-pillars.webp` were regenerated from v2.1.0 portraits; `assets/preview-lock-cards.webp` is retained.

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
- **Backward Compatibility at v2.0.0**: The original `v1.0.0` portraits and all 15 top-level `metadata.jsonl` fields were retained. Earlier release assets remain available on GitHub Releases.

## Why This Dataset

Most public face datasets mix real-person likenesses with inconsistent crops, heavy shadows, and erratic head angles, and rarely provide standardized multi-angle, full-body, and hairstyle invariance references for the same subject. `OpenCastingFaces` provides a calibrated studio baseline:

- **100% Fictional Adult Identities**: Zero real individuals; licensed under CC BY 4.0 for commercial R&D and open evaluation.
- **5-Dimension Geometry Alignment (`v2.1.0` portraits)**: All 160 lossless `1024×1536` PNGs pass YuNet alignment for `iodRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, and roll. Measured `|headRollDeg| <= 2.47°`; tolerance is `<= 2.5°`.
- **Verified Identity & Surface QA**: All 130 re-shot portraits were checked against character anchors using SFace (median cosine similarity `0.8744`). Across all `12,720` portrait pairs, the maximum native-resolution SFace cosine similarity was `0.7680`. The unchanged `v2.0.0` lock cards retain their original QA results below.
- **Standardized Studio Baseline**: Neutral `#d6dadf` studio background and clean white crew-neck tee on portraits, plus fitted studio basics on `BODY-01`, so downstream identity encoders do not overfit on wardrobe or scene lighting.
- **Subset Composition (`160` Identities across 5 `heritageGroup` cohorts)**:
  - `64` East Asian editorial (`east_asian`)
  - `40` Slavic & Eastern European editorial (`slavic_eastern_europe`)
  - `24` 1970s–80s Italian / Mediterranean cinema (`italian_mediterranean`)
  - `24` 1970s–80s Classic Western / French cinema (`classic_70s_80s_western`)
  - `8` Eurasian mixed (`eurasian_mixed`)
  - Editorial makeup aesthetic without heavy freckles or modern over-filled synthetic look.
- **Versioned Identity Schema**: Every character maps to schema-validated fields in `metadata.jsonl` (`15` core portrait fields + `lockCards` record).

![Regional Pillars](assets/preview-pillars.webp)

## Dual-Hosting Architecture

To keep Git clones fast, lossless assets are hosted separately:

| Host | Contents | Size |
| :--- | :--- | :--- |
| **GitHub Repository (`joguray821/OpenCastingFaces`)** | Metadata, schema, WebP previews, scripts, workflows, and documentation | Lightweight clone |
| **GitHub Release `v2.1.0`** | `OpenCastingFaces-v2.1.0-portraits-160.zip` | `347 MB` (`363,933,022` bytes); SHA-256 `cc07f6ea00905fee871ed8e49cdc166c47dc28eec56d9755b9986ff19396b513` |
| **GitHub Release `v2.0.0`** | `OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip`, `OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip`, `OpenCastingFaces-v2.0.0-overviews-160.zip` | `1.07 GB`, `1.01 GB`, `96 MB`, respectively |
| **Hugging Face (`VibeGenLab/OpenCastingFaces`)** | Portraits, lock cards, and overviews (`--source hf`) | Full dataset |

`scripts/download.py` fetches the v2.1.0 portraits and unchanged v2.0.0 reference archives from their respective GitHub Releases, or assets directly from Hugging Face with `--source hf`. The prior `v1.0.0` and `v2.0.0` archives remain available on GitHub Releases for reproducibility.

## Repository Contents

- `metadata.jsonl` — Schema-validated per-character records (`schema/metadata.schema.json`).
- `scripts/download.py` — CLI utility to download and SHA-256 verify `v2.1.0` portraits, raw lock sheets, labeled lock sheets, or 22-view overviews from GitHub Releases (default `--source github`) or Hugging Face (`--source hf`), with filtering by heritage, era, or hair attributes.
- `scripts/align_casting.py` — Standalone YuNet-based framing alignment tool enforcing the 5-dimension casting baseline on custom reference portraits.
- `scripts/eval_identity_sface.py` — SFace-based benchmark script for measuring same-person identity consistency across generated lookbooks.
- `workflows/comfyui-flux-pulid-lookbook.json` — **FLUX + PuLID** consistent-face natural-light lookbook workflow.
- `workflows/comfyui-ipadapter-portrait.json` — **SDXL + IP-Adapter FaceID Plus V2** consistent-face portrait workflow.

## Quickstart

### 1. Clone the Repo & Download Assets (`v2.1.0`)

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces

python scripts/download.py                                # portraits (default, v2.1.0)
python scripts/download.py --assets lock-cards-raw        # 480 text-free PNG lock sheets
python scripts/download.py --assets lock-cards-labeled    # 480 labeled PNG lock sheets
python scripts/download.py --assets overviews             # 160 22-view overview JPEGs
python scripts/download.py --assets all                   # full v2.1.0 bundle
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
  "skinFinish": "natural_clear",
  "makeupTier": "refined_daily",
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
