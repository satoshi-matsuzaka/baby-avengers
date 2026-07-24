FROM python:3.9-slim

# 作業ディレクトリの設定
WORKDIR /app

# システム依存パッケージのインストール（ビルドツールやcURL等）
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Python依存ライブラリのコピーとインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# アプリケーションソースコードのコピー
COPY . /app

# Cloud Runのデフォルトポート(8080)に対応
ENV PORT=8080
EXPOSE 8080

# Streamlit起動コマンド（CORS制限緩和とIPバインド設定）
CMD ["streamlit", "run", "app.py", \
     "--server.port=8080", \
     "--server.address=0.0.0.0", \
     "--server.enableCORS=false", \
     "--server.enableXsrfProtection=false"]
