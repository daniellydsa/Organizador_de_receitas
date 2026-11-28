# syntax=docker/dockerfile:1
FROM python:3.12-slim

# Evitar escrita de arquivos .pyc e buffer de saída do python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=run.py
ENV FLASK_DEBUG=0
ENV APP_PORT=5000
ENV APP_HOST=0.0.0.0

WORKDIR /app

# Instalar dependências de sistema mínimas necessárias para Pillow/SQLite
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código-fonte da aplicação
COPY . .

# Criar diretórios de persistência
RUN mkdir -p instance/uploads instance/uploads/recipes instance/uploads/steps backups

# Expor a porta da aplicação
EXPOSE 5000

# Comando para iniciar a aplicação
CMD ["python", "run.py"]
