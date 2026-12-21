# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크
import csv
import os.path
import secrets

from fastapi import FastAPI, Depends
from fastapi.security import HTTPBearer
from pydantic_settings import BaseSettings, SettingsConfigDict
from starlette.responses import FileResponse
from fastapi import HTTPException
from pydantic import BaseModel
from supabase_auth.errors import AuthApiError

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

# HTTP(S) Request에서 헤더에 있는 "Bearer"를 의미
bearer_scheme = HTTPBearer()


# .env 파일 읽어오기
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    supabase_url: str
    supabase_publishable_key: str

settings = Settings()
print(settings.supabase_url)
print(settings.supabase_publishable_key)

tokens = {}

from supabase import create_client

# 수파베이스 연결
def make_supabase_client():
    return create_client(
        settings.supabase_url,
        settings.supabase_publishable_key
    )

# 토큰을 검사해서 누구 이메일인지 알아내는 함수
def get_current_user(credentials=Depends(bearer_scheme)):
    # 요청 헤더에 토큰이 없거나.. 우리가 준 토큰이 아니라면 401 에러
    if credentials is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 수파베이스 연결
    client = make_supabase_client()

    # 클라이언트가 넘겨준 Bearer 토큰을 통해 수파베이스에게 누구인지 물어본다.
    try:
        result = client.auth.get_user(credentials.credentials)
    except AuthApiError as error:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 있다면? 누구 이메일인지 반환
    return {"user_id": result.user.id}


@app.get("/")
def root():
    return "카피바라 서버 출동 준비 완료!"

@app.get("/player")
def get_player(user=Depends(get_current_user)):
    # 수파베이스 연결
    client = make_supabase_client()

    result = (client.table("player_data")   # 해당 테이블에서
    .select("data")                         # 해당 컬럼의 데이터를 선택
    .eq("user_id", user["user_id"])  # 유저 ID가 같은것만
    .execute())

    if not result.data:
        return {}

    return result.data[0]["data"]

@app.post("/player")
def save_player(player_data: dict, user=Depends(get_current_user)):
    # 수파베이스 연결
    client = make_supabase_client()

    # upsert vs update와의 차이점: 넘겨주지 않은 데이터는 null이 아니라 기존것을 쓴다.
    client.table("player_data").upsert({"user_id": user["user_id"],"data": player_data,},on_conflict="user_id",).execute()

    return player_data


# 회원가입 또는 로그인 요청 POST 데이터
class AccountRequest(BaseModel):
    email: str
    password: str


# GET /auth/register?email=capy@dev.com&password=1234qwer!
@app.post("/auth/register")
def register(body: AccountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.sign_up({
            "email": body.email,
            "password": body.password,
        })
    except AuthApiError as error:
        # 중복된 계정이면 에러코드 400과 이유를 반환한다.
        if error.code == "user_already_exists":
            raise HTTPException(status_code=400, detail="이미 가입한 이메일입니다.")
        raise

    return {"email": body.email, "access_token": result.session.access_token}

@app.post("/auth/login")
def login(body: AccountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.sign_in_with_password({
            "email": body.email,
            "password": body.password
        })
    except AuthApiError as error:
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    return {"email": body.email, "access_token": result.session.access_token}



@app.get("/tables/attendance_reward")
def attendance_reward():
    client = make_supabase_client()

    result = (
        client.table("attendance_rewards")
        .select('day,type,amount')
        .order('day')
        .execute()
    )

    result = client.sql("SELECT day, type, amount FROM attendace_rewards ORDER BY day ASC")


    return {"rewards": result.data}


from datetime import datetime, timezone, timedelta

# 세계 표준 시로부터 시차 9시간 적용
KST = timezone(timedelta(hours = 9))

@app.get("/time")
def server_time():
    # 서버 컴퓨터의 기기 시간 -> +- 한국 시차를 반영
    now = datetime.now(KST)
    return {"now": now}
