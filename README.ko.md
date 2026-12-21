<div align="center">

# OpenCastingFaces

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어**

실제 카메라로 촬영한 스튜디오 스타일의 합성 성인 여성 캐스팅 인물 이미지, 22개 뷰의 캐릭터 락 카드와 정체성 평가 도구를 제공합니다. 아시아 중심부터 글로벌 캐릭터까지 일관성을 유지하는 작업에 활용할 수 있습니다.

[![Release](https://img.shields.io/badge/release-v2.1.0-blue)](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.1.0)
[![Identities and views](https://img.shields.io/badge/identities-160%20%C2%B7%203%2C520%2B%20views-blue)](#at-a-glance)
[![Code license](https://img.shields.io/badge/code-MIT-green)](LICENSE)
[![Data license](https://img.shields.io/badge/data-CC%20BY%204.0-green)](https://creativecommons.org/licenses/by/4.0/)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-VibeGenLab%2FOpenCastingFaces-yellow)](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces)
[![Platform](https://img.shields.io/badge/platform-VibeGenLab-purple)](https://vibegenlab.com/ko/)

[빠른 시작](#quickstart) · [락 카드](#character-lock-cards) · [ComfyUI 워크플로](#comfyui-workflows) · [검증 및 기하 지표](#verified-qa--geometry) · [Hugging Face 전체 데이터셋](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) · [전체 1,500 캐릭터 플랫폼](#full-platform)

![OpenCastingFaces v2.1.0](assets/preview-matrix.webp)

</div>

<a id="at-a-glance"></a>
## 한눈에 보기

| | OpenCastingFaces v2.1.0 |
| :--- | :--- |
| 인물 이미지 | 합성 성인 여성 정체성 160개, 85mm DSLR 다큐멘터리 스튜디오 플래시 스타일의 무손실 1024×1536 PNG |
| 캐릭터 락 카드 | 텍스트 없는 원본 시트 480장과 라벨이 있는 Texture-v3 시트 480장, 캐릭터당 각각 3장 |
| 전체 보기 | 각각 22개 뷰를 결합한 JPEG 콘택트 시트 160장 |
| 평가 | YuNet 5차원 정렬 및 SFace 정체성 벤치마크 CLI 도구 |
| 워크플로 | 가져올 수 있는 FLUX + PuLID 및 SDXL + IP-Adapter FaceID Plus V2 ComfyUI 워크플로 |

160개 정체성은 모두 `identityVersion: 2`입니다. v2.1.0에서 인물 이미지 130장을 다시 촬영하고 v2 정체성 30개를 유지했습니다. v2.0.0 락 카드와 전체 보기는 변경되지 않았습니다.

<a id="quickstart"></a>
## 빠른 시작

저장소를 복제하고 동아시아 그룹을 다운로드하세요.

```bash
git clone https://github.com/joguray821/OpenCastingFaces.git
cd OpenCastingFaces
python scripts/download.py --heritage east_asian
```

기본 GitHub 소스는 인물 이미지 압축 파일 전체를 다운로드한 후 일치하는 파일을 선택합니다. `--source hf`를 사용하면 선택한 파일을 개별적으로 가져옵니다. 압축을 푼 모든 파일은 메타데이터의 SHA-256과 대조합니다.

```bash
python scripts/download.py --source hf --heritage east_asian --limit 10
python scripts/download.py --assets lock-cards-raw
python scripts/download.py --assets lock-cards-labeled
python scripts/download.py --assets overviews
python scripts/download.py --assets all
```

`--era` 또는 `--hair`로 추가 필터링할 수 있습니다. 옵션은 `python scripts/download.py --help`로 확인하세요.

Python으로 [VibeGenLab/OpenCastingFaces](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) 데이터셋을 불러옵니다.

```python
from datasets import load_dataset

dataset = load_dataset("VibeGenLab/OpenCastingFaces", split="train")
item = dataset[0]
print(item["id"], item["identityVersion"], item["heritageGroup"])
print(item["geometry"], item["lockCards"]["standard"])
item["image"].save(f"{item['id']}.png")
```

가져올 수 있는 JSON 파일은 [ComfyUI 워크플로](#comfyui-workflows)를 참고하세요.

<a id="character-lock-cards"></a>
## 캐릭터 락 카드 (캐릭터당 22개 뷰)

![N0601, N0652, N1013의 Texture-v3 캐릭터 락 카드](assets/preview-lock-cards.webp)

각 행은 기본 인물 이미지와 참조 시트 3장을 짝지었습니다. 동아시아 캐릭터 `N0601`, `N0652`와 유럽 캐릭터 `N1013`을 소개합니다.

| `FACE-01` | `BODY-01` | `HAIR-01` |
| :--- | :--- | :--- |
| 머리 8개 뷰: 정면, 좌우 3/4 및 측면, 약간 위/아래, 표정 | 전신 6개 뷰, 약 7.5등신, 170 cm | 정체성 참조용 헤어스타일 8종 |

변경되지 않은 v2.0.0 세트에는 텍스트 없는 원본 PNG 480장(`1536×1024`), 라벨 PNG 480장(`FACE-01`과 `HAIR-01`은 `1554×1186`, `BODY-01`은 `1536×1132`), 전체 보기 JPEG 160장이 포함됩니다. 원본 시트는 LoRA, IP-Adapter, PuLID, Kontext 및 다중 뷰 학습에 적합하며, 라벨 시트에는 검토와 아트 디렉션을 위한 패널 제목 및 각도 라벨이 추가되어 있습니다.

<a id="casting-cast--cohort-coverage"></a>
## 캐릭터 구성과 그룹 범위

![아시아 중심 그룹 소개](assets/preview-pillars.webp)

소개 이미지는 아시아 중심 워크플로에 중점을 둡니다. 다운로드 가능한 전체 데이터셋은 다음 160개 정체성으로 구성됩니다. 그룹은 편집상의 설명이며 실제 사람에 대한 인구통계학적 분류가 아닙니다.

| 그룹 | `heritageGroup` | 정체성 수 |
| :--- | :--- | ---: |
| 동아시아 | `east_asian` | 64 |
| 슬라브 및 동유럽 | `slavic_eastern_europe` | 40 |
| 1970~80년대 이탈리아 / 지중해 | `italian_mediterranean` | 24 |
| 1970~80년대 클래식 서양 | `classic_70s_80s_western` | 24 |
| 유라시아 혼합 | `eurasian_mixed` | 8 |

<a id="comfyui-workflows"></a>
## ComfyUI 워크플로

워크플로 JSON을 ComfyUI로 가져와 인물 이미지나 락 카드를 참조로 사용하세요.

- [`comfyui-flux-pulid-lookbook.json`](workflows/comfyui-flux-pulid-lookbook.json) — FLUX + PuLID 자연광 룩북.
- [`comfyui-ipadapter-portrait.json`](workflows/comfyui-ipadapter-portrait.json) — SDXL + IP-Adapter FaceID Plus V2 인물 이미지.

<a id="verified-qa--geometry"></a>
## 검증 및 기하 지표

무손실 인물 이미지 160장은 중립적인 `#d6dadf` 배경과 골지 조직의 두꺼운 면 소재 흰색 크루넥 티셔츠를 사용합니다. 모두 YuNet 5차원 정렬(`iodRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, 머리 기울기)을 통과했습니다. 측정된 `|headRollDeg| <= 2.47°`는 허용치 `<= 2.5°` 이내입니다.

다시 촬영한 인물 이미지 130장의 앵커 대비 SFace 코사인 유사도 중앙값은 `0.8744`입니다. 인물 이미지 `12,720`쌍의 원본 해상도 SFace 코사인 유사도 최댓값은 `0.7680`입니다.

| 락 시트 | 결과 | SFace 코사인 유사도 중앙값 |
| :--- | :--- | ---: |
| `FACE-01` | 160/160 PASS; 범위 `0.7317–0.9344` | `0.8648` |
| `BODY-01` | 160/160 PASS | `0.7905` |
| `HAIR-01` | 160/160 PASS | `0.8285` |

```bash
python scripts/align_casting.py --help
python scripts/eval_identity_sface.py --help
```

이 점수는 명시된 검사의 결과이며 이후 생성물에서 정체성 일관성을 보장하지 않습니다.

<a id="dual-hosting"></a>
## 두 곳에서 호스팅

| 호스트 | 내용 |
| :--- | :--- |
| [GitHub 저장소](https://github.com/joguray821/OpenCastingFaces) | 메타데이터, 스키마, 미리보기, 스크립트, 워크플로 및 문서 |
| [GitHub Release v2.1.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.1.0) | 인물 이미지 압축 파일, 347 MB (`363,933,022`바이트) |
| [GitHub Release v2.0.0](https://github.com/joguray821/OpenCastingFaces/releases/tag/v2.0.0) | 원본 시트(1.07 GB), 라벨 시트(1.01 GB), 전체 보기(96 MB) |
| [Hugging Face](https://huggingface.co/datasets/VibeGenLab/OpenCastingFaces) | 전체 데이터셋 미러, `--source hf` 사용 |

<a id="metadata-schema"></a>
## 메타데이터 스키마

`metadata.jsonl`의 각 행은 [`schema/metadata.schema.json`](schema/metadata.schema.json)에 따라 검증됩니다. 핵심 인물 필드 15개와 `lockCards`로 구성됩니다. 예시 값은 설명용입니다.

<details>
<summary>메타데이터 예시와 필드 사전</summary>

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

| 필드 | 유형 / 형식 | 설명 |
| :--- | :--- | :--- |
| `id` | `string` | 영구 캐릭터 식별자 (`^[A-Za-z0-9][A-Za-z0-9_-]*$`). |
| `identityVersion` | `integer >= 1` | 하위 호환성을 유지하면서 정체성 업데이트를 추적하는 개정 번호. |
| `heritageGroup` | `enum` | `east_asian`, `slavic_eastern_europe`, `italian_mediterranean`, `classic_70s_80s_western`, `eurasian_mixed` 중 하나. |
| `ethnicityRegion` | `tag` | 구체적인 지역 설명 태그. |
| `eraAesthetic` | `tag` | 시대와 영화적 스타일 분류. |
| `skinFinish` | `tag` | 피부 질감과 마감 설명. |
| `makeupTier` | `tag` | 에디토리얼 메이크업 수준. |
| `hairColor` | `tag` | 머리색 태그. |
| `hairStyle` | `tag` | 헤어스타일 태그. |
| `eyeColor` | `tag` | 눈동자 색 태그. |
| `archetype` | `tag` | 시각적 캐스팅 원형 태그. |
| `geometry` | `object` | 필수 5차원 정렬 지표: `iodRatio`, `eyeXRatio`, `eyeYRatio`, `faceHRatio`, `bboxAspectWH`, `headRollDeg`. |
| `license` | `"CC-BY-4.0"` | 고정된 데이터셋 라이선스 식별자. |
| `hfFilePath` | `string` | 릴리스 압축 파일과 Hugging Face 미러 안의 스튜디오 인물 이미지 상대 `.png` 경로. |
| `sha256` | 64자리 16진수 | 무손실 인물 PNG의 SHA-256 체크섬 (`^[a-fA-F0-9]{64}$`). |
| `lockCards` | `object` | Texture-v3 3장 구성 캐릭터 락 카드 매니페스트: `standard` (`"texture-v3"`), `overview` (`hfFilePath`, `sha256`), `sheets` (`face01`, `body01`, `hair01`, 각각 `rawPath`, `rawSha256`, `cardPath`, `cardSha256`, `width`, `height`, `sfaceMain`, `sfaceMin`, `status` 포함). |

</details>

<a id="releases"></a>
## 릴리스

**v2.1.0**은 인물 이미지를 업데이트하며 **v2.0.0**은 변경되지 않은 락 카드와 전체 보기를 제공합니다.

<details>
<summary>v2.1.0 및 v2.0.0 릴리스 상세와 압축 파일</summary>

**v2.1.0:** 인물 이미지 130장을 정체성 버전 1에서 2로 다시 촬영하고 v2 정체성 30개를 유지했습니다. ID와 그룹 분포는 그대로입니다. 메타데이터에는 갱신된 기하 지표와 SHA-256, `skinFinish: "natural_clear"`, `makeupTier: "refined_daily"` 또는 `"classic_editorial"`이 기록됩니다.

- `OpenCastingFaces-v2.1.0-portraits-160.zip` — 347 MB (`363,933,022` 바이트)
- SHA-256: `cc07f6ea00905fee871ed8e49cdc166c47dc28eec56d9755b9986ff19396b513`

**v2.0.0:** 3장 구성 Texture-v3 카드, 원본 및 라벨 형식, 22개 뷰 전체 보기를 도입했습니다. 시트 480장은 YuNet + SFace 검증과 시각 감사를 통과했습니다. 기존 최상위 메타데이터 필드 15개는 유지되었습니다.

- `OpenCastingFaces-v2.0.0-lock-cards-raw-480.zip` — 1.07 GB
- `OpenCastingFaces-v2.0.0-lock-cards-labeled-480.zip` — 1.01 GB
- `OpenCastingFaces-v2.0.0-overviews-160.zip` — 96 MB

다운로더는 각 압축 파일에 해당하는 릴리스를 사용합니다. 이전 v1.0.0과 v2.0.0 에셋도 GitHub Releases에서 계속 이용할 수 있습니다.

</details>

<a id="full-platform"></a>
## 전체 1,500 캐릭터 플랫폼

[VibeGenLab](https://vibegenlab.com/ko/)에서 사용 가능한 가상 캐릭터 1,500명, 자연광 룩북 4,500개, Texture-v3 캐릭터 락 카드 4,500장(캐릭터당 3장)을 살펴보고 스튜디오 워크플로도 선택할 수 있습니다.

<a id="ethical--synthetic-use-policy"></a>
## 윤리 및 합성 콘텐츠 사용 정책

이 데이터셋은 가상의 합성 성인 캐릭터를 묘사합니다. 사칭, 기만적인 신원 생성, 동의 없는 딥페이크, 괴롭힘 및 기타 유해하거나 불법적인 목적으로 에셋을 사용하지 마세요. 합성 이미지도 실제 사람과 닮을 수 있으므로 권리와 후속 용도를 독립적으로 평가하세요.

<a id="dual-license"></a>
## 이중 라이선스

- **코드, 스크립트 및 ComfyUI 워크플로:** [MIT](LICENSE).
- **인물 이미지, 캐릭터 락 카드 및 메타데이터:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 출처 표기에 [OpenCastingFaces](https://github.com/joguray821/OpenCastingFaces)와 [VibeGenLab](https://vibegenlab.com/ko/) 링크를 포함하세요.
