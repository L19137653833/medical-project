import os
import uuid
from pathlib import Path
from typing import List

UPLOAD_DIR = Path("data/uploads")

def save_files(files: List[tuple]) -> List[dict]:
    """
    保存上传的文件
    :param files: [(filename, file_bytes), ...]
    :return: [{"id": xxx, "filename": xxx, "path": xxx}]
    """
    results = []
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    for filename, content in files:
        file_id = str(uuid.uuid4())
        ext = Path(filename).suffix.lower()
        save_path = UPLOAD_DIR / f"{file_id}{ext}"

        with open(save_path, "wb") as f:
            f.write(content)

        results.append({
            "id": file_id,
            "filename": filename,
            "path": str(save_path)
        })

    return results
