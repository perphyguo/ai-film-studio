# -*- coding: utf-8 -*-
"""
ComfyUI_OurModel_Bridge (EP01 · 零额度改造前先落地)

把本机 ComfyUI 的「自家生图模型」接进来：
  - 调 D:/漫剧/03_西厢记/西厢记_红果漫剧/02_制作脚本/nb3_api_gen.py 的 generate_nb3_image()
  - 模型 = gemini-nano-banana-3（与工作流现用生图通道同一个）
  - Key 只从环境变量 GEMINI_API_KEY 或 .env.gemini 读取；本文件不存任何密钥
  - 节点输出 IMAGE（可接 SaveImage / PreviewImage / 后续节点）与 saved_path（字符串）

注意：
  * 每次执行（每次入队）= 一次 API 计费调用；IS_CHANGED 恒为 NaN，不缓存。
  * 导入时不联网、不读 Key；只有真正执行 run() 时才加载 nb3_api_gen。
  * 20261230 首版：文本出图 + 可选 ref_image(IMAGE, 多张取 batch 逐张作为参考图)。
"""

import os
import sys
import time
import shutil
import tempfile
from pathlib import Path

import numpy as np
import torch
from PIL import Image

try:
    import folder_paths  # ComfyUI 运行期可用
except Exception:  # pragma: no cover
    folder_paths = None

NB3_DIR = Path(r"D:\漫剧\03_西厢记\西厢记_红果漫剧\02_制作脚本")


def _load_gen():
    """延迟加载 nb3_api_gen，避免 ComfyUI 启动期任何副作用。"""
    if not NB3_DIR.exists():
        raise RuntimeError(f"nb3_api_gen directory not found: {NB3_DIR}")
    if str(NB3_DIR) not in sys.path:
        sys.path.insert(0, str(NB3_DIR))
    import nb3_api_gen  # noqa: E402
    return nb3_api_gen


class OurModelBridge:
    """自家模型桥接节点：文本(+可选参考图) -> IMAGE。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "aspect_ratio": (["9:16", "16:9", "1:1", "3:4", "4:3"], {"default": "9:16"}),
                "image_size": (["1K", "2K"], {"default": "1K"}),
                "model": (["gemini-nano-banana-3"], {"default": "gemini-nano-banana-3"}),
                "filename_prefix": ("STRING", {"default": "ourmodel_bridge"}),
            },
            "optional": {
                "ref_image": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("image", "saved_path")
    FUNCTION = "run"
    CATEGORY = "api/our_model_bridge"
    OUTPUT_NODE = False

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        # 每次入队都重新调 API（按次计费，不缓存结果）
        return float("nan")

    def run(self, prompt, aspect_ratio="9:16", image_size="1K",
            model="gemini-nano-banana-3", filename_prefix="ourmodel_bridge",
            ref_image=None):
        prompt = (prompt or "").strip()
        if not prompt:
            raise RuntimeError("OurModelBridge: prompt is empty")

        gen = _load_gen()

        if folder_paths is not None:
            out_root = Path(folder_paths.get_output_directory())
        else:
            out_root = Path(tempfile.gettempdir()) / "ourmodel_bridge_out"
        saved_dir = out_root / "our_model_bridge"
        saved_dir.mkdir(parents=True, exist_ok=True)

        safe_prefix = "".join(ch for ch in str(filename_prefix) if ch.isalnum() or ch in "_-") or "ourmodel_bridge"
        stamp = time.strftime("%Y%m%d_%H%M%S") + "_%03d" % (int(time.time() * 1000) % 1000)

        tmpdir = tempfile.mkdtemp(prefix="ourmodel_bridge_")
        try:
            ref_paths = []
            if ref_image is not None:
                arr = ref_image.detach().cpu().numpy() if hasattr(ref_image, "detach") else np.asarray(ref_image)
                if arr.ndim == 3:
                    arr = arr[None, ...]
                for i in range(arr.shape[0]):
                    rgb = (np.clip(arr[i], 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
                    rp = Path(tmpdir) / ("ref_%02d.png" % i)
                    Image.fromarray(rgb).save(rp)
                    ref_paths.append(str(rp))

            tmp_out = Path(tmpdir) / "result.png"
            res = gen.generate_nb3_image(
                prompt=prompt,
                out_path=str(tmp_out),
                aspect_ratio=aspect_ratio,
                image_size=image_size,
                model=model,
                ref_images=ref_paths or None,
            )
            if not res.get("ok"):
                raise RuntimeError("OurModelBridge API failed: %s" % (res.get("error"),))

            saved = saved_dir / ("%s_%s.png" % (safe_prefix, stamp))
            shutil.copyfile(tmp_out, saved)

            im = Image.open(saved).convert("RGB")
            arr = np.asarray(im).astype(np.float32) / 255.0
            tensor = torch.from_numpy(arr)[None, ...]

            usage = res.get("usage") or {}
            info = "%s|size=%s|refs=%d|usage=%s" % (
                saved.as_posix(), res.get("size"), len(ref_paths),
                ",".join("%s=%s" % (k, v) for k, v in sorted(usage.items())) or "n/a",
            )
            print("[OurModelBridge] OK", info, flush=True)
            return (tensor, info)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


NODE_CLASS_MAPPINGS = {
    "OurModelBridge": OurModelBridge,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "OurModelBridge": "Our Model Bridge (NB3)",
}
