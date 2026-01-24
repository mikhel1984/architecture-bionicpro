# Используем официальный образ Python 3.11 (slim-версия для уменьшения размера)
FROM python:3.11-slim

# Устанавливаем рабочую директорию в контейнере
WORKDIR /app

# Копируем исходный код приложения в контейнер
COPY . /app

# Копируем requirements.txt в контейнер
#COPY requirements.txt .

# Устанавливаем зависимости из requirements.txt
RUN pip install --no-cache-dir -r requirements.txt


# Открываем порт, на котором будет слушать Uvicorn
EXPOSE 8002

# Команда запуска приложения (запускаем Uvicorn с указанием модуля и хоста)
CMD ["uvicorn", "backend:app", "--host", "0.0.0.0", "--port", "8002"]
