FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends default-mysql-client && rm -rf /var/lib/apt/lists/*
WORKDIR /work
COPY generator/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY generator ./generator
COPY db ./db
CMD ["bash", "generator/setup.sh"]
