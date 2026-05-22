# 베이스 이미지: Python 3.11 슬림 버전
FROM python:3.11-slim

# 작업 디렉토리 설정
WORKDIR /app

# 의존성 파일 먼저 복사 (캐시 활용)
COPY requirements.txt .

# 패키지 설치
RUN pip install --no-cache-dir -r requirements.txt

# 나머지 파일 전체 복사
COPY . .

# Flask 실행
CMD ["python", "app.py"]