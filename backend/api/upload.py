import os
import uuid
import tempfile
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse

import numpy as np
from parsers.dicom_parser import parse_dicom_series_if_any
from parsers.nifti_parser import parse_nifti_file
from parsers.nrrd_parser import parse_nrrd_file
from parsers.mhd_parser import parse_mhd_file
from services.manager import ImageManager

# 创建 FastAPI 路由，所有端点将以 /upload 为前缀
router = APIRouter()
manager = ImageManager()   # ✅ 全局实例化


@router.post("/upload", summary="上传影像文件")
async def upload(files: List[UploadFile] = File(...)):
    """
    上传医学影像文件，支持 DICOM / NIfTI / NRRD / MHD
    """
    if not files:
        raise HTTPException(status_code=400, detail="没有文件被上传")

    job_id = str(uuid.uuid4())
    tmp_dir = os.path.join(tempfile.gettempdir(), f"upload_{job_id}")
    os.makedirs(tmp_dir, exist_ok=True)

    saved_paths = []
    for f in files:
        filename = os.path.basename(f.filename)
        path = os.path.join(tmp_dir, filename)
        content = await f.read()
        with open(path, "wb") as fh:
            fh.write(content)
        saved_paths.append(path)

    volumes = []

    # --- DICOM 序列 ---
    dicom_volumes = parse_dicom_series_if_any(saved_paths)
    if dicom_volumes:
        for meta, arr in dicom_volumes:
            vol_id = str(uuid.uuid4())
            meta = manager.save_volume(meta, arr, vol_id)  # ✅ 改成实例方法
            volumes.append(meta)
        return JSONResponse({"job_id": job_id, "volumes": volumes})

    # --- 单文件格式 ---
    for path in saved_paths:
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext in (".nii", ".nii.gz"):
                meta, arr = parse_nifti_file(path)
            elif ext == ".nrrd":
                meta, arr = parse_nrrd_file(path)
            elif ext in (".mhd", ".mha"):
                meta, arr = parse_mhd_file(path)
            else:
                raise HTTPException(status_code=400, detail=f"未知格式: {ext}")

            vol_id = str(uuid.uuid4())
            meta = manager.save_volume(meta, arr, vol_id)
            volumes.append(meta)

        except Exception as e:
            volumes.append({"error": f"解析失败: {e}", "path": path})

    return JSONResponse({"job_id": job_id, "volumes": volumes})


@router.get("/volume/{volume_id}/metadata")
def get_metadata(volume_id: str):
    """
    获取体积的元数据
    """
    return manager.load_metadata(volume_id)


@router.get("/volume/{volume_id}/data")
def get_volume_data(volume_id: str):
    """
    获取体积的 numpy 数组
    """
    npy_path = os.path.join("volumes", f"{volume_id}.npy")
    if not os.path.exists(npy_path):
        raise HTTPException(status_code=404, detail="未找到体积数据")
    return FileResponse(
        npy_path,
        media_type="application/octet-stream",
        filename=f"{volume_id}.npy"
    )


@router.get("/volume/{volume_id}/slice")
def get_slice(volume_id: str, axis: str = "axial", index: int = 0):
    """
    获取 2D 切片 (返回 PNG base64)
    """
    return manager.get_slice(volume_id, axis, index)
