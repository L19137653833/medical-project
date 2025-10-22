# backend/parsers/nrrd_parser.py
import SimpleITK as sitk
import numpy as np

def parse_nrrd_file(file_path: str):
    """
    解析NRRD格式的医学影像文件
    
    参数:
        file_path: NRRD文件路径（.nrrd）
        
    返回:
        tuple: (metadata字典, 三维numpy数组)，其中ndarray形状为(z, y, x)
    """
    # 使用SimpleITK库读取NRRD文件
    image = sitk.ReadImage(file_path)
    
    # 将SimpleITK图像转换为numpy数组，形状为(z, y, x)
    arr = sitk.GetArrayFromImage(image)  # z,y,x
    
    # 获取图像的间距信息（体素尺寸）
    spacing = image.GetSpacing()
    
    # 获取图像的原点坐标（世界坐标系中的起始位置）
    origin = image.GetOrigin()
    
    # 获取图像的方向矩阵（描述图像在空间中的方向）
    direction = image.GetDirection()
    
    # 构建元数据字典，包含图像的各种信息
    metadata = {
        "format": "NRRD",  # 文件格式
        "dimensions": list(arr.shape),  # 图像的维度 [z, y, x]
        "spacing": list(spacing[::-1]) if len(spacing) == 3 else list(spacing),  # 体素间距，转换为(z,y,x)顺序
        "origin": list(origin[::-1]) if len(origin) == 3 else list(origin),  # 原点坐标，转换为(z,y,x)顺序
        "direction": list(direction),  # 方向矩阵
    }
    
    # 返回元数据和图像数据数组
    return metadata, arr