# backend/utils/converters.py
import os
import numpy as np
import base64
import io
from PIL import Image

def save_npy(array: np.ndarray, volume_id: str, storage_dir: str) -> str:
    """
    将numpy数组保存为.npy文件
    
    参数:
        array: 要保存的numpy数组
        volume_id: 体积数据的唯一标识符
        storage_dir: 存储目录路径
        
    返回:
        str: 保存的文件路径
    """
    path = os.path.join(storage_dir, f"{volume_id}.npy")
    np.save(path, array)
    return path

def load_npy(array_path: str):
    """
    从.npy文件加载numpy数组
    
    参数:
        array_path: .npy文件路径
        
    返回:
        np.ndarray: 加载的numpy数组
    """
    return np.load(array_path)

def load_npy_bytes(arr):
    """
    将numpy数组转换为base64编码的原始字节，用于前端传输
    
    参数:
        arr: 2D numpy数组
        
    返回:
        str: base64编码的字节字符串
    """
    b = arr.tobytes()  # 将数组转换为原始字节
    return base64.b64encode(b).decode("utf-8")  # 编码为base64字符串

def ndarray_to_png_bytes(arr2d):
    """
    将2D numpy数组转换为PNG格式的字节数据（进行归一化处理以便显示）
    
    参数:
        arr2d: 2D numpy数组
        
    返回:
        bytes: PNG格式的图像字节数据
    """
    # 归一化到0-255范围，用于PNG预览
    a = arr2d.astype(float)
    a = a - a.min() if a.max() != a.min() else a  # 确保最小值从0开始
    a = (a / (a.max() + 1e-9) * 255.0).astype('uint8')  # 归一化到0-255，避免除零错误
    
    # 从数组创建PIL图像
    im = Image.fromarray(a)
    
    # 将图像保存到内存缓冲区
    buf = io.BytesIO()
    im.save(buf, format='PNG')
    buf.seek(0)
    
    # 返回PNG字节数据
    return buf.getvalue()