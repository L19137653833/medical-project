import os
from pathlib import Path

class Config:
    # 文件上传
    UPLOAD_FOLDER = Path("data/uploads")   # 指定上传文件的存储路径（自动创建目录）
    ALLOWED_EXTENSIONS = {'.dcm', '.nii', '.nrrd', '.mhd', '.raw'}  # 允许上传的医学影像格式（.dcm, .nii, .nrrd, .mhd, .raw）
    
    # 医学影像
    DEFAULT_MODALITY = "CT"  # 默认模态类型

config = Config()

# 创建上传目录
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)