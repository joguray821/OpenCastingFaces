---
license: cc-by-4.0
task_categories:
  - image-to-image
  - text-to-image
tags:
  - synthetic-faces
  - consistent-character
  - portrait-reference
  - comfyui
  - flux
  - lookbook
pretty_name: OpenCastingFaces (VibeGenLab Open Subset)
---

# OpenCastingFaces (VibeGenLab Open Subset)

`OpenCastingFaces` (`v1.0.0`) is an open-source dataset of **160** curated, geometry-aligned `1024×1536` lossless PNG studio portraits (`130` v1 + `30` v2 upgraded identities) released by **[VibeGenLab](https://vibegenlab.com/en/)**.

Every subject is a 100% fictional synthetic adult female identity—unrelated to any real person—designed as a clean, standardized facial reference for consistent-character generation (`FLUX + PuLID`, `IP-Adapter`, `InstantID`, and lookbook workflows).

## Dataset Highlights

- **Lossless Studio Originals**: `1024×1536` PNGs hosted on GitHub Releases (`v1.0.0`, `OpenCastingFaces-v1.0.0-pngs.zip`, ~298 MB) and mirrored on Hugging Face (`VibeGenLab/OpenCastingFaces`) with Dataset Viewer support.
- **Zero Real-Person Likeness**: 100% synthetic adult identities with zero portrait-rights or GDPR ambiguity.
- **Strict 5-Dimension Geometry Alignment**:
  - Inter-ocular distance ratio
  - Eye-line vertical height
  - Face height ratio
  - Face aspect ratio
  - Roll angle `<= 3°` (measured `|headRollDeg| <= 2.14°` across all 160 portraits)
  - Uniform `#d6dadf` neutral-gray studio background and clean white crew-neck tee.
- **Verified Quality (`v1.0.0`)**:
  - `spotScore = 0` across all 160 portraits
  - Max pairwise SFace cosine similarity `0.6938` across all `12,720` pairs
- **Subset Composition (`160` Portraits across 5 `heritageGroup` cohorts)**:
  - `64` East Asian editorial (`east_asian`)
  - `40` Slavic / Eastern European porcelain glamour (`slavic_eastern_europe`)
  - `24` 1970s–80s Italian / Mediterranean cinema (`italian_mediterranean`)
  - `24` 1970s–80s Classic Western / French cinema (`classic_70s_80s_western`)
  - `8` Eurasian mixed (`eurasian_mixed`)
  - Editorial makeup aesthetic without heavy freckles or modern over-filled synthetic look.
- **Permanent Versioned Identities**: Every record uses flat, schema-validated fields (`id`, `identityVersion`, `heritageGroup`, `ethnicityRegion`, `eraAesthetic`, `skinFinish`, `makeupTier`, `hairColor`, `hairStyle`, `eyeColor`, `archetype`, `geometry`, `license`, `hfFilePath`, `sha256`) in `metadata.jsonl`.

## Companion GitHub Toolkit (`joguray821/OpenCastingFaces`, `< 30 MB`)

The companion GitHub repository ([`https://github.com/joguray821/OpenCastingFaces`](https://github.com/joguray821/OpenCastingFaces)) provides a lightweight `< 30 MB` clone containing:

- `metadata.jsonl` and compact WebP contact-sheet previews
- `scripts/download.py` CLI to download and SHA-256 verify lossless PNGs from GitHub Releases (default `--source github`) or the Hugging Face mirror (`--source hf`), with heritage, era, and hair filtering
- `scripts/align_casting.py` for YuNet-based 5-dimension framing alignment on custom inputs
- `scripts/eval_identity_sface.py` for SFace-based same-person consistency benchmarking
- `workflows/comfyui-flux-pulid-lookbook.json`: **FLUX + PuLID** consistent-face natural-light lookbook workflow
- `workflows/comfyui-ipadapter-portrait.json`: **SDXL + IP-Adapter FaceID Plus V2** consistent-face portrait workflow

## Dataset Structure

Each entry pairs a `1024×1536` PNG portrait with 15 required flat metadata fields (`schema/metadata.schema.json`):

| Field | Type / Format | Description |
| :--- | :--- | :--- |
| `id` | `string` | Permanent character identifier (`^[A-Za-z0-9][A-Za-z0-9_-]*$`). |
| `identityVersion` | `integer >= 1` | Revision number tracking identity updates across versions. |
| `heritageGroup` | `enum` | One of `east_asian`, `slavic_eastern_europe`, `italian_mediterranean`, `classic_70s_80s_western`, `eurasian_mixed`. |
| `ethnicityRegion` | `tag` | Specific regional descriptor tag. |
| `eraAesthetic` | `tag` | Era and cinematic styling classification. |
| `skinFinish` | `tag` | Skin texture and finish descriptor. |
| `makeupTier` | `tag` | Editorial makeup level. |
| `hairColor` | `tag` | Hair color tag. |
| `hairStyle` | `tag` | Hair styling tag. |
| `eyeColor` | `tag` | Eye color tag. |
| `archetype` | `tag` | Visual casting archetype tag. |
| `geometry` | `object` | Required alignment metrics: `iodRatio`, `eyeXRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, `headRollDeg`. |
| `license` | `"CC-BY-4.0"` | Fixed dataset license identifier. |
| `hfFilePath` | `string` | Relative `.png` path inside the release archive and Hugging Face dataset mirror. |
| `sha256` | `64-char hex` | Required SHA-256 checksum of the lossless PNG file (`^[a-fA-F0-9]{64}$`). |

## Quickstart

### CLI (GitHub Releases `v1.0.0` default, or Hugging Face mirror)

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces

# Download & SHA-256 verify all 160 lossless PNGs from GitHub Releases
python scripts/download.py

# Or download via the Hugging Face mirror
python scripts/download.py --source hf

# Align custom references & benchmark same-person identity consistency
python scripts/align_casting.py --help
python scripts/eval_identity_sface.py --help
```

### Python (`datasets` Hugging Face mirror)

```python
from datasets import load_dataset

dataset = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
item = dataset[0]

print(item["id"], item["identityVersion"], item["heritageGroup"])
print(item["geometry"], item["sha256"])
item["image"].save(f"{item['id']}.png")
```

## Full Platform

Need the full 1,500-character virtual casting archive (1,500 active fictional models with 4,500+ natural-light lookbooks) or 1-click consistent-face generation in your browser without a GPU? Try **[VibeGenLab](https://vibegenlab.com/en/)** (1 free daily try without login, +3 daily runs with minimal Google `openid` sign-in).

## Ethical & Synthetic Use Policy

All portraits in `OpenCastingFaces` depict **100% fictional synthetic adult identities** and do not represent any real person. Use of this dataset for impersonation, non-consensual deepfakes, deceptive identity creation, or any illegal or harmful purpose is strictly prohibited.

## Licensing & Attribution

- **Portrait Images & Metadata (`metadata.jsonl`)**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution is required with a link back to [joguray821/OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) and **[https://vibegenlab.com/en/](https://vibegenlab.com/en/)**.
- **Companion Scripts & ComfyUI Workflows (GitHub repo)**: MIT License.
