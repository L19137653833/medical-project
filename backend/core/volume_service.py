# core/volume_service.py
from pathlib import Path
from core.dicom_service import load_dicom_series
from core.nifti_service import load_nifti_nrrd_mhd

def get_volume_data(study_id: str):
    """
    根据 study_id 自动识别并解析 volume
    """
    study_dir = Path("data/uploads") / study_id
    if not study_dir.exists():
        raise FileNotFoundError("Study not found")

    file_list = sorted([f for f in study_dir.rglob("*") if f.is_file()])
    if not file_list:
        raise FileNotFoundError("No files found")

    first_file = file_list[0].name.lower()

    if first_file.endswith(".dcm") or first_file == "":
        volume, spacing, orientation = load_dicom_series(str(study_dir))
    elif first_file.endswith((".nii", ".nii.gz", ".nrrd", ".mhd")):
        volume, spacing, orientation = load_nifti_nrrd_mhd(str(file_list[0]))
    else:
        raise ValueError("Unsupported file type")

    return volume, spacing, orientation
