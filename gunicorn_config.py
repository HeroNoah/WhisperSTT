"""
Gunicorn 설정 파일
"""

# 서버 설정
bind = "0.0.0.0:8000"
workers = 2  # CPU 코어 수에 맞게 조정
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100

# 로그 설정
accesslog = "logs/access.log"
errorlog = "logs/error.log"
loglevel = "info"

# 프로세스 관리
daemon = False  # 백그라운드 실행 여부
pidfile = "logs/gunicorn.pid"
user = None
group = None
tmp_upload_dir = None

# 성능 설정
timeout = 300
keepalive = 2
preload_app = True

# 보안 설정
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190

