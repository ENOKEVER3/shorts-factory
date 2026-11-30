"""Free local concept artwork; no paid service, no automatic design approval."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from .cartoon_production import digest, safe_file
from .util import load_json, save_json

MODEL = "stable-diffusion-v1-5/stable-diffusion-v1-5"
STYLE = ("Original warm colourful hand-painted 2D children's animation concept art, "
         "expressive shapes, coherent perspective, clean readable silhouettes, "
         "no imitation of any existing cartoon, no text, no watermark. ")
NEGATIVE = "photograph, 3d render, watermark, text, logo, horror, violence, blurry, distorted"


def generation_plan(manifest: dict, base: Path, asset_id: str) -> dict:
    if not re.fullmatch(r"[a-z0-9_]+", asset_id):
        raise ValueError("Use a safe episode artwork ID.")
    asset = next((a for a in manifest.get("assets", []) if a.get("id") == asset_id), None)
    if not asset:
        raise ValueError("Choose a known episode artwork ID.")
    if asset.get("approved"):
        raise ValueError("Approved artwork is locked; do not regenerate it.")
    references = []
    if asset["category"] == "character":
        required = [asset]
    elif asset["category"] == "storyboard":
        scene = next((s for s in manifest["scenes"] if s.get("storyboard") == asset_id), None)
        names = scene.get("characters", []) if scene else []
        required = []
        for name in names:
            character = next((a for a in manifest["assets"] if a["id"] == f"character_{name.lower()}"), None)
            if not character:
                raise ValueError(f"Missing character reference: {name}")
            required.append(character)
    else:
        required = []
    for character in required:
        ref = character.get("reference", {})
        if not ref.get("approved") or not ref.get("sha256"):
            raise ValueError(f"Approve the original design reference for {character['name']} first.")
        path = safe_file(base, ref.get("path", ""))
        if not path.is_file() or digest(path) != ref["sha256"]:
            raise ValueError(f"Reference changed or missing: {character['name']}")
        references.append(str(path))
    # Script excerpts can be long; keep prompts within this model's useful context.
    scene = next((s for s in manifest["scenes"] if s.get("storyboard") == asset_id), None)
    detail = asset["brief"] if asset["category"] != "storyboard" else (scene or {}).get("title", asset["name"])
    subject = asset["name"]
    if asset["category"] == "character":
        detail = "character model sheet, front, side, back, three-quarter views; preserve the reference identity"
    prompt = subject + ". " + STYLE + detail[:350]
    if asset["category"] == "background":
        prompt += " Empty environment, no characters, wide landscape composition."
    return {"asset_id": asset_id, "prompt": prompt, "negative_prompt": NEGATIVE,
            "references": references, "model": MODEL,
            "output": f"assets/{asset_id}-draft.png", "approved": False}


def load_pipeline(reference: bool, device: str):
    try:
        import torch
        from diffusers import StableDiffusionPipeline, StableDiffusionImg2ImgPipeline
    except ImportError as exc:
        raise ValueError("Install optional local tools: python3 -m pip install -r requirements-artwork.txt") from exc
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    cls = StableDiffusionImg2ImgPipeline if reference else StableDiffusionPipeline
    # Preserve the supplied safety checker. Never disable it to produce children's art.
    pipeline = cls.from_pretrained(MODEL, torch_dtype=torch.float16 if device == "cuda" else torch.float32)
    if pipeline.safety_checker is None:
        raise ValueError("This model is missing its safety checker; do not generate children's artwork.")
    pipeline = pipeline.to(device)
    pipeline.enable_attention_slicing()
    return pipeline


def generate(manifest: dict, base: Path, asset_id: str, seed: int = 2026, device: str = "auto") -> Path:
    plan = generation_plan(manifest, base, asset_id)
    output = safe_file(base, plan["output"])
    pipeline = load_pipeline(bool(plan["references"]), device)
    from PIL import Image, ImageOps
    import torch
    kwargs = {"prompt": plan["prompt"], "negative_prompt": plan["negative_prompt"],
              "num_inference_steps": 30, "generator": torch.Generator(device="cpu").manual_seed(seed)}
    if plan["references"]:
        # Reference conditioning is approximate. These are drafts, not approved turnaround rigs.
        canvas = Image.new("RGB", (768, 512), "white")
        count = len(plan["references"])
        for i, path in enumerate(plan["references"]):
            with Image.open(path) as image:
                fitted = ImageOps.contain(image.convert("RGB"), (768 // count, 512))
                canvas.paste(fitted, (i * (768 // count), (512 - fitted.height) // 2))
        kwargs.update({"image": canvas, "strength": 0.35})
    else:
        kwargs.update({"width": 768, "height": 512})
    result = pipeline(**kwargs)
    if getattr(result, "nsfw_content_detected", None) and any(result.nsfw_content_detected):
        raise ValueError("Safety checker rejected this draft; no artwork was saved.")
    if not result.images:
        raise ValueError("The local model returned no artwork.")
    output.parent.mkdir(parents=True, exist_ok=True)
    # Upscaling is for review/export convenience, not native high-detail generation.
    result.images[0].resize((3072, 2048), Image.Resampling.LANCZOS).save(output)
    asset = next(a for a in manifest["assets"] if a["id"] == asset_id)
    asset.update({"path": plan["output"], "sha256": digest(output), "approved": False,
                  "license_reviewed": False, "source": f"Local {MODEL}; seed {seed}", "license": ""})
    record = {**plan, "seed": seed, "output_sha256": asset["sha256"],
              "native_size": [768, 512], "export_size": [3072, 2048],
              "note": "AI concept draft; verify identity, detail, model licence and commercial-use rights before approval."}
    save_json(output.with_suffix(".generation.json"), record)
    save_json(base / "episode.json", manifest)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["plan", "generate"])
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--id", required=True)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--device", choices=["auto", "cpu", "mps", "cuda"], default="auto")
    args = parser.parse_args()
    manifest = load_json(args.workspace / "episode.json")
    if not manifest:
        parser.error("Export and extract an Episode Studio workspace first.")
    if args.action == "plan":
        print(json.dumps(generation_plan(manifest, args.workspace, args.id), indent=2))
    else:
        print(generate(manifest, args.workspace, args.id, args.seed, args.device))


if __name__ == "__main__":
    main()