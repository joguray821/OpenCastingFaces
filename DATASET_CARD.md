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

| | Dataset v3.0.0 |
| :--- | :--- |
| Portraits | 1,000 fictional adult female identities; lossless 1024×1536 studio casting PNGs |
| Lock cards | 480 raw and 480 labeled Texture-v3 sheets; 22 views per character |
| Overviews | 160 JPEG contact sheets |
| Version | 556 `identityVersion: 2`; 444 `identityVersion: 1` |
| Toolkit | YuNet alignment, SFace identity evaluation, and ComfyUI workflows in the [GitHub repository](https://github.com/joguray821/OpenCastingFaces) |

556 portraits are `identityVersion: 2` and 444 are `identityVersion: 1`. The 160 flagship identities from v2.1.0 retain the same IDs and version 2 portraits; their v2.0.0 lock cards and overviews are unchanged. The other 840 identities have portraits only (`lockCards: null`).

## Quickstart

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces
python scripts/download.py --source hf --heritage east_asian
```

Use `--assets lock-cards-raw`, `--assets lock-cards-labeled`, `--assets overviews`, or `--assets all` to select other assets. The default GitHub source downloads only the portrait archive parts needed for the selection; `--source hf` fetches selected files individually. Extracted files are checked against metadata SHA-256.

```python
from datasets import load_dataset

dataset = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
item = dataset[0]
print(item["id"], item["identityVersion"], item["heritageGroup"])
print(item["geometry"], item["lockCards"])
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

The downloadable dataset contains 1,000 identities: 75% East Asian and 25% European/Eurasian. Cohorts are editorial descriptors, not demographic classifications of real people.

| Cohort | `heritageGroup` | Identities |
| :--- | :--- | ---: |
| East Asian | `east_asian` | 750 (75.0%) |
| Slavic & Eastern European | `slavic_eastern_europe` | 100 (10.0%) |
| 1970s–80s Italian / Mediterranean | `italian_mediterranean` | 55 (5.5%) |
| 1970s–80s Classic Western | `classic_70s_80s_western` | 71 (7.1%) |
| Eurasian mixed | `eurasian_mixed` | 24 (2.4%) |

These are editorial descriptors of fictional characters.

## Verified QA & Geometry

All 1,000 portraits use a neutral `#d6dadf` backdrop and white crew-neck T-shirt. Each has six measured YuNet geometry fields; maximum `|headRollDeg|` is 4.43° across all portraits and 2.47° across the 160 flagship identities. All records have zero `proportionFlags` and pass JSON Schema Draft 2020-12 and PyArrow (1,000 × 16) validation. Optional appearance tags were not inspected for legacy cohorts.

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

For portrait-only identities, `lockCards` is explicitly `null`. Use `python scripts/download.py --lock-cards-only` to select the 160 flagship identities.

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
| `geometry` | `object` | Required six-field measured geometry: `iodRatio`, `eyeXRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, `headRollDeg`. |
| `license` | `"CC-BY-4.0"` | Fixed dataset license identifier. |
| `hfFilePath` | `string` | Relative `.png` path of the studio portrait inside the release archive and Hugging Face mirror. |
| `sha256` | `64-char hex` | SHA-256 checksum of the lossless portrait PNG (`^[a-fA-F0-9]{64}$`). |
| `lockCards` | `object` or `null` | Texture-v3 3-sheet Character Lock Card manifest: `standard` (`"texture-v3"`), `overview` (`hfFilePath`, `sha256`), and `sheets` (`face01`, `body01`, `hair01` with `rawPath`, `rawSha256`, `cardPath`, `cardSha256`, `width`, `height`, `sfaceMain`, `sfaceMin`, `status`). |


</details>

## Downloads & Releases

| Source | Contents |
| :--- | :--- |
| [GitHub Release v3.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v3.0.0) | 2 × 500 portrait archives + metadata |
| [GitHub Release v2.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.0.0) | Raw cards (1.07 GB), labeled cards (1.01 GB), overviews (96 MB) |
| [Hugging Face](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) | 1,000 portraits + 160 lock-card identities; 2,128 files; `--source hf` |

<details>
<summary>v3.0.0 and v2.0.0 downloads</summary>

**v3.0.0**

- `OpenCastingFaces-v3.0.0-portraits-part1-500.zip` — 1.01 GB (`1,011,022,573` bytes), SHA-256 `6043de30a61e44a3e17ea07d6e300962784850cc9f6ac335a844bb58dc056085`
- `OpenCastingFaces-v3.0.0-portraits-part2-500.zip` — 1.14 GB (`1,139,137,061` bytes), SHA-256 `d8ce1e3483929a3b9d3d854d82fb30cf8ed997eaa6cf1ccc1a17a2daed8986e9`
- `metadata.jsonl` — 824 KB (`824,187` bytes), SHA-256 `5234950afe45337c8fd1c05e0a364d38eb31dc9619b4fb428bc763007273de41`
- `OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip` — 1.07 GB
- `OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip` — 1.01 GB
- `OpenCastingFaces-v2.0.0-overviews-160.zip` — 96 MB

The downloader fetches the unchanged lock-card archives from v2.0.0. Earlier v1.0.0, v2.0.0 and v2.1.0 releases remain available on GitHub Releases.

</details>

## Full Platform

The 840 portrait-only identities also have 22-view lock cards on [VibeGenLab](https://vibegenlab.com/en/), alongside 4,500+ natural-light lookbooks and 1,500 active characters.

## Ethical & Synthetic Use Policy

The dataset depicts fictional, synthetic adult characters. Please do not use its assets for impersonation, deceptive identity creation, non-consensual deepfakes, harassment, or other harmful or illegal purposes. Synthetic images can still resemble real people; assess rights and downstream uses independently.

## Dual License

- **Code, scripts, and ComfyUI workflows:** [MIT](https://github.com/joguray821/OpenCastingFaces/blob/main/LICENSE).
- **Portraits, Character Lock Cards, and metadata:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Provide attribution with links to [OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) and [VibeGenLab](https://vibegenlab.com/en/).
