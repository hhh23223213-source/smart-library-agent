from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import users,auth,categories,books,borrows,face


app=FastAPI(
    title="智能图书馆管理系统API",
    description="基于Agent的智能图书推荐与管理系统",
    version="0.2.0"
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
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router,prefix="/api/v1")
app.include_router(auth.router,prefix="/api/v1")
app.include_router(categories.router, prefix="/api/v1")
app.include_router(books.router,prefix="/api/v1")
app.include_router(borrows.router, prefix="/api/v1")
app.include_router(face.router, prefix="/api/v1")

@app.get("/")
def root():
    return{
        "message":"智能图书馆管理系统 API 正常运行"
    }

@app.get("/health")
def health_check():
    return{
        "status":"ok",
        "service":"smart-library-api"
    }


# uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
# if __name__=="__main__":
#     import uvicorn
#     uvicorn.run(
#         app="main:app",
#         host="127.0.0.1",
#         port=8000,
#         reload=True
#     )