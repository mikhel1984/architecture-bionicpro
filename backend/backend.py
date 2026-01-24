from fastapi import FastAPI, HTTPException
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

# Функция для получения соединения с БД
async def get_db_connection():
    try:
        conn = await asyncpg.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

# Модель ответа
ReportItem = dict

@app.get("/reports", response_model=List[ReportItem])
async def get_reports():
    """
    Endpoint для получения отчётов из БД.
    Возвращает список записей в формате JSON.
    """
    print("Got request from frontend")
    conn = await get_db_connection()
    try:
        # Пример SQL-запроса (замените на свой)
        query = """
        SELECT sensor_id, val
        FROM marts_table
        WHERE username = 'user1'
        ORDER BY sensor_id;
        """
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

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database query failed: {str(e)}")
    finally:
        await conn.close()

@app.get("/health")
async def health():
    return {"status": "healthy"}
