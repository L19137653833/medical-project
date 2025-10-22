import SimpleITK as sitk
import numpy as np
import base64
import io
from PIL import Image

def load_image(file_path: str):
    """
    使用 SimpleITK 加载医学影像（支持 DICOM / NIfTI / NRRD / MHD）
    返回：预览图（base64 PNG）+ 元数据
    """
    image = sitk.ReadImage(file_path)
    array = sitk.GetArrayFromImage(image)  # [z,y,x]

    # 取中间切片作为预览
    z = array.shape[0] // 2
    slice_data = array[z, :, :]

    # 归一化到 0-255
    norm_slice = (slice_data - slice_data.min()) / (slice_data.max() - slice_data.min()) * 255
    norm_slice = norm_slice.astype(np.uint8)

    # 转 PNG -> base64
    pil_img = Image.fromarray(norm_slice)
    buffer = io.BytesIO()
    pil_img.save(buffer, format="PNG")
    img_str = base64.b64encode(buffer.getvalue()).decode("utf-8")

    metadata = {
        "spacing": image.GetSpacing(),
        "origin": image.GetOrigin(),
        "direction": image.GetDirection(),
        "size": image.GetSize(),
    }

    return f"data:image/png;base64,{img_str}", metadata
