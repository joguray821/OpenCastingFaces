"""Usage: python openai_consistent_portrait.py reference.png outfit.png"""
import argparse
import base64
import os
from pathlib import Path

from openai import OpenAI

PROMPT = (
    "Using the supplied gray-background portrait as a reference, create a full-body "
    "photograph of the same fictional adult. Preserve their facial identity. Dress "
    "them in a casual knit top and trousers, with natural window light and realistic "
    "fabric and skin texture."
)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output file")
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    with args.reference.open("rb") as image:
        result = client.images.edit(
            model="gpt-image-2.5-sunburst", image=image, prompt=PROMPT,
            size="1024x1536", output_format="png",
        )
    args.output.write_bytes(base64.b64decode(result.data[0].b64_json))
