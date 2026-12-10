# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크
import os.path

from fastapi import FastAPI
from starlette.responses import FileResponse
from fastapi import HTTPException

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

@app.get("/")
def root():
    return "카피바라 서버"

@app.get("/hello")
def hello():
    return {'message': '안녕하세요 몽일티처ㅋ입니다.'}

@app.get("/image/turtle")
def turtle():
    return FileResponse('images/009.png')

@app.get("/image/{name}")
def image(name: str):
    """name에 따라 이미지를 제공합니다"""
    if os.path.exists(f"images/{name}"):
        return FileResponse(f'images/{name}.png')
    else:
        return HTTPException(status_code=404, detail="고론 이미지 없습니다.")


@app.get("/tables/attendance_reward")
def attendance_reward():
    return FileResponse('tables/AttendanceRewardTable.csv')