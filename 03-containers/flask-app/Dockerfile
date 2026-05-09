FROM python:3.12-slim

WORKDIR /app

# Copy dependencies first — layer is cached until requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source — cache busts only when source changes
COPY app.py .

EXPOSE 5000

CMD ["python", "app.py"]
