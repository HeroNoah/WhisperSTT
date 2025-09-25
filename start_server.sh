#!/bin/bash

# WhisperSTT API 서버 시작 스크립트

echo "🚀 WhisperSTT API 서버를 시작합니다..."

# 로그 디렉토리 생성
mkdir -p logs

# 가상환경 활성화 (있는 경우)
if [ -d ".venv" ]; then
    echo "📦 가상환경을 활성화합니다..."
    source .venv/bin/activate
fi

# 의존성 확인
echo "🔍 의존성을 확인합니다..."
pip install -r requirements.txt

# 서버 시작 방법 선택
echo "서버 시작 방법을 선택하세요:"
echo "1) 개발 모드 (uvicorn)"
echo "2) 프로덕션 모드 (gunicorn)"
echo "3) PM2 모드"
echo "4) Supervisor 모드"
read -p "선택 (1-4): " choice

case $choice in
    1)
        echo "🔧 개발 모드로 시작합니다..."
        python api_server.py
        ;;
    2)
        echo "🏭 프로덕션 모드로 시작합니다..."
        gunicorn -c gunicorn_config.py api_server:app
        ;;
    3)
        echo "⚡ PM2 모드로 시작합니다..."
        if command -v pm2 &> /dev/null; then
            pm2 start ecosystem.config.js
            pm2 save
            pm2 startup
        else
            echo "❌ PM2가 설치되지 않았습니다. 설치하세요: npm install -g pm2"
        fi
        ;;
    4)
        echo "🛡️ Supervisor 모드로 시작합니다..."
        if command -v supervisorctl &> /dev/null; then
            sudo supervisorctl reread
            sudo supervisorctl update
            sudo supervisorctl start whisperstt
        else
            echo "❌ Supervisor가 설치되지 않았습니다."
        fi
        ;;
    *)
        echo "❌ 잘못된 선택입니다."
        exit 1
        ;;
esac
