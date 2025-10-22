from fastapi import APIRouter, Query
from services.manager import ImageManager

router = APIRouter()
manager = ImageManager()

@router.get("/get-slice")
def get_slice(
    volume_id: str = Query(..., description="卷ID"),
    axis: str = Query(..., description="切片方向：axial/coronal/sagittal"),
    index: int = Query(..., description="切片索引")
):
    """
    获取指定方向和索引的切片，并返回 PNG base64 编码
    """
    slice_data = manager.get_slice(volume_id, axis, index)

    return {
        "axis": slice_data["axis"],
        "index": slice_data["index"],
        "shape": slice_data["shape"],
        "dtype": slice_data["dtype"],
        "png_base64": slice_data["png_base64"],  # ✅ 字段保持一致
    }
