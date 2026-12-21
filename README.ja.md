<div align="center">

# OpenCastingFaces

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語** · [한국어](README.ko.md)

実写カメラによるスタジオ撮影風の合成成人女性キャスティングポートレート、22ビューのキャラクターロックカード、アイデンティティ評価ツール。アジア系を重視したものからグローバルまで、一貫したキャラクター制作に役立ちます。

[![Release](https://img.shields.io/badge/release-v3.0.0-blue)](https://github.com/joguray821/OpenCastingFaces/releases/tag/v3.0.0)
[![Identities and views](https://img.shields.io/badge/portraits-1%2C000%20%C2%B7%20160%20lock%20cards-blue)](#at-a-glance)
[![Code license](https://img.shields.io/badge/code-MIT-green)](LICENSE)
[![Data license](https://img.shields.io/badge/data-CC%20BY%204.0-green)](https://creativecommons.org/licenses/by/4.0/)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-VibeGenLab%2FOpenCastingFaces-yellow)](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces)
[![Platform](https://img.shields.io/badge/platform-VibeGenLab-purple)](https://vibegenlab.com/ja/)

[クイックスタート](#quickstart) · [ロックカード](#character-lock-cards) · [ComfyUI ワークフロー](#comfyui-workflows) · [検証と幾何指標](#verified-qa--geometry) · [Hugging Face 完全データセット](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) · [全 1,500 キャラクターのプラットフォーム](#full-platform)

![OpenCastingFaces v3.0.0](assets/preview-matrix.webp)

</div>

<a id="at-a-glance"></a>
## 概要

| | OpenCastingFaces v3.0.0 |
| :--- | :--- |
| ポートレート | 架空の成人女性 1,000 人のロスレス 1024×1536 スタジオキャスティング PNG |
| キャラクターロックカード | 文字なしの原版 480 枚とラベル付き Texture-v3 480 枚。各キャラクターにつきそれぞれ 3 枚 |
| 一覧画像 | 22 ビューを組み合わせた JPEG コンタクトシート 160 枚 |
| 評価 | YuNet の 6 項目アライメントおよび SFace アイデンティティ評価用 CLI ツール |
| ワークフロー | インポート可能な FLUX + PuLID および SDXL + IP-Adapter FaceID Plus V2 の ComfyUI ワークフロー |

556 枚が `identityVersion: 2`、444 枚が `identityVersion: 1` です。v2.1.0 の旗艦 160 人は ID とバージョン 2 のポートレートを維持し、v2.0.0 のロックカードと一覧画像も変更していません。残る 840 人はポートレートのみです（`lockCards: null`）。

<a id="quickstart"></a>
## クイックスタート

リポジトリをクローンし、東アジアのグループをダウンロードします。

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces
python scripts/download.py --heritage east_asian
```

既定の GitHub ソースは選択に必要なポートレート分割アーカイブのみを取得します。`--source hf` では選択したファイルを個別に取得します。展開ファイルはメタデータの SHA-256 で検証されます。

```bash
python scripts/download.py --source hf --heritage east_asian --limit 10
python scripts/download.py --assets lock-cards-raw
python scripts/download.py --assets lock-cards-labeled
python scripts/download.py --assets overviews
python scripts/download.py --assets all
python scripts/download.py --lock-cards-only
```

`--era` または `--hair` でさらに絞り込めます。オプションは `python scripts/download.py --help` で確認してください。

Python で [VibeGenLab/OpenCastingFaces](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) データセットを読み込むには：

```python
from datasets import load_dataset

dataset = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
item = dataset[0]
print(item["id"], item["identityVersion"], item["heritageGroup"])
print(item["geometry"], item["lockCards"])
item["image"].save(f"{item['id']}.png")
```

インポート用 JSON は [ComfyUI ワークフロー](#comfyui-workflows)をご覧ください。

<a id="character-lock-cards"></a>
## キャラクターロックカード（1 人あたり 22 ビュー）

![N0601、N0652、N1013 の Texture-v3 キャラクターロックカード](assets/preview-lock-cards.webp)

各行はベースポートレートと 3 枚の参照シートの組み合わせです。東アジア系キャラクター `N0601`、`N0652` とヨーロッパ系キャラクター `N1013` を掲載しています。

| `FACE-01` | `BODY-01` | `HAIR-01` |
| :--- | :--- | :--- |
| 頭部 8 ビュー：正面、左右 3/4・横顔、やや上向き・下向き、表情 | 全身 6 ビュー、約 7.5 頭身、170 cm | アイデンティティ参照用の 8 種類の髪型 |

変更のない v2.0.0 セットには、文字なし原版 PNG 480 枚（`1536×1024`）、ラベル付き PNG 480 枚（`FACE-01` と `HAIR-01` は `1554×1186`、`BODY-01` は `1536×1132`）、一覧 JPEG 160 枚が含まれます。原版は LoRA、IP-Adapter、PuLID、Kontext、多視点学習に適し、ラベル付き版にはレビューやアートディレクション向けのパネル見出しと角度ラベルがあります。

<a id="casting-cast--cohort-coverage"></a>
## キャラクター構成とグループの内訳

![アジア系を重視したグループの紹介](assets/preview-pillars.webp)

全データセットは 1,000 人で、東アジア系 75%、ヨーロッパ系・ユーラシア混合 25% です。グループは編集上の記述であり、実在する人々の人口統計上の分類ではありません。

| グループ | `heritageGroup` | 人数 |
| :--- | :--- | ---: |
| 東アジア | `east_asian` | 750 (75.0%) |
| スラヴ・東ヨーロッパ | `slavic_eastern_europe` | 100 (10.0%) |
| 1970〜80 年代イタリア / 地中海 | `italian_mediterranean` | 55 (5.5%) |
| 1970〜80 年代クラシック・ウエスタン | `classic_70s_80s_western` | 71 (7.1%) |
| ユーラシア混合 | `eurasian_mixed` | 24 (2.4%) |

<a id="comfyui-workflows"></a>
## ComfyUI ワークフロー

ワークフロー JSON を ComfyUI にインポートし、ポートレートまたはロックカードを参照として使用します。

- [`comfyui-flux-pulid-lookbook.json`](workflows/comfyui-flux-pulid-lookbook.json) — FLUX + PuLID の自然光ルックブック。
- [`comfyui-ipadapter-portrait.json`](workflows/comfyui-ipadapter-portrait.json) — SDXL + IP-Adapter FaceID Plus V2 のポートレート。

<a id="verified-qa--geometry"></a>
## 検証と幾何指標

1,000 枚すべてに中間色 `#d6dadf` の背景と白いクルーネック T シャツを使用しています。各レコードに YuNet で実測した 6 項目があり、最大 `|headRollDeg|` は全体で 4.43°、旗艦 160 人では 2.47° です。全レコードで `proportionFlags` はゼロ、JSON Schema Draft 2020-12 と PyArrow（1,000 × 16）の検証に合格しています。従来のグループの任意の外見タグは未確認です。

| ロックシート | 結果 | SFace コサイン類似度の中央値 |
| :--- | :--- | ---: |
| `FACE-01` | 160/160 PASS; 範囲 `0.7317–0.9344` | `0.8648` |
| `BODY-01` | 160/160 PASS | `0.7905` |
| `HAIR-01` | 160/160 PASS | `0.8285` |

```bash
python scripts/align_casting.py --help
python scripts/eval_identity_sface.py --help
```

これらのスコアは記載された検査の結果であり、後続の生成におけるアイデンティティの一貫性を保証するものではありません。

<a id="dual-hosting"></a>
## 2 か所でのホスティング

| ホスト | 内容 |
| :--- | :--- |
| [GitHub リポジトリ](https://github.com/joguray821/OpenCastingFaces) | メタデータ、スキーマ、プレビュー、スクリプト、ワークフロー、ドキュメント |
| [GitHub Release v3.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v3.0.0) | 各 500 枚のポートレートを含む分割アーカイブ 2 個とメタデータ |
| [GitHub Release v2.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.0.0) | 原版シート（1.07 GB）、ラベル付きシート（1.01 GB）、一覧画像（96 MB） |
| [Hugging Face](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) | ポートレート 1,000 枚と 160 人分のロックカード、計 2,128 ファイル。`--source hf` を使用 |

<a id="metadata-schema"></a>
## メタデータスキーマ

`metadata.jsonl` の各行は [`schema/metadata.schema.json`](schema/metadata.schema.json) で検証されます。ポートレートの主要 15 フィールドと `lockCards` で構成されます。例の値は説明用です。

ポートレートのみの人物の `lockCards` は明示的に `null` です。`python scripts/download.py --lock-cards-only` で旗艦 160 人を選択できます。

<details>
<summary>メタデータの例とフィールド辞書</summary>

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

| フィールド | 型 / 形式 | 説明 |
| :--- | :--- | :--- |
| `id` | `string` | 永続的なキャラクター識別子（`^[A-Za-z0-9][A-Za-z0-9_-]*$`）。 |
| `identityVersion` | `integer >= 1` | 後方互換性を維持しつつアイデンティティ更新を追跡するリビジョン番号。 |
| `heritageGroup` | `enum` | `east_asian`、`slavic_eastern_europe`、`italian_mediterranean`、`classic_70s_80s_western`、`eurasian_mixed` のいずれか。 |
| `ethnicityRegion` | `tag` | 具体的な地域を記述するタグ。 |
| `eraAesthetic` | `tag` | 時代と映画的スタイリングの分類。 |
| `skinFinish` | `tag` | 肌の質感と仕上がりの記述。 |
| `makeupTier` | `tag` | エディトリアルメイクのレベル。 |
| `hairColor` | `tag` | 髪色のタグ。 |
| `hairStyle` | `tag` | ヘアスタイルのタグ。 |
| `eyeColor` | `tag` | 目の色のタグ。 |
| `archetype` | `tag` | ビジュアル上のキャスティング原型タグ。 |
| `geometry` | `object` | 必須の 6 項目の実測幾何指標：`iodRatio`、`eyeXRatio`、`eyeYRatio`、`faceHRatio`、`bboxAspectWH`、`headRollDeg`。 |
| `license` | `"CC-BY-4.0"` | 固定のデータセットライセンス識別子。 |
| `hfFilePath` | `string` | リリースアーカイブと Hugging Face ミラー内のスタジオポートレートの相対 `.png` パス。 |
| `sha256` | 64 桁の 16 進数 | ロスレスポートレート PNG の SHA-256 チェックサム（`^[a-fA-F0-9]{64}$`）。 |
| `lockCards` | `object` or `null` | Texture-v3 の 3 枚組キャラクターロックカードのマニフェスト：`standard`（`"texture-v3"`）、`overview`（`hfFilePath`、`sha256`）、`sheets`（`face01`、`body01`、`hair01`。各項目に `rawPath`、`rawSha256`、`cardPath`、`cardSha256`、`width`、`height`、`sfaceMain`、`sfaceMin`、`status` を含む）。 |

</details>

<a id="releases"></a>
## リリース

**v3.0.0** · ポートレート 1,000 枚 · ロックカード 160 組

<details>
<summary>v3.0.0 と v2.0.0 のダウンロード詳細</summary>

**v3.0.0**

- `OpenCastingFaces-v3.0.0-portraits-part1-500.zip` — 1.01 GB (`1,011,022,573` bytes), SHA-256 `6043de30a61e44a3e17ea07d6e300962784850cc9f6ac335a844bb58dc056085`
- `OpenCastingFaces-v3.0.0-portraits-part2-500.zip` — 1.14 GB (`1,139,137,061` bytes), SHA-256 `d8ce1e3483929a3b9d3d854d82fb30cf8ed997eaa6cf1ccc1a17a2daed8986e9`
- `metadata.jsonl` — 824 KB (`824,187` bytes), SHA-256 `5234950afe45337c8fd1c05e0a364d38eb31dc9619b4fb428bc763007273de41`
- `OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip` — 1.07 GB
- `OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip` — 1.01 GB
- `OpenCastingFaces-v2.0.0-overviews-160.zip` — 96 MB

ダウンローダーは変更のないロックカードを v2.0.0 から取得します。v1.0.0、v2.0.0、v2.1.0 も GitHub Releases で利用できます。

</details>

<a id="full-platform"></a>
## 全 1,500 キャラクターのプラットフォーム

残る 840 人の 22 ビューロックカードは [VibeGenLab](https://vibegenlab.com/ja/) で利用できます。プラットフォームには稼働中のキャラクター 1,500 人と自然光ルックブック 4,500 点以上があります。

<a id="ethical--synthetic-use-policy"></a>
## 倫理・合成コンテンツ利用ポリシー

このデータセットは架空の合成成人キャラクターを描いています。なりすまし、欺瞞的な身元の作成、同意のないディープフェイク、嫌がらせ、その他の有害または違法な目的に使用しないでください。合成画像も実在の人物に似る可能性があります。権利とその後の利用については各自で評価してください。

<a id="dual-license"></a>
## デュアルライセンス

- **コード、スクリプト、ComfyUI ワークフロー：**[MIT](LICENSE)。
- **ポートレート、キャラクターロックカード、メタデータ：**[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。クレジットには [OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) と [VibeGenLab](https://vibegenlab.com/ja/) のリンクを付けてください。
