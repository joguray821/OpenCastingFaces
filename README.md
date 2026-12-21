<div align="center">

# OpenCastingFaces

**English** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Synthetic female casting portraits in a real-camera studio style, 22-view Character Lock Cards, and identity evaluation tools for Asian-first and global consistent-character workflows.

[![Release](https://img.shields.io/badge/release-v2.1.0-blue)](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.1.0)
[![Identities and views](https://img.shields.io/badge/identities-160%20%C2%B7%203%2C520%2B%20views-blue)](#at-a-glance)
[![Code license](https://img.shields.io/badge/code-MIT-green)](LICENSE)
[![Data license](https://img.shields.io/badge/data-CC%20BY%204.0-green)](https://creativecommons.org/licenses/by/4.0/)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-VibeGenLab%2FOpenCastingFaces-yellow)](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces)
[![Platform](https://img.shields.io/badge/platform-VibeGenLab-purple)](https://vibegenlab.com/en/)

[Quickstart](#quickstart) · [Lock Cards](#character-lock-cards) · [ComfyUI](#comfyui-workflows) · [Benchmarks & QA](#verified-qa--geometry) · [Hugging Face Dataset](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) · [Full 1,500-Face Platform](#full-platform)

![OpenCastingFaces v2.1.0 Photorealistic Casting Matrix](assets/preview-matrix.webp)

</div>

## At a Glance

| | OpenCastingFaces v2.1.0 |
| :--- | :--- |
| Portraits | 160 synthetic adult female identities; lossless 1024×1536 PNGs in an 85mm DSLR documentary studio-flash style |
| Character Lock Cards | 480 text-free raw sheets and 480 labeled Texture-v3 sheets, three of each per character |
| Overviews | 160 JPEG contact sheets, each combining 22 views |
| Evaluation | YuNet five-dimension alignment and SFace identity benchmark CLI tools |
| Workflows | Importable FLUX + PuLID and SDXL + IP-Adapter FaceID Plus V2 ComfyUI workflows |

All 160 identities are `identityVersion: 2`: 130 portraits were re-shot for v2.1.0 and 30 v2 identities were retained. The v2.0.0 lock cards and overviews remain unchanged.

## Quickstart

Clone the repository and download the East Asian cohort:

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces
python scripts/download.py --heritage east_asian
```

The default GitHub source downloads the full portrait archive before selecting matching files. Use `--source hf` to fetch selected files individually. Every extracted file is checked against its metadata SHA-256.

```bash
python scripts/download.py --source hf --heritage east_asian --limit 10
python scripts/download.py --assets lock-cards-raw
python scripts/download.py --assets lock-cards-labeled
python scripts/download.py --assets overviews
python scripts/download.py --assets all
```

Filter further with `--era` or `--hair`; run `python scripts/download.py --help` for options.

Load the [VibeGenLab/OpenCastingFaces](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) dataset with Python:

```python
from datasets import load_dataset

dataset = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
item = dataset[0]
print(item["id"], item["identityVersion"], item["heritageGroup"])
print(item["geometry"], item["lockCards"]["standard"])
item["image"].save(f"{item['id']}.png")
```

See [ComfyUI workflows](#comfyui-workflows) for ready-to-import JSON files.

<a id="character-lock-cards"></a>
## Character Lock Cards (22 Views / Character)

![Texture-v3 Character Lock Cards for N0601, N0652, and N1013](assets/preview-lock-cards.webp)

Each row pairs a base portrait with three reference sheets. The showcase features East Asian characters `N0601` and `N0652` and European character `N1013`.

| `FACE-01` | `BODY-01` | `HAIR-01` |
| :--- | :--- | :--- |
| 8 head views: front, left/right 3/4 and profile, slight up/down, expression | 6 full-body views; ~7.5-head proportions, 170 cm | 8 hairstyles for identity reference |

The unchanged v2.0.0 set includes 480 text-free raw PNGs (`1536×1024`), 480 labeled PNGs (`1554×1186` for `FACE-01` and `HAIR-01`; `1536×1132` for `BODY-01`), and 160 overview JPEGs. Raw sheets suit LoRA, IP-Adapter, PuLID, Kontekst, and multi-view training; labeled sheets add panel headers and angle labels for review and art direction.

## Casting Cast & Cohort Coverage

![Asian-first cohort showcase](assets/preview-pillars.webp)

The showcase emphasizes Asian-first workflows; the complete downloadable dataset has the following 160 identities. Cohorts are editorial descriptors, not demographic classifications of real people.

| Cohort | `heritageGroup` | Identities |
| :--- | :--- | ---: |
| East Asian | `east_asian` | 64 |
| Slavic & Eastern European | `slavic_eastern_europe` | 40 |
| 1970s–80s Italian / Mediterranean | `italian_mediterranean` | 24 |
| 1970s–80s Classic Western | `classic_70s_80s_western` | 24 |
| Eurasian mixed | `eurasian_mixed` | 8 |

## ComfyUI Workflows

Import a workflow JSON into ComfyUI and use a portrait or lock card as a reference:

- [`comfyui-flux-pulid-lookbook.json`](workflows/comfyui-flux-pulid-lookbook.json) — FLUX + PuLID natural-light lookbook.
- [`comfyui-ipadapter-portrait.json`](workflows/comfyui-ipadapter-portrait.json) — SDXL + IP-Adapter FaceID Plus V2 portrait.

## Verified QA & Geometry

The 160 lossless portraits use a neutral `#d6dadf` backdrop and ribbed heavy-cotton white crew-neck T-shirt. All pass five-dimension YuNet alignment (`iodRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, and head roll): measured `|headRollDeg| <= 2.47°`, within the `<= 2.5°` tolerance.

The 130 re-shot portraits have median anchor SFace cosine similarity `0.8744`. Across `12,720` portrait pairs, the maximum native-resolution SFace cosine similarity is `0.7680`.

| Lock sheet | Result | Median SFace cosine similarity |
| :--- | :--- | ---: |
| `FACE-01` | 160/160 PASS; range `0.7317–0.9344` | `0.8648` |
| `BODY-01` | 160/160 PASS | `0.7905` |
| `HAIR-01` | 160/160 PASS | `0.8285` |

```bash
python scripts/align_casting.py --help
python scripts/eval_identity_sface.py --help
```

These scores describe the stated checks and should not be treated as a guarantee of identity consistency in downstream generations.

## Dual Hosting

| Host | Contents |
| :--- | :--- |
| [GitHub repository](https://github.com/joguray821/OpenCastingFaces) | Metadata, schema, previews, scripts, workflows, and documentation |
| [GitHub Release v2.1.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.1.0) | Portrait archive, 347 MB (`363,933,022` bytes) |
| [GitHub Release v2.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.0.0) | Raw sheets (1.07 GB), labeled sheets (1.01 GB), and overviews (96 MB) |
| [Hugging Face](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) | Full dataset mirror; use `--source hf` |

## Metadata Schema

Each line of `metadata.jsonl` is validated against [`schema/metadata.schema.json`](schema/metadata.schema.json): 15 core portrait fields plus `lockCards`. The example values are illustrative.

<details>
<summary>Metadata example and field dictionary</summary>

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


</details>

## Releases

**v2.1.0** updates the portraits; **v2.0.0** supplies the unchanged lock cards and overviews.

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

- **Code, scripts, and ComfyUI workflows:** [MIT](LICENSE).
- **Portraits, Character Lock Cards, and metadata:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Provide attribution with links to [OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) and [VibeGenLab](https://vibegenlab.com/en/).
