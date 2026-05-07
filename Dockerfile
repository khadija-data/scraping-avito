FROM python:3.11-slim

# باش ما يوقفش install ديال packages
ENV PYTHONUNBUFFERED=1

# working directory داخل container
WORKDIR /app

# نسخ requirements
COPY requirements.txt .

# install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# نسخ المشروع كامل
COPY . .

# تشغيل التطبيق
CMD ["python", "main.py"]