FROM python:3.10-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt
CMD ["python", "-c", "import predict as m, json, sys; print(json.dumps(m.predict(**json.load(sys.stdin))))"]
