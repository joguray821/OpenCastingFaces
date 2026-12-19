# OpenCastingFaces

Curated, geometry-aligned synthetic female casting portraits and identity-consistency evaluation tools by **[VibeGenLab](https://vibegenlab.com/en/)**.

![Hero Comparison Matrix](assets/preview-matrix.webp)

`OpenCastingFaces` is an open subset (`v1.0.0`) of **160** lossless `1024×1536` neutral-gray studio portraits (`130` v1 + `30` v2 upgraded identities) built for consistent-character generation (PuLID, IP-Adapter, InstantID, LoRA training, and lookbook pipelines). Every subject is a 100% fictional synthetic adult identity—zero real people, zero portrait-rights or GDPR ambiguity—treated as a permanent, versioned virtual character rather than an unlabeled face image.

## Why This Dataset

Most public face datasets mix real-person likenesses with inconsistent crops, heavy shadows, and erratic head angles. `OpenCastingFaces` isolates facial structure and identity cues on a standardized studio canvas:

- **100% Fictional Adult Identities**: Zero real individuals; safe for commercial R&D and open evaluation under CC BY 4.0.
- **5-Dimension Geometry Alignment**: Every portrait is filtered and aligned against strict framing tolerances (measured `|headRollDeg| <= 2.14°` across all 160 portraits):
  - Inter-ocular distance ratio
  - Eye-line vertical height
  - Face height ratio
  - Face aspect ratio
  - Roll angle `<= 3°`
- **Verified Identity & Surface QA (`v1.0.0`)**:
  - `spotScore = 0` across all 160 portraits (no blemish/artifact flags)
  - Max pairwise SFace cosine similarity `0.6938` across all `12,720` pairs (distinct subjects)
- **Standardized Studio Baseline**: Neutral `#d6dadf` studio background and clean white crew-neck tee so downstream identity encoders do not overfit on wardrobe or scene lighting.
- **Subset Composition (`160` Portraits across 5 `heritageGroup` cohorts)**:
  - `64` East Asian editorial (`east_asian`)
  - `40` Slavic / Eastern European porcelain glamour (`slavic_eastern_europe`)
  - `24` 1970s–80s Italian / Mediterranean cinema (`italian_mediterranean`)
  - `24` 1970s–80s Classic Western / French cinema (`classic_70s_80s_western`)
  - `8` Eurasian mixed (`eurasian_mixed`)
  - Editorial makeup aesthetic without heavy freckles or modern over-filled synthetic look.
- **Versioned Identity Schema**: Every portrait maps to flat, schema-validated fields (`id`, `identityVersion`, `heritageGroup`, `ethnicityRegion`, `eraAesthetic`, `skinFinish`, `makeupTier`, `hairColor`, `hairStyle`, `eyeColor`, `archetype`, `geometry`, `license`, `hfFilePath`, `sha256`) in `metadata.jsonl`.

![Regional Pillars](assets/preview-pillars.webp)

## Dual-Hosting Architecture

To keep Git clones fast while preserving lossless originals:

| Host | Contents | Size |
| :--- | :--- | :--- |
| **GitHub Repository (`joguray821/OpenCastingFaces`)** | `metadata.jsonl`, compact WebP contact-sheet previews, Python alignment & evaluation toolkit (`scripts/align_casting.py`, `scripts/eval_identity_sface.py`, `scripts/download.py`), ComfyUI workflow JSONs, and quickstart docs | `< 30 MB` |
| **GitHub Releases (`v1.0.0`)** | Full lossless `1024×1536` PNG archive (`OpenCastingFaces-v1.0.0-pngs.zip`), default source for `python scripts/download.py` (`--source github`) | `~298 MB` |
| **Hugging Face Mirror (`VibeGenLab/OpenCastingFaces`)** | Optional mirror of the lossless `1024×1536` PNGs + interactive Dataset Viewer (`--source hf`) | `~298 MB` |

## Repository Contents

- `metadata.jsonl` — Flat, schema-validated per-character records (`schema/metadata.schema.json`).
- `scripts/download.py` — CLI utility to fetch and SHA-256 verify lossless PNGs from GitHub Releases (default `--source github`) or the Hugging Face mirror (`--source hf`), with filtering by heritage, era, or hair attributes.
- `scripts/align_casting.py` — Standalone YuNet-based framing alignment tool enforcing the 5-dimension casting baseline on custom reference portraits.
- `scripts/eval_identity_sface.py` — SFace-based benchmark script for measuring same-person identity consistency across generated lookbooks.
- `workflows/comfyui-flux-pulid-lookbook.json` — **FLUX + PuLID** consistent-face natural-light lookbook workflow.
- `workflows/comfyui-ipadapter-portrait.json` — **SDXL + IP-Adapter FaceID Plus V2** consistent-face portrait workflow.

## Quickstart

### 1. Clone the Repo & Download Lossless PNGs

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces

# Download & SHA-256 verify all 160 lossless PNGs from GitHub Releases (v1.0.0)
python scripts/download.py

# Filter a subset or switch to the Hugging Face mirror
python scripts/download.py --heritage east_asian --limit 10
python scripts/download.py --source hf
```

### 2. Python API (`datasets`)

```python
from datasets import load_dataset

ds = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
sample = ds[0]

print(sample["id"], sample["identityVersion"])
print(sample["heritageGroup"], sample["eraAesthetic"], sample["geometry"])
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

Import either workflow JSON directly into ComfyUI using any portrait from the dataset as a locked facial reference:

- `workflows/comfyui-flux-pulid-lookbook.json` — **FLUX + PuLID** consistent-face natural-light lookbook workflow
- `workflows/comfyui-ipadapter-portrait.json` — **SDXL + IP-Adapter FaceID Plus V2** consistent-face portrait workflow

## Metadata Schema (`metadata.jsonl`)

Each line in `metadata.jsonl` is a flat JSON object validated against `schema/metadata.schema.json` (all 15 top-level fields required):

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
  "sha256": "0000000000000000000000000000000000000000000000000000000000000000"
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
| `hfFilePath` | `string` | Relative `.png` path inside the release archive and Hugging Face dataset mirror. |
| `sha256` | `64-char hex` | Required SHA-256 checksum of the lossless PNG file (`^[a-fA-F0-9]{64}$`). |

## Related Project

Generating video with a locked character? See
**[muse-video-prompts-hub](https://github.com/joguray821/muse-video-prompts-hub)** —
Muse Video prompts with their example clips (Muse Video 2.0 & 1.0),
searchable gallery, updated daily. Pair a portrait from this dataset as
the face reference with a character-consistency prompt from the gallery.

## Full Platform

Need the full 1,500-character virtual casting archive (1,500 active fictional models with 4,500+ natural-light lookbooks) or 1-click consistent-face generation in your browser without a GPU? Try **[VibeGenLab](https://vibegenlab.com/en/)** (1 free daily try without login, +3 daily runs with minimal Google `openid` sign-in).

## Ethical & Synthetic Use Policy

All subjects in `OpenCastingFaces` are **100% fictional synthetic adult portraits** unrelated to any real individual. By downloading or using this dataset and toolkit, you agree NOT to use any asset for:

- Impersonation of real individuals or deceptive identity creation
- Non-consensual deepfakes or synthetic likeness abuse
- Illegal, harassing, defamatory, or otherwise harmful content

## License

`OpenCastingFaces` uses a dual license separating code from dataset assets:

- **Code, Scripts, and ComfyUI Workflows**: [MIT License](LICENSE)
- **Open Subset Portrait Images & `metadata.jsonl`**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — attribution required with a link back to [joguray821/OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) and **[https://vibegenlab.com/en/](https://vibegenlab.com/en/)**.
