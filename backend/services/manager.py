import os
import json
import numpy as np
from PIL import Image
import base64
from io import BytesIO


def _sanitize_meta(meta):
    """
    递归清理 numpy 类型，转成 Python 内置类型，保证 JSON 可序列化
    """
    def convert(v):
        if isinstance(v, (np.generic,)):  # numpy.float32 / int32
            return v.item()
        elif isinstance(v, np.ndarray):
            return v.tolist()
        elif isinstance(v, (list, tuple)):
            return [convert(x) for x in v]
        elif isinstance(v, dict):
            return {k: convert(x) for k, x in v.items()}
        return v
    return {k: convert(v) for k, v in meta.items()}


class ImageManager:
    def __init__(self, base_dir="volumes"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def save_volume(self, meta: dict, arr: np.ndarray, volume_id: str):
        """
        保存 numpy 数组 + 元数据
        """
        npy_path = os.path.join(self.base_dir, f"{volume_id}.npy")
        np.save(npy_path, arr)

        # 清理 meta，确保 JSON 兼容
        meta = _sanitize_meta(meta)

        meta_path = os.path.join(self.base_dir, f"{volume_id}.json")
        with open(meta_path, "w") as f:
            json.dump(meta, f)

        # 扩展元数据
        meta["volume_id"] = volume_id
        meta["shape"] = arr.shape
        meta["dtype"] = str(arr.dtype)
        return meta

    def load_volume(self, volume_id: str):
        """
        加载 numpy 数组
        """
        npy_path = os.path.join(self.base_dir, f"{volume_id}.npy")
        if not os.path.exists(npy_path):
            raise FileNotFoundError(f"Volume {volume_id} not found")
        return np.load(npy_path)

    def load_metadata(self, volume_id: str):
        """
        加载元数据
        """
        meta_path = os.path.join(self.base_dir, f"{volume_id}.json")
        if not os.path.exists(meta_path):
            return {}
        with open(meta_path, "r") as f:
            return json.load(f)

    def get_slice(self, volume_id: str, axis: str, index: int):
        """
        根据 axis + index 获取 2D 切片，并返回 base64 PNG
        """
        volume = self.load_volume(volume_id)

        if axis == "axial":
            slice_2d = volume[index, :, :]
        elif axis == "coronal":
            slice_2d = volume[:, index, :]
        elif axis == "sagittal":
            slice_2d = volume[:, :, index]
        else:
            raise ValueError(f"Invalid axis: {axis}")

        # 归一化到 [0, 255]
        slice_min, slice_max = slice_2d.min(), slice_2d.max()
        if slice_max > slice_min:
            slice_norm = (slice_2d - slice_min) / (slice_max - slice_min) * 255
        else:
            slice_norm = np.zeros_like(slice_2d)

        slice_uint8 = slice_norm.astype(np.uint8)

        # 转为 PNG base64
        img = Image.fromarray(slice_uint8, mode="L")
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        img_bytes = buffered.getvalue()
        img_base64 = base64.b64encode(img_bytes).decode("utf-8")

        return {
            "axis": axis,
            "index": index,
            "shape": slice_2d.shape,
            "dtype": str(slice_2d.dtype),
            "png_base64": img_base64,
        }
