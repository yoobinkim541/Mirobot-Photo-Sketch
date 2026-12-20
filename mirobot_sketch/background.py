"""사진의 배경을 지웁니다. U²-Net (Qin et al., Pattern Recognition 2020)을 onnxruntime으로 돌립니다.

rembg 패키지의 u2net과 같은 모델 파일·전처리·합성이라 결과가 같지만 rembg는 쓰지 않습니다:
rembg 최신판은 기본 모델이 BRIA RMBG 2.0(비상업 라이선스, 사진 한 장에 16초 넘게)으로 바뀌었고,
numba·pymatting 같은 무거운 의존성 때문에 .exe에 넣지 못했습니다. onnxruntime은 이미 필수 의존성입니다.
가중치(약 170MB)는 저장소에 넣지 않고, 처음 쓸 때 rembg의 GitHub Releases에서 내려받아
SHA256을 확인한 뒤 캐시 폴더(paths.cache_dir()/models)에 둡니다.
원본: https://github.com/xuebinqin/U-2-Net (Apache License 2.0)
"""

import io
import threading

import numpy as np
from PIL import Image, ImageOps

from . import models

MODEL_NAME = "u2net.onnx"
MODEL_URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx"
MODEL_SHA256 = "8d10d2f3bb75ae3b6d527c77944fc5e7dcd94b29809d47a739a7a728a912b491"
INPUT_SIDE = 320                  # 모델 입력 크기 (정사각형으로 늘려 넣음)
MEAN = (0.485, 0.456, 0.406)      # ImageNet 정규화 (학습 때와 같게)
STD = (0.229, 0.224, 0.225)

_session = None
_lock = threading.Lock()


class BackgroundUnavailable(RuntimeError):
    """배경 제거 모델을 쓸 수 없음 (onnxruntime 없음, 내려받기 실패, 파일 손상)."""


def _load():
    """모델 세션 (한 번만 만듦: 읽기가 사진 한 장 처리보다 오래 걸림). 잠금은 미리 계산과 본 계산이
    동시에 처음 부를 때 170MB를 두 번 내려받거나 읽지 않게."""
    global _session
    with _lock:
        if _session is None:
            try:
                import onnxruntime as ort
            except ImportError:
                raise BackgroundUnavailable("onnxruntime이 설치되어 있지 않습니다.") from None
            try:
                path = models.fetch(MODEL_NAME, MODEL_URL, MODEL_SHA256, "배경 제거 모델")
            except models.ModelUnavailable as e:
                raise BackgroundUnavailable(f"{e} 배경 제거를 끄면 그대로 그릴 수 있습니다.") from None
            _session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
        return _session


def foreground_mask(img):
    """PIL 이미지의 전경 마스크 (같은 크기의 L 이미지, 255 = 남길 부분)."""
    session = _load()
    px = np.asarray(img.convert("RGB").resize((INPUT_SIDE, INPUT_SIDE), Image.Resampling.LANCZOS))
    levels = np.arange(256, dtype=np.float64) / max(int(px.max()), 1)   # 가장 밝은 값이 1이 되게
    tensor = np.empty((1, 3, INPUT_SIDE, INPUT_SIDE), np.float32)
    for c in range(3):
        tensor[0, c] = ((levels - MEAN[c]) / STD[c]).astype(np.float32)[px[:, :, c]]
    pred = session.run(None, {session.get_inputs()[0].name: tensor})[0][0, 0]
    lo, hi = float(pred.min()), float(pred.max())
    pred = (pred - lo) / max(hi - lo, 1e-6)
    mask = Image.fromarray((pred.clip(0, 1) * 255).astype(np.uint8))
    return mask.resize(img.size, Image.Resampling.LANCZOS)


def on_white(data):
    """이미지 파일 내용(bytes) → 배경을 지우고 흰 바탕에 합성한 RGB 배열 (EXIF 회전 반영)."""
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
    if img.mode.startswith("I;16"):   # 16비트 흑백: 8비트로 자르면 밝은 곳이 하얗게 날아가 윗바이트를 씀
        img = Image.fromarray((np.asarray(img) >> 8).astype(np.uint8))
    # 남길 부분만 투명 바탕에 옮긴 뒤 흰 바탕에 얹음 (rembg와 같은 합성: 가장자리 반투명 픽셀이 같은 값)
    cutout = Image.composite(img, Image.new("RGBA", img.size, 0), foreground_mask(img))
    white = Image.new("RGBA", img.size, (255, 255, 255, 255))
    return np.array(Image.alpha_composite(white, cutout.convert("RGBA")).convert("RGB"))
