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

# OpenCastingFaces

Synthetic female casting portraits in a real-camera studio style, 22-view Character Lock Cards, and identity evaluation tools for Asian-first and global consistent-character workflows. Released by [VibeGenLab](https://vibegenlab.com/en/).

![OpenCastingFaces photorealistic casting matrix](https://raw.githubusercontent.com/joguray821/OpenCastingFaces/main/assets/preview-matrix.webp)

## At a Glance

| | Dataset v2.1.0 |
| :--- | :--- |
| Portraits | 160 fictional adult female identities; lossless 1024×1536 PNGs |
| Lock cards | 480 raw and 480 labeled Texture-v3 sheets; 22 views per character |
| Overviews | 160 JPEG contact sheets |
| Version | 160/160 `identityVersion: 2`: 130 re-shot and 30 retained v2 identities |
| Toolkit | YuNet alignment, SFace identity evaluation, and ComfyUI workflows in the [GitHub repository](https://github.com/joguray821/OpenCastingFaces) |

Portraits use an 85mm DSLR documentary studio-flash style, a neutral `#d6dadf` backdrop, and a ribbed heavy-cotton white crew-neck T-shirt. The v2.0.0 lock cards and overviews remain unchanged.

## Quickstart

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces
python scripts/download.py --source hf --heritage east_asian
```

Use `--assets lock-cards-raw`, `--assets lock-cards-labeled`, `--assets overviews`, or `--assets all` to select other assets. The default GitHub source downloads each full archive before extracting the selected files; `--source hf` fetches selected files individually. Files are verified against their metadata SHA-256. Filters include `--heritage`, `--era`, `--hair`, and `--limit`.

```python
from datasets import load_dataset

dataset = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
item = dataset[0]
print(item["id"], item["identityVersion"], item["heritageGroup"])
print(item["geometry"], item["lockCards"]["standard"])
item["image"].save(f"{item['id']}.png")
```

## Character Lock Cards (22 Views / Character)

![Character Lock Cards for N0601, N0652, and N1013](https://raw.githubusercontent.com/joguray821/OpenCastingFaces/main/assets/preview-lock-cards.webp)

| `FACE-01` | `BODY-01` | `HAIR-01` |
| :--- | :--- | :--- |
| 8 head views | 6 full-body views; ~7.5-head proportions, 170 cm | 8 hairstyles |

The v2.0.0 references include 480 text-free raw PNGs (`1536×1024`), 480 labeled PNGs (`1554×1186` for face and hair; `1536×1132` for body), and 160 overview JPEGs. Labeled sheets include panel headers and angle labels.

## Casting Cast & Cohort Coverage

![Asian-first cohort showcase](https://raw.githubusercontent.com/joguray821/OpenCastingFaces/main/assets/preview-pillars.webp)

The showcase emphasizes Asian-first workflows. The complete 160-identity downloadable dataset comprises:

| Cohort | `heritageGroup` | Identities |
| :--- | :--- | ---: |
| East Asian | `east_asian` | 64 |
| Slavic & Eastern European | `slavic_eastern_europe` | 40 |
| 1970s–80s Italian / Mediterranean | `italian_mediterranean` | 24 |
| 1970s–80s Classic Western | `classic_70s_80s_western` | 24 |
| Eurasian mixed | `eurasian_mixed` | 8 |

These are editorial descriptors of fictional characters.

## Verified QA & Geometry

All 160 portraits pass five-dimension YuNet geometry alignment. Measured `|headRollDeg| <= 2.47°` against a `<= 2.5°` tolerance. The 130 re-shot portraits have median anchor SFace cosine similarity `0.8744`; the maximum native-resolution SFace similarity across `12,720` portrait pairs is `0.7680`.

| Sheet | Result | Median SFace cosine similarity |
| :--- | :--- | ---: |
| `FACE-01` | 160/160 PASS; range `0.7317–0.9344` | `0.8648` |
| `BODY-01` | 160/160 PASS | `0.7905` |
| `HAIR-01` | 160/160 PASS | `0.8285` |

These measurements do not guarantee identity consistency in downstream generations.

## GitHub Toolkit & ComfyUI

The [companion repository](https://github.com/joguray821/OpenCastingFaces) contains `metadata.jsonl`, `schema/metadata.schema.json`, previews, the SHA-256-verifying downloader, and two evaluation scripts:

```bash
python scripts/align_casting.py --help
python scripts/eval_identity_sface.py --help
```

Import [`comfyui-flux-pulid-lookbook.json`](https://github.com/joguray821/OpenCastingFaces/blob/main/workflows/comfyui-flux-pulid-lookbook.json) for FLUX + PuLID or [`comfyui-ipadapter-portrait.json`](https://github.com/joguray821/OpenCastingFaces/blob/main/workflows/comfyui-ipadapter-portrait.json) for SDXL + IP-Adapter FaceID Plus V2.

## Dataset Structure

Each `metadata.jsonl` record contains 15 core portrait fields and a `lockCards` manifest. See the [full example and field dictionary](https://github.com/joguray821/OpenCastingFaces#metadata-schema) and [schema](https://github.com/joguray821/OpenCastingFaces/blob/main/schema/metadata.schema.json).

<details>
<summary>Field dictionary</summary>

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


</details>

## Downloads & Releases

| Source | Contents |
| :--- | :--- |
| [GitHub Release v2.1.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.1.0) | Portrait archive, 347 MB (`363,933,022` bytes) |
| [GitHub Release v2.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.0.0) | Raw cards (1.07 GB), labeled cards (1.01 GB), overviews (96 MB) |
| [Hugging Face](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) | Full dataset mirror |

<details>
<summary>v2.1.0 and v2.0.0 release details and archives</summary>

**v2.1.0:** 130 portraits were re-shot from identity version 1 to 2; 30 v2 identities were retained. IDs and cohort distribution remain unchanged. Portrait metadata records updated geometry and SHA-256 values, `skinFinish: "natural_clear"`, and `makeupTier: "refined_daily"` or `"classic_editorial"`.

- `OpenCastingFaces-v2.1.0-portraits-160.zip` — 347 MB (`363,933,022` bytes)
- SHA-256: `cc07f6ea00905fee871ed8e49cdc166c47dc28eec56d9755b9986ff19396b513`

**v2.0.0:** Introduced the three-sheet Texture-v3 cards, raw and labeled formats, and 22-view overviews. The 480 sheets passed YuNet + SFace verification and visual audit. The original 15 top-level metadata fields were retained.

- `OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip` — 1.07 GB
- `OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip` — 1.01 GB
- `OpenCastingFaces-v2.0.0-overviews-160.zip` — 96 MB

The downloader uses the corresponding release for each archive. Earlier v1.0.0 and v2.0.0 assets remain available on GitHub Releases.

</details>

## Full Platform

Explore [VibeGenLab](https://vibegenlab.com/en/) for 1,500 active fictional characters, 4,500 natural-light lookbooks, and 4,500 Texture-v3 Character Lock Cards (three sheets per character), with optional studio workflows.

## Ethical & Synthetic Use Policy

The dataset depicts fictional, synthetic adult characters. Please do not use its assets for impersonation, deceptive identity creation, non-consensual deepfakes, harassment, or other harmful or illegal purposes. Synthetic images can still resemble real people; assess rights and downstream uses independently.

## Dual License

- **Code, scripts, and ComfyUI workflows:** [MIT](https://github.com/joguray821/OpenCastingFaces/blob/main/LICENSE).
- **Portraits, Character Lock Cards, and metadata:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Provide attribution with links to [OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) and [VibeGenLab](https://vibegenlab.com/en/).
