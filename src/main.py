# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크
from fastapi import FastAPI
from starlette.responses import FileResponse

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

@app.get("/")
def root():
    return "카피바라 서버"

@app.get("/hello")
def hello():
    return {'message': '안녕하세요 제이름은 김홍일입니다.'}

@app.get("/image/turtle")
def turtle():
    return FileResponse('images/009.png')
