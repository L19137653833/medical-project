# core/nifti_service.py
import SimpleITK as sitk
from pathlib import Path

def load_nifti_nrrd_mhd(file_path: str):
    """
    读取 NIfTI (.nii/.nii.gz), NRRD, MHD 文件
    返回 numpy volume + spacing + orientation
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError("File not found")

    image = sitk.ReadImage(str(file_path))
    volume = sitk.GetArrayFromImage(image)
    spacing = image.GetSpacing()
    orientation = "Axial"  # 默认
    return volume, spacing, orientation
