<div align="center">

# OpenCastingFaces

[English](README.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md)

合成成年女性选角肖像，采用真实相机摄影棚风格；提供 22 视图角色锁定卡与身份评估工具，适用于亚洲角色优先及全球角色一致性工作流。

[![Release](https://img.shields.io/badge/release-v3.0.0-blue)](https://github.com/joguray821/OpenCastingFaces/releases/tag/v3.0.0)
[![Identities and views](https://img.shields.io/badge/portraits-1%2C000%20%C2%B7%20160%20lock%20cards-blue)](#at-a-glance)
[![Code license](https://img.shields.io/badge/code-MIT-green)](LICENSE)
[![Data license](https://img.shields.io/badge/data-CC%20BY%204.0-green)](https://creativecommons.org/licenses/by/4.0/)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-VibeGenLab%2FOpenCastingFaces-yellow)](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces)
[![Platform](https://img.shields.io/badge/platform-VibeGenLab-purple)](https://vibegenlab.com/)

[快速开始](#quickstart) · [角色锁定卡](#character-lock-cards) · [ComfyUI 工作流](#comfyui-workflows) · [验证与几何指标](#verified-qa--geometry) · [Hugging Face 完整开源库](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) · [完整 1,500 角色平台](#full-platform)

![OpenCastingFaces v3.0.0](assets/preview-matrix.webp)

</div>

<a id="at-a-glance"></a>
## 概览

| | OpenCastingFaces v3.0.0 |
| :--- | :--- |
| 肖像 | 1,000 个虚构成年女性身份；无损 1024×1536 摄影棚选角 PNG |
| 角色锁定卡 | 480 张无文字原始图和 480 张带标签的 Texture-v3 图，每个角色各三张 |
| 总览图 | 160 张 JPEG 联系表，每张组合 22 个视图 |
| 评估 | YuNet 六项对齐和 SFace 身份基准测试命令行工具 |
| 工作流 | 可导入的 FLUX + PuLID 和 SDXL + IP-Adapter FaceID Plus V2 ComfyUI 工作流 |

其中 556 张为 `identityVersion: 2`，444 张为 `identityVersion: 1`。v2.1.0 的 160 个旗舰身份保留相同 ID 和版本 2 肖像；其 v2.0.0 锁定卡和总览图保持不变。其余 840 个身份仅提供肖像（`lockCards: null`）。

<a id="quickstart"></a>
## 快速开始

克隆仓库并下载东亚角色组：

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces
python scripts/download.py --heritage east_asian
```

默认 GitHub 来源只下载筛选结果所需的肖像压缩分卷；`--source hf` 可逐个获取选定文件。解压文件会与元数据中的 SHA-256 核对。

```bash
python scripts/download.py --source hf --heritage east_asian --limit 10
python scripts/download.py --assets lock-cards-raw
python scripts/download.py --assets lock-cards-labeled
python scripts/download.py --assets overviews
python scripts/download.py --assets all
python scripts/download.py --lock-cards-only
```

可使用 `--era` 或 `--hair` 进一步筛选；运行 `python scripts/download.py --help` 查看选项。

用 Python 加载 [VibeGenLab/OpenCastingFaces](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) 数据集：

```python
from datasets import load_dataset

dataset = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
item = dataset[0]
print(item["id"], item["identityVersion"], item["heritageGroup"])
print(item["geometry"], item["lockCards"])
item["image"].save(f"{item['id']}.png")
```

可导入的 JSON 文件见 [ComfyUI 工作流](#comfyui-workflows)。

<a id="character-lock-cards"></a>
## 角色锁定卡（每个角色 22 个视图）

![N0601、N0652 和 N1013 的 Texture-v3 角色锁定卡](assets/preview-lock-cards.webp)

每行将一张基础肖像与三张参考图配对。展示包含东亚角色 `N0601`、`N0652` 和欧洲角色 `N1013`。

| `FACE-01` | `BODY-01` | `HAIR-01` |
| :--- | :--- | :--- |
| 8 个头部视图：正面、左右 3/4 面和侧面、微仰/微俯、表情 | 6 个全身视图；约 7.5 头身，170 cm | 8 种发型，供身份参考 |

保持不变的 v2.0.0 集合包含 480 张无文字原始 PNG（`1536×1024`）、480 张带标签 PNG（`FACE-01` 和 `HAIR-01` 为 `1554×1186`；`BODY-01` 为 `1536×1132`），以及 160 张 JPEG 总览图。原始图适用于 LoRA、IP-Adapter、PuLID、Kontext 和多视图训练；带标签图增加了分区标题和角度标签，便于审阅和艺术指导。

<a id="casting-cast--cohort-coverage"></a>
## 角色阵容与分组覆盖

![亚洲角色优先的分组展示](assets/preview-pillars.webp)

完整数据集包含 1,000 个身份：75% 东亚、25% 欧洲／欧亚混合。分组是编辑性描述，并非对真实人群的人口统计分类。

| 分组 | `heritageGroup` | 身份数 |
| :--- | :--- | ---: |
| 东亚 | `east_asian` | 750 (75.0%) |
| 斯拉夫及东欧 | `slavic_eastern_europe` | 100 (10.0%) |
| 1970–80 年代意大利 / 地中海 | `italian_mediterranean` | 55 (5.5%) |
| 1970–80 年代经典西方 | `classic_70s_80s_western` | 71 (7.1%) |
| 欧亚混合 | `eurasian_mixed` | 24 (2.4%) |

<a id="comfyui-workflows"></a>
## ComfyUI 工作流

将工作流 JSON 导入 ComfyUI，并以肖像或锁定卡作为参考：

- [`comfyui-flux-pulid-lookbook.json`](workflows/comfyui-flux-pulid-lookbook.json) — FLUX + PuLID 自然光造型样片。
- [`comfyui-ipadapter-portrait.json`](workflows/comfyui-ipadapter-portrait.json) — SDXL + IP-Adapter FaceID Plus V2 肖像。

<a id="verified-qa--geometry"></a>
## 验证与几何指标

全部 1,000 张肖像使用中性 `#d6dadf` 背景和白色圆领 T 恤。每条记录均含六项实测 YuNet 几何字段；全部肖像的最大 `|headRollDeg|` 为 4.43°，160 个旗舰身份为 2.47°。全部记录的 `proportionFlags` 均为零，并通过 JSON Schema Draft 2020-12 和 PyArrow（1,000 × 16）验证。旧角色组的可选外观标签未逐项检查。

| 锁定图 | 结果 | SFace 余弦相似度中位数 |
| :--- | :--- | ---: |
| `FACE-01` | 160/160 PASS; 范围 `0.7317–0.9344` | `0.8648` |
| `BODY-01` | 160/160 PASS | `0.7905` |
| `HAIR-01` | 160/160 PASS | `0.8285` |

```bash
python scripts/align_casting.py --help
python scripts/eval_identity_sface.py --help
```

这些分数仅描述上述检查，不保证后续生成中的身份一致性。

<a id="dual-hosting"></a>
## 双平台托管

| 托管位置 | 内容 |
| :--- | :--- |
| [GitHub 仓库](https://github.com/joguray821/OpenCastingFaces) | 元数据、模式、预览、脚本、工作流和文档 |
| [GitHub Release v3.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v3.0.0) | 两个各含 500 张肖像的压缩分卷及元数据 |
| [GitHub Release v2.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.0.0) | 原始图（1.07 GB）、带标签图（1.01 GB）及总览图（96 MB） |
| [Hugging Face](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) | 1,000 张肖像及 160 个角色的锁定卡；共 2,128 个文件；使用 `--source hf` |

<a id="metadata-schema"></a>
## 元数据模式

`metadata.jsonl` 的每一行均按 [`schema/metadata.schema.json`](schema/metadata.schema.json) 验证：15 个核心肖像字段及 `lockCards`。示例值仅供说明。

仅有肖像的身份，其 `lockCards` 明确为 `null`。使用 `python scripts/download.py --lock-cards-only` 筛选 160 个旗舰身份。

<details>
<summary>元数据示例和字段字典</summary>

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

| 字段 | 类型 / 格式 | 说明 |
| :--- | :--- | :--- |
| `id` | `string` | 永久角色标识符（`^[A-Za-z0-9][A-Za-z0-9_-]*$`）。 |
| `identityVersion` | `integer >= 1` | 用于追踪身份更新且不破坏向后兼容性的修订号。 |
| `heritageGroup` | `enum` | 可选值：`east_asian`、`slavic_eastern_europe`、`italian_mediterranean`、`classic_70s_80s_western`、`eurasian_mixed`。 |
| `ethnicityRegion` | `tag` | 具体地区描述标签。 |
| `eraAesthetic` | `tag` | 时代与电影造型分类。 |
| `skinFinish` | `tag` | 皮肤质感与妆面描述。 |
| `makeupTier` | `tag` | 编辑风格妆容级别。 |
| `hairColor` | `tag` | 发色标签。 |
| `hairStyle` | `tag` | 发型标签。 |
| `eyeColor` | `tag` | 眼睛颜色标签。 |
| `archetype` | `tag` | 视觉选角原型标签。 |
| `geometry` | `object` | 必需的六项实测几何指标：`iodRatio`、`eyeXRatio`、`eyeYRatio`、`faceHRatio`、`bboxAspectWH`、`headRollDeg`。 |
| `license` | `"CC-BY-4.0"` | 固定数据集许可标识。 |
| `hfFilePath` | `string` | 发布压缩包和 Hugging Face 镜像内摄影棚肖像的相对 `.png` 路径。 |
| `sha256` | 64 位十六进制 | 无损肖像 PNG 的 SHA-256 校验值（`^[a-fA-F0-9]{64}$`）。 |
| `lockCards` | `object` or `null` | Texture-v3 三张角色锁定卡清单：`standard`（`"texture-v3"`）、`overview`（`hfFilePath`、`sha256`）及 `sheets`（`face01`、`body01`、`hair01`，每项包含 `rawPath`、`rawSha256`、`cardPath`、`cardSha256`、`width`、`height`、`sfaceMain`、`sfaceMin`、`status`）。 |

</details>

<a id="releases"></a>
## 发布版本

**v3.0.0** · 1,000 张肖像 · 160 套锁定卡

<details>
<summary>v3.0.0 与 v2.0.0 下载详情</summary>

**v3.0.0**

- `OpenCastingFaces-v3.0.0-portraits-part1-500.zip` — 1.01 GB (`1,011,022,573` bytes), SHA-256 `6043de30a61e44a3e17ea07d6e300962784850cc9f6ac335a844bb58dc056085`
- `OpenCastingFaces-v3.0.0-portraits-part2-500.zip` — 1.14 GB (`1,139,137,061` bytes), SHA-256 `d8ce1e3483929a3b9d3d854d82fb30cf8ed997eaa6cf1ccc1a17a2daed8986e9`
- `metadata.jsonl` — 824 KB (`824,187` bytes), SHA-256 `5234950afe45337c8fd1c05e0a364d38eb31dc9619b4fb428bc763007273de41`
- `OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip` — 1.07 GB
- `OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip` — 1.01 GB
- `OpenCastingFaces-v2.0.0-overviews-160.zip` — 96 MB

下载器从 v2.0.0 获取保持不变的锁定卡压缩包。v1.0.0、v2.0.0 和 v2.1.0 仍可在 GitHub Releases 获取。

</details>

<a id="full-platform"></a>
## 完整 1,500 角色平台

其余 840 个身份的 22 视图锁定卡也可在 [VibeGenLab](https://vibegenlab.com/) 获取；平台共有 1,500 个活跃角色和 4,500+ 套自然光造型样片。

<a id="ethical--synthetic-use-policy"></a>
## 伦理与合成内容使用政策

数据集描绘虚构的合成成年角色。请勿将资产用于冒充、欺骗性身份创建、未经同意的深度伪造、骚扰或其他有害或违法用途。合成图像仍可能与真实人物相似；请独立评估权利和下游用途。

<a id="dual-license"></a>
## 双重许可

- **代码、脚本和 ComfyUI 工作流：**[MIT](LICENSE)。
- **肖像、角色锁定卡和元数据：**[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。署名时请附上 [OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces) 和 [VibeGenLab](https://vibegenlab.com/) 的链接。
