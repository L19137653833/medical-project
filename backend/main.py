from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles


# ✅ 导入上传路由（确保 api 是 package）
from api.upload import router as upload_router
from api.slices import router as slices_router  # 新增导入切片路由

app = FastAPI(title="医学影像上传服务")

# ✅ 设置 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 根据需要可改为指定前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ 挂载上传接口路由，路径为 /api/upload/xxx
app.include_router(upload_router, prefix="/api", tags=["upload", "volume"])

# ✅ 挂载切片接口路由，路径为 /api/slices/xxx
app.include_router(slices_router, prefix="/api", tags=["slices"])

# 挂载静态文件目录，供前端访问影像数据
app.mount("/static/uploads", StaticFiles(directory="data/uploads"), name="uploads")
# ✅ 默认根路径
@app.get("/")
def read_root():
    return {"message": "FastAPI 医学影像平台后端运行中。"}


# ✅ 启动入口
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
