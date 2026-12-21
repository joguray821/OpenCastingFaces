---
license: cc-by-4.0
task_categories:
  - image-to-image
  - text-to-image
tags:
  - synthetic-faces
  - consistent-character
  - portrait-reference
  - character-sheet
  - turnaround
  - comfyui
  - flux
  - lookbook
pretty_name: OpenCastingFaces (VibeGenLab Open Subset)
---

# OpenCastingFaces (VibeGenLab Open Subset)

`OpenCastingFaces` (`v2.1.0`) is a dataset of **160** permanent fictional adult female identities released by **[VibeGenLab](https://vibegenlab.com/en/)**. The synthetic portraits and reference sheets support consistent-character workflows.

## What's New in v2.1.0

- **Portraits:** 130 of 160 portraits, covering the open-subset characters in the `N1401`–`N1900` cohort, were re-shot from `identityVersion: 1` to `2`. The remaining 30 v2 identities are retained from `v1.0.0`/`v2.0.0`, so all 160 identities are now v2. Permanent IDs and cohort distribution are unchanged.
- **Studio texture:** The portraits replace matte, airbrushed polish with an unretouched 85mm full-frame DSLR documentary studio-flash look: fine skin pores, subtle specular sheen, hydrated sheer lips, wispy flyaway hairs, and ribbed heavy-cotton crew-neck T-shirts against the same neutral `#d6dadf` backdrop.
- **Portrait QA:** All 160 lossless `1024×1536` PNGs pass strict five-dimension YuNet geometry alignment (`iodRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, and head roll); measured `|headRollDeg| <= 2.47°` against a `<= 2.5°` tolerance. All 130 re-shot portraits were checked against their character anchors with OpenCV SFace (median cosine similarity `0.8744`). The full audit of `12,720` portrait pairs found a maximum native-resolution SFace cosine similarity of `0.7680`.
- **Metadata:** Updated records use `identityVersion: 2`, `skinFinish: "natural_clear"`, `makeupTier: "refined_daily"` or `"classic_editorial"` (replacing `"classic_porcelain_editorial"`), and fresh `geometry` and `sha256` values.
- **Retained references:** All 480 Texture-v3 `FACE-01`, `BODY-01`, and `HAIR-01` sheets in raw and labeled formats and all 160 22-view overview JPEGs from `v2.0.0` remain unchanged and referenced in `metadata.jsonl`. `assets/preview-matrix.webp` and `assets/preview-pillars.webp` were regenerated from v2.1.0 portraits; `assets/preview-lock-cards.webp` is retained.

## Dataset Highlights

- **Studio Portraits (`v2.1.0`)**: 160 lossless `1024×1536` PNGs against a neutral `#d6dadf` backdrop. All pass five-dimension YuNet alignment, with measured `|headRollDeg| <= 2.47°` and tolerance `<= 2.5°`. The 130 re-shot portraits have a median anchor SFace cosine similarity of `0.8744`; the maximum native-resolution similarity across `12,720` pairs is `0.7680`.
- **New Texture-v3 3-Sheet Character Lock Cards (`v2.0.0`, 22 views per character)**:
  - **`FACE-01` (8-angle head turnaround)**: Front, 3/4 left/right, profile left/right, slight up/down, and expression reference — `160/160` PASS, median SFace cosine similarity `0.8648` (range `0.7317–0.9344`).
  - **`BODY-01` (6-view full-body proportion turnaround)**: Fitted studio basics with standardized ~7.5-head athletic-slender `170cm` editorial proportions — `160/160` PASS, median SFace cosine similarity `0.7905`.
  - **`HAIR-01` (8-hairstyle identity matrix)**: Facial invariance test across 8 studio hairstyles — `160/160` PASS, median SFace cosine similarity `0.8285`.
  - **100% QA Pass Rate**: All `480` sheets pass automated YuNet + SFace identity consistency verification and full visual audit on the Texture-v3 studio photography standard (natural skin micro-texture, studio lighting, zero plastic smoothing).
- **Release Archives**:
  - GitHub Release `v2.1.0`: `OpenCastingFaces-v2.1.0-portraits-160.zip`, `347 MB` (`363,933,022` bytes), SHA-256 `cc07f6ea00905fee871ed8e49cdc166c47dc28eec56d9755b9986ff19396b513`.
  - GitHub Release `v2.0.0`: unchanged `OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip` (`1.07 GB`), `OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip` (`1.01 GB`), and `OpenCastingFaces-v2.0.0-overviews-160.zip` (`96 MB`).
  - `scripts/download.py` fetches each archive from its respective GitHub Release, or assets directly from Hugging Face via `--source hf`. Prior `v1.0.0` and `v2.0.0` archives remain available on GitHub Releases for reproducibility.
- **Zero Real-Person Likeness**: 100% synthetic adult identities with zero portrait-rights or GDPR ambiguity.
- **Subset Composition (`160` Identities across 5 `heritageGroup` cohorts)**:
  - `64` East Asian editorial (`east_asian`)
  - `40` Slavic & Eastern European editorial (`slavic_eastern_europe`)
  - `24` 1970s–80s Italian / Mediterranean cinema (`italian_mediterranean`)
  - `24` 1970s–80s Classic Western / French cinema (`classic_70s_80s_western`)
  - `8` Eurasian mixed (`eurasian_mixed`)
  - Editorial makeup aesthetic without heavy freckles or modern over-filled synthetic look.
- **Permanent Versioned Identities**: Every record uses schema-validated fields in `metadata.jsonl` (all `15` v1.0 top-level fields plus the `lockCards` object).

## Companion GitHub Toolkit (`joguray821/OpenCastingFaces`)

The companion GitHub repository ([`https://github.com/joguray821/OpenCastingFaces`](https://github.com/joguray821/OpenCastingFaces)) provides a lightweight clone containing:

- `metadata.jsonl`, `schema/metadata.schema.json`, and compact WebP previews (`preview-lock-cards.webp`, `preview-matrix.webp`, `preview-pillars.webp`)
- `scripts/download.py` CLI to download and SHA-256 verify `v2.1.0` portraits, raw lock sheets, labeled lock sheets, or overview JPEGs from GitHub Releases (default `--source github`) or Hugging Face (`--source hf`), with heritage, era, and hair filtering
- `scripts/align_casting.py` for YuNet-based 5-dimension framing alignment on custom inputs
- `scripts/eval_identity_sface.py` for SFace-based same-person consistency benchmarking
- `workflows/comfyui-flux-pulid-lookbook.json`: **FLUX + PuLID** consistent-face natural-light lookbook workflow
- `workflows/comfyui-ipadapter-portrait.json`: **SDXL + IP-Adapter FaceID Plus V2** consistent-face portrait workflow

## Dataset Structure

Each entry in `metadata.jsonl` preserves all 15 `v1.0` top-level fields and adds `lockCards` (`schema/metadata.schema.json`):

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
| `geometry` | `object` | Required 5-dimension alignment metrics: `iodRatio`, `eyeXRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, `headRollDeg`. |
| `license` | `"CC-BY-4.0"` | Fixed dataset license identifier. |
| `hfFilePath` | `string` | Relative `.png` path of the studio portrait inside the release archive and Hugging Face mirror. |
| `sha256` | `64-char hex` | SHA-256 checksum of the lossless portrait PNG (`^[a-fA-F0-9]{64}$`). |
| `lockCards` | `object` | Texture-v3 3-sheet Character Lock Card manifest: `standard` (`"texture-v3"`), `overview` (`hfFilePath`, `sha256`), and `sheets` (`face01`, `body01`, `hair01` with `rawPath`, `rawSha256`, `cardPath`, `cardSha256`, `width`, `height`, `sfaceMain`, `sfaceMin`, `status`). |

## Quickstart

### CLI (GitHub Releases `v2.1.0` portraits by default, or Hugging Face mirror)

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces

python scripts/download.py                                # portraits (default, v2.1.0)
python scripts/download.py --assets lock-cards-raw        # 480 text-free PNG lock sheets
python scripts/download.py --assets lock-cards-labeled    # 480 labeled PNG lock sheets
python scripts/download.py --assets overviews             # 160 22-view overview JPEGs
python scripts/download.py --assets all                   # full v2.1.0 bundle
python scripts/download.py --source hf --assets lock-cards-raw --heritage east_asian --limit 10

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
print(item["geometry"], item["lockCards"]["standard"])
item["image"].save(f"{item['id']}.png")
```

## Full Platform

Browse **[VibeGenLab](https://vibegenlab.com/en/)** online to inspect the full archive of **1,500 active fictional characters**, **4,500 natural-light lookbooks**, and **4,500 Texture-v3 Character Lock Cards** (3 sheets per character), along with optional studio workflows.

## Ethical & Synthetic Use Policy

All portraits and Character Lock Cards in `OpenCastingFaces` depict **100% fictional synthetic adult identities** and do not represent any real person. Use of this dataset for impersonation, non-consensual deepfakes, deceptive identity creation, or any illegal or harmful purpose is strictly prohibited.

## Licensing & Attribution

- **Portrait Images, Character Lock Cards & Metadata (`metadata.jsonl`)**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution is required with a link back to [joguray821/OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) and **[https://vibegenlab.com/en/](https://vibegenlab.com/en/)**.
- **Companion Scripts & ComfyUI Workflows (GitHub repo)**: MIT License.
