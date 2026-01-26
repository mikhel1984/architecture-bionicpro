from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from jose import JWTError, jwt
import asyncpg
from typing import List
import os


# Создаём экземпляр приложения FastAPI
app = FastAPI()

# Параметры подключения
DB_CONFIG = {
    "user": os.getenv("DB_USER", "airflow"),
    "password": os.getenv("DB_PASSWORD", "airflow"),
    "database": os.getenv("DB_NAME", "sample"),
    # "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432")
}

SECRET_KEY = "oNwoLQdvJAvRcL89SydqCWCe5ry1jMgq"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Схема для OAuth2 (получение токена из заголовка Authorization)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Функция для верификации JWT-токена
def verify_token(token = Depends(oauth2_scheme)):
    print('Verification')
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = {"username": username}
    except JWTError:
        raise credentials_exception
    return token_data

# Функция для получения соединения с БД
async def get_db_connection():
    try:
        conn = await asyncpg.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

app.add_middleware(
  CORSMiddleware,
  allow_origins=["http://localhost:3000"],
  allow_methods=["*"],
  allow_headers=['Content-Type', 'Authorization'],
)

# Модель ответа
ReportItem = dict

@app.get("/reports", response_model=List[ReportItem])
#async def get_reports(current_user = Depends(verify_token)):
async def get_reports():
    """
    Endpoint для получения отчётов из БД.
    Возвращает список записей в формате JSON.
    """
    conn = await get_db_connection()
    #try:
    if True:
        # Пример SQL-запроса (замените на свой)
        query = """
        SELECT sensor_id, val
        FROM marts_table
        WHERE username = '{}'
        ORDER BY sensor_id;
        """.format(
            "user1")
            #current_user["username"])
        rows = await conn.fetch(query)

        # группировка
        data = {}
        for row in rows:
            sensor = row["sensor_id"]
            if not (sensor in data):
                data[sensor] = []
            data[sensor].append(row["val"])
        
        # в список словарей
        result = [
            {
                "sensor_id": key,
                "values": val
            } for key, val in data.items()
        ]
        return result

    # except Exception as e:
    #     raise HTTPException(status_code=500, detail=f"Database query failed: {str(e)}")
    # finally:
        await conn.close()

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.middleware("http")
async def log_requests(request: Request, call_next):
    
    # Логируем метод и путь
    print(f"Request: {request.method} {request.url.path}")
    
    # Логируем заголовки (опционально)
    print(f"Headers: {dict(request.headers)}")
    
    # Логируем параметры запроса
    #if request.query_params:
    #    print(f"Query params: {dict(request.query_params)}")
    
    # Вызываем обработчик маршрута
    response = await call_next(request)
    
    return response
