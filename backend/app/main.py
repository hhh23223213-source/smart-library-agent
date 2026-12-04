from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI(
    title="智能图书馆管理系统API",
    description="基于Agent的智能图书推荐与管理系统",
    version="0.1.0"
)

# 跨域配置
origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Accept",
        "Content-Type",
        "Authorization",
    ],
)

@app.get("/")
def root():
    return{
        "message":"欢迎使用智能图书馆管理系统",
        "status":"success"
    }

@app.get("/health")
def health_check():
    return{
        "status":"ok",
        "service":"smart-library-api"
    }

if __name__=="__main__":
    import uvicorn
    uvicorn.run(
        app="main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )