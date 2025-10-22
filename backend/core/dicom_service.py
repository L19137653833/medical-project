# core/dicom_service.py
import SimpleITK as sitk
from pathlib import Path
import os

def load_dicom_series(dir_path: str):
    """
    读取 DICOM 文件夹并返回 numpy volume + spacing
    """
    dir_path = Path(dir_path)
    if not dir_path.exists():
        raise FileNotFoundError("DICOM directory not found")

    # 读取 DICOM series
    reader = sitk.ImageSeriesReader()
    series_ids = reader.GetGDCMSeriesIDs(str(dir_path))
    if not series_ids:
        raise FileNotFoundError("No DICOM series found")

    series_file_names = reader.GetGDCMSeriesFileNames(str(dir_path), series_ids[0])
    reader.SetFileNames(series_file_names)
    image = reader.Execute()
    volume = sitk.GetArrayFromImage(image)  # shape: [Z,Y,X]
    spacing = image.GetSpacing()
    orientation = "Axial"  # 默认
    return volume, spacing, orientation
