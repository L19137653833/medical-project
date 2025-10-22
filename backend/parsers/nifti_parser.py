# backend/parsers/nifti_parser.py
import nibabel as nib
import numpy as np
from typing import Tuple

def parse_nifti_file(file_path: str):
    """
    解析NIfTI格式的医学影像文件
    
    参数:
        file_path: NIfTI文件路径（.nii 或 .nii.gz）
        
    返回:
        tuple: (metadata字典, 三维numpy数组)，其中ndarray形状为(z, y, x)
    """
    # 使用nibabel库加载NIfTI文件
    img = nib.load(file_path)
    
    # 获取图像数据，指定数据类型为float32以确保一致性
    data = img.get_fdata(dtype=np.float32)
    
    # nibabel默认返回形状为(x,y,z)的数组 — 转换为(z,y,x)顺序
    if data.ndim == 3:
        # 对3D数据进行转置，从(x,y,z)变为(z,y,x)
        arr = np.transpose(data, (2,1,0))
        dims = list(arr.shape)
    else:
        # 处理4D数据（包含时间维度t）- 这里我们取第一个时间点或进行降维
        arr = np.transpose(data[...,0], (2,1,0)) if data.ndim == 4 else np.transpose(data, (2,1,0))
        dims = list(arr.shape)
    
    # 获取体素间距信息（zooms）
    zooms = img.header.get_zooms()
    
    # 构建元数据字典
    metadata = {
        "format": "NIfTI",  # 文件格式
        "dimensions": dims,  # 图像维度 [z, y, x]
        "spacing": list(zooms[::-1]) if len(zooms) >= 3 else list(zooms),  # 体素间距，转换为(z,y,x)顺序
        "affine": img.affine.tolist()  # 仿射变换矩阵，用于坐标转换
    }
    
    # 返回元数据和图像数据数组
    return metadata, arr