FROM python:3.11

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# تثبيت dependencies ديال chrome (مهم للسيلينيوم)
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

COPY . .

CMD ["python", "pipeline/run_pipeline.py"]