# backend/parsers/dicom_parser.py
import os
import SimpleITK as sitk
import numpy as np
import pydicom
from typing import List, Tuple

def parse_dicom_directory(dir_path: str):
    """
    使用SimpleITK读取dir_path下的DICOM序列并返回元数据 + numpy数组。
    返回元数据字典和形状为(z, y, x)的ndarray
    """
    reader = sitk.ImageSeriesReader()
    series_ids = reader.GetGDCMSeriesIDs(dir_path)
    volumes = []
    if not series_ids:
        # 可能是没有序列ID的单文件DICOM
        # 尝试直接读取文件
        image = sitk.ReadImage(dir_path)
        arr = sitk.GetArrayFromImage(image)
        spacing = image.GetSpacing()
        origin = image.GetOrigin()
        direction = image.GetDirection()
        meta = {
            "format": "DICOM",
            "dimensions": list(arr.shape),
            "spacing": list(spacing[::-1]) if len(spacing) == 3 else list(spacing),
            "origin": list(origin[::-1]) if len(origin) == 3 else list(origin),
            "direction": list(direction),
        }
        return [(meta, arr)]
    for sid in series_ids:
        file_names = reader.GetGDCMSeriesFileNames(dir_path, sid)
        reader.SetFileNames(list(file_names))
        image = reader.Execute()
        arr = sitk.GetArrayFromImage(image)  # 形状 z,y,x
        spacing = image.GetSpacing()  # (x,y,z)
        origin = image.GetOrigin()
        direction = image.GetDirection()
        meta = {
            "format": "DICOM",
            "series_id": sid,
            "num_files": len(file_names),
            "dimensions": list(arr.shape),
            # 我们将间距标准化为(z,y,x)顺序以保持一致性
            "spacing": [spacing[2], spacing[1], spacing[0]] if len(spacing) == 3 else list(spacing),
            "origin": list(origin[::-1]) if len(origin) == 3 else list(origin),
            "direction": list(direction),
        }
        volumes.append((meta, arr))
    return volumes

def parse_dicom_series_if_any(file_paths: List[str]):
    """
    检测提供的文件列表是否包含DICOM序列。
    如果是，将文件写入每个序列的临时文件夹并返回(meta, arr)列表。
    否则返回空列表[]。
    """
    # 通过文件内容检测DICOM - 检查偏移量128处的'DICM'或尝试pydicom读取
    dicom_files = []
    for p in file_paths:
        try:
            with open(p, "rb") as fh:
                head = fh.read(132)
                if len(head) > 132 and head[128:132] == b"DICM":
                    dicom_files.append(p)
                else:
                    # 尝试轻量级pydicom.dcmread
                    try:
                        d = pydicom.dcmread(p, stop_before_pixels=True, force=False)
                        if hasattr(d, "SOPInstanceUID") or hasattr(d, "PixelData"):
                            dicom_files.append(p)
                    except Exception:
                        pass
        except Exception:
            pass

    if not dicom_files:
        return []

    # 创建临时目录并复制所有dicom文件
    import shutil, tempfile
    tmpdir = tempfile.mkdtemp(prefix="dicom_")
    for src in dicom_files:
        dst = os.path.join(tmpdir, os.path.basename(src))
        shutil.copy(src, dst)

    return parse_dicom_directory(tmpdir)