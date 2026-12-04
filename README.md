
# 基于 Agent 的智能图书推荐与管理系统

## 1. 项目简介

本项目是本科毕业设计项目，采用前后端分离架构。

系统包含：
- 用户管理
- 图书管理
- 图书借阅与归还
- OpenCV + face_recognition 人脸识别
- 双路个性化图书推荐
- Agent 智能体
- RAG 规章制度问答
- 管理端数据统计

## 2. 技术栈

### 前端
- Vue 3
- Vite
- Element Plus
- Vue Router
- Pinia
- Axios

### 后端
- Python 3.11
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic

### 数据库
- MySQL 8

### 人脸识别
- OpenCV
- face_recognition
- dlib

### 智能体
- LangGraph
- 大模型 API
- Chroma

## 3. 项目目录

- backend：后端代码
- frontend：前端代码
- docs：项目文档
- data：本地数据

## 4. 后端启动

进入 backend：

    cd backend

激活虚拟环境：

    .\.venv\Scripts\Activate.ps1

安装依赖：

    pip install -r requirements.txt

启动服务：

    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

后端地址：

    http://127.0.0.1:8000

Swagger：

    http://127.0.0.1:8000/docs

## 5. 前端启动

进入 frontend：

    cd frontend

安装依赖：

    npm install

启动项目：

    npm run dev

前端地址：

    http://localhost:5173

生产构建：

    npm run build

## 6. 当前开发进度

阶段一：基础框架搭建与前后端通信。

后续逐步增加数据库、用户认证、
图书借还、人脸识别、推荐算法与 Agent。
