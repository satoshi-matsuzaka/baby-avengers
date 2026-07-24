#!/bin/bash
set -e

# ==========================================
# 設定項目
# ==========================================
PROJECT_ID="baby-avengers"
REGION="asia-northeast1"
SERVICE_NAME="baby-avengers"
REPO_NAME="baby-avengers-repo"

IMAGE_TAG="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO_NAME}/${SERVICE_NAME}:latest"

# 明示的にプロジェクトを指定
gcloud config set project ${PROJECT_ID}

echo "----------------------------------------"
echo "🚀 1. Artifact Registry リポジトリの確認・作成"
echo "----------------------------------------"
if ! gcloud artifacts repositories describe ${REPO_NAME} --location=${REGION} --project=${PROJECT_ID} >/dev/null 2>&1; then
    echo "リポジトリが存在しないため新規作成します..."
    gcloud artifacts repositories create ${REPO_NAME} \
        --repository-format=docker \
        --location=${REGION} \
        --description="Docker repository for Baby Avengers" \
        --project=${PROJECT_ID}
else
    echo "リポジトリ ${REPO_NAME} は既に存在します。"
fi

echo "----------------------------------------"
echo "📦 2. Cloud Build による Docker イメージ作成"
echo "----------------------------------------"
gcloud builds submit --tag ${IMAGE_TAG} --project=${PROJECT_ID} .

echo "----------------------------------------"
echo "☁️ 3. Cloud Run へのデプロイ"
echo "----------------------------------------"
gcloud run deploy ${SERVICE_NAME} \
    --image ${IMAGE_TAG} \
    --platform managed \
    --region ${REGION} \
    --allow-unauthenticated \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300s \
    --project=${PROJECT_ID}

echo "----------------------------------------"
echo "✅ デプロイが完了しました！"
echo "----------------------------------------"
gcloud run services describe ${SERVICE_NAME} --region ${REGION} --project=${PROJECT_ID} --format='value(status.url)'
