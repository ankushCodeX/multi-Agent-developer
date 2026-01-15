FROM python:3.11-slim-bookworm

WORKDIR /app

COPY app.py .

RUN apt-get update && apt-get upgrade -y
RUN pip install --no-cache-dir fastapi uvicorn pydantic

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]