"""Candidate open-weight video models for the isolated Pip & Pop engine.

Facts here are *claims to verify* against actual HF model cards before use,
not accepted facts. Every candidate starts verified=False.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class CandidateModel:
    name: str
    display_name: str
    architecture: str
    native_i2v: bool
    weights_licence_claim: str
    code_licence_claim: str
    claimed_fits_16gb_t4: bool
    default_clip_seconds: float
    verified: bool
    verification_notes: str

CANDIDATES: dict[str, CandidateModel] = {
    "ltx-video-2b-distilled": CandidateModel(
        name="ltx-video-2b-distilled",
        display_name="LTX-Video 2B (Distilled / Fast)",
        architecture="DiT (Lightricks)",
        native_i2v=True,
        weights_licence_claim="OpenRAIL-M or bespoke research licence (NOT plain Apache-2.0)",
        code_licence_claim="Apache-2.0",
        claimed_fits_16gb_t4=True,
        default_clip_seconds=5.0,
        verified=False,
        verification_notes=(
            "Exact checkpoint licence, FP8 quantization requirement and Kaggle T4 "
            "fit are claimed but not yet verified against HF card."
        ),
    ),
    "wan-2.1-i2v": CandidateModel(
        name="wan-2.1-i2v",
        display_name="Wan 2.1 I2V (14B or VACE quantized)",
        architecture="Wan Diffusion Transformer",
        native_i2v=True,
        weights_licence_claim="Apache-2.0 claim to verify",
        code_licence_claim="Apache-2.0",
        claimed_fits_16gb_t4=False,
        default_clip_seconds=5.0,
        verified=False,
        verification_notes=(
            "Wan 2.1 1.3B is T2V only; native I2V is 14B which requires offload/quantization "
            "to fit 16GB VRAM on Kaggle T4. Claimed fit not verified."
        ),
    ),
    "cogvideox-5b-i2v": CandidateModel(
        name="cogvideox-5b-i2v",
        display_name="CogVideoX-5B-I2V",
        architecture="CogVideoX (THUDM)",
        native_i2v=True,
        weights_licence_claim="CogVideoX licence (research/commercial tier)",
        code_licence_claim="Apache-2.0",
        claimed_fits_16gb_t4=True,
        default_clip_seconds=6.0,
        verified=False,
        verification_notes="Needs torch_dtype=torch.bfloat16 + CPU offload to fit 16GB VRAM.",
    ),
}

def clip_seconds(model_name: str) -> float:
    return CANDIDATES.get(model_name, CANDIDATES["ltx-video-2b-distilled"]).default_clip_seconds
