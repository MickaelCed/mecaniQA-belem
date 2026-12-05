FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY simulador.py carga.py ./
EXPOSE 8080 8000
CMD ["python", "-u", "simulador.py"]
