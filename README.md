# WhisperSTT

음성인식 및 화자분석을 위한 Python 라이브러리 및 REST API 서버

## 🚀 주요 기능

-   **음성인식**: OpenAI Whisper를 사용한 고품질 음성-텍스트 변환
-   **화자분석**: pyannote.audio를 사용한 정확한 화자 구분
-   **REST API**: FastAPI 기반의 외부 접근 가능한 API 서버
-   **통합 처리**: 화자분석과 음성인식을 한 번에 처리

## ⚡ 빠른 시작

### 기본 실행 (가장 간단한 방법)

```bash
# 1. 저장소 클론 및 의존성 설치
git clone https://github.com/your-username/WhisperSTT.git
cd WhisperSTT
pip install -r requirements.txt

# 2. 오디오 파일 준비
# record/ 디렉토리에 테스트할 오디오 파일을 저장

# 3. 로컬 실행
python stt.py
```

### 가상환경 사용 (권장)

```bash
# 1. 가상환경 생성 및 활성화
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 또는 .venv\Scripts\activate  # Windows

# 2. 의존성 설치
pip install -r requirements.txt

# 3. 실행
python stt.py
```

### API 서버 실행

```bash
# 개발 모드
python api_server.py
# 브라우저에서 http://localhost:8000/docs 접속

# 또는 서버 시작 스크립트 사용
chmod +x start_server.sh
./start_server.sh
```

### PM2로 프로덕션 실행

```bash
# 1. Node.js 및 PM2 설치
npm install -g pm2

# 2. PM2로 실행
pm2 start ecosystem.config.js
pm2 save
pm2 startup

# 3. 상태 확인
pm2 status
pm2 logs whisperstt
```

## 📁 프로젝트 구조

```
WhisperSTT/
├── audio_utils.py          # 오디오 처리 유틸리티
├── speaker_analysis.py     # 화자분석 모듈
├── transcription.py        # 음성인식 모듈
├── stt.py                  # 메인 실행 파일
├── api_server.py           # FastAPI 서버
├── client_example.py       # API 클라이언트 예제
├── requirements.txt        # 의존성 목록
└── record/                 # 오디오 파일 저장소
```

## 🛠️ 설치 및 설정

### 1. 저장소 클론

```bash
git clone https://github.com/your-username/WhisperSTT.git
cd WhisperSTT
```

### 2. 가상환경 생성 및 사용 (권장)

#### 가상환경 생성

```bash
# Python 3.8 이상 버전 확인
python --version

# 가상환경 생성
python -m venv .venv
```

#### 가상환경 활성화

```bash
# Linux/Mac
source .venv/bin/activate

# Windows (Command Prompt)
.venv\Scripts\activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

#### 가상환경 비활성화

```bash
deactivate
```

#### 가상환경 확인

```bash
# 가상환경이 활성화되면 프롬프트 앞에 (.venv) 표시
(.venv) user@computer:~/WhisperSTT$

# Python 경로 확인
which python  # Linux/Mac
where python  # Windows
```

#### 가상환경 재사용

```bash
# 프로젝트 디렉토리로 이동 후
cd WhisperSTT

# 가상환경 활성화
source .venv/bin/activate  # Linux/Mac
# 또는
.venv\Scripts\activate     # Windows

# 이제 프로젝트 실행 가능
python stt.py
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. Hugging Face 토큰 설정 (화자분석용)

1. [Hugging Face](https://huggingface.co/settings/tokens)에서 토큰 발급
2. 다음 모델들에 대한 사용자 동의 수락:
    - [pyannote/speaker-diarization-3.1](https://hf.co/pyannote/speaker-diarization-3.1)
    - [pyannote/segmentation-3.0](https://hf.co/pyannote/segmentation-3.0)
3. 토큰을 코드에 설정하거나 환경변수로 설정:
    ```bash
    export HF_TOKEN="your_token_here"
    ```

## 🎯 사용 방법

### 📋 실행 전 준비사항

1. **의존성 설치**

    ```bash
    pip install -r requirements.txt
    ```

2. **Hugging Face 토큰 설정** (화자분석용)

    - [Hugging Face](https://huggingface.co/settings/tokens)에서 토큰 발급
    - 다음 모델들에 대한 사용자 동의 수락:
        - [pyannote/speaker-diarization-3.1](https://hf.co/pyannote/speaker-diarization-3.1)
        - [pyannote/segmentation-3.0](https://hf.co/pyannote/segmentation-3.0)

3. **오디오 파일 준비**
    - `record/` 디렉토리에 테스트할 오디오 파일을 저장
    - 지원 형식: MP3, WAV, M4A 등

### 🚀 실행 방법

#### 1. 로컬 실행 (직접 실행)

**기본 음성인식만 실행:**

```bash
python stt.py
```

**특정 오디오 파일로 테스트:**

```python
# stt.py 파일에서 audio_file 경로 수정
audio_file = "./record/your_audio.mp3"
```

#### 2. API 서버 실행

**방법 1: 직접 실행 (개발 모드)**

```bash
python api_server.py
```

**방법 2: 서버 시작 스크립트 사용 (권장)**

```bash
chmod +x start_server.sh
./start_server.sh
```

서버 시작 스크립트는 다음 모드를 지원합니다:

-   **개발 모드**: 코드 변경시 자동 재시작
-   **프로덕션 모드**: Gunicorn으로 안정적 실행
-   **PM2 모드**: Node.js 프로세스 매니저 사용
-   **Supervisor 모드**: 시스템 서비스로 실행

**서버 접속 정보:**

-   API 문서: http://localhost:8000/docs
-   서버 상태: http://localhost:8000/
-   헬스체크: http://localhost:8000/health

#### 3. API 클라이언트 사용

**기본 클라이언트 테스트:**

```bash
python client_example.py
```

**커스텀 클라이언트 사용:**

```python
import requests

# API 서버가 실행 중인지 확인
response = requests.get("http://localhost:8000/health")
print(response.json())

# 오디오 파일 업로드 및 처리
with open("audio.mp3", "rb") as f:
    response = requests.post(
        "http://localhost:8000/process",
        files={"file": f},
        data={
            "language": "korean",
            "model": "base",
            "auth_token": "your_hf_token"
        }
    )
result = response.json()
```

### 🔧 실행 모드별 상세 설명

#### 개발 모드 (Development)

```bash
python api_server.py
```

-   **특징**: 코드 변경시 자동 재시작
-   **용도**: 개발 및 테스트
-   **포트**: 8000

#### 프로덕션 모드 (Production)

```bash
gunicorn -c gunicorn_config.py api_server:app
```

-   **특징**: 안정적이고 고성능
-   **용도**: 실제 서비스 운영
-   **포트**: 8000

#### PM2 모드

**PM2 설치**

```bash
# Node.js 설치 (PM2 사용을 위해 필요)
# https://nodejs.org/ 에서 LTS 버전 다운로드

# PM2 전역 설치
npm install -g pm2

# 설치 확인
pm2 --version
```

**PM2로 서버 실행**

```bash
# 1. 기본 실행
pm2 start ecosystem.config.js

# 2. 설정 저장 (서버 재시작시 자동 실행)
pm2 save

# 3. 시스템 부팅시 자동 시작 설정
pm2 startup
# 위 명령어 실행 후 나오는 명령어를 복사해서 실행

# 4. 실행 상태 확인
pm2 status
pm2 logs whisperstt
```

**PM2 관리 명령어**

```bash
# 프로세스 관리
pm2 start whisperstt     # 시작
pm2 stop whisperstt      # 중지
pm2 restart whisperstt   # 재시작
pm2 reload whisperstt    # 무중단 재시작
pm2 delete whisperstt    # 삭제

# 모니터링
pm2 status               # 상태 확인
pm2 logs whisperstt      # 로그 확인
pm2 logs whisperstt --lines 100  # 최근 100줄 로그
pm2 monit               # 실시간 모니터링

# 설정 관리
pm2 save                # 현재 설정 저장
pm2 resurrect           # 저장된 설정 복원
pm2 startup             # 부팅시 자동 시작 설정
pm2 unstartup           # 부팅시 자동 시작 해제
```

**PM2 설정 파일 (ecosystem.config.js)**

```javascript
module.exports = {
	apps: [
		{
			name: "whisperstt",
			script: "api_server.py",
			interpreter: "python3",
			cwd: "/path/to/WhisperSTT",
			instances: 1,
			autorestart: true,
			watch: false,
			max_memory_restart: "1G",
			env: {
				NODE_ENV: "production",
				PORT: 8000,
			},
			error_file: "./logs/pm2-error.log",
			out_file: "./logs/pm2-out.log",
			log_file: "./logs/pm2.log",
			time: true,
		},
	],
};
```

-   **특징**: 프로세스 관리, 자동 재시작, 로그 관리, 클러스터 모드 지원
-   **용도**: Node.js 환경에서의 프로덕션 운영, 24/7 서비스 운영
-   **장점**:
    -   자동 재시작 (크래시시)
    -   로그 로테이션
    -   메모리 사용량 모니터링
    -   클러스터 모드 (CPU 코어별 프로세스 실행)
    -   웹 대시보드 제공

#### Supervisor 모드

```bash
sudo supervisorctl start whisperstt
```

-   **특징**: 시스템 서비스로 실행
-   **용도**: Linux 서버에서의 안정적 운영

## 📡 API 엔드포인트

### 기본 정보

-   **GET** `/` - API 상태 및 엔드포인트 목록
-   **GET** `/health` - 서버 상태 확인

### 음성 처리

-   **POST** `/transcribe` - 기본 음성인식
-   **POST** `/analyze-speakers` - 화자분석
-   **POST** `/process` - 통합 처리 (화자분석 + 음성인식)

### 유틸리티

-   **DELETE** `/cleanup` - 임시 파일 정리

## 🔧 API 사용 예제

### Python 클라이언트

```python
import requests

# 파일 업로드 및 음성인식
with open("audio.mp3", "rb") as f:
    response = requests.post(
        "http://localhost:8000/process",
        files={"file": f},
        data={
            "language": "korean",
            "model": "base",
            "auth_token": "your_hf_token"
        }
    )

result = response.json()
print(result)
```

### cURL 예제

```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@audio.mp3" \
  -F "language=korean" \
  -F "model=base"
```

## ⚙️ 설정 옵션

### 음성인식 모델

-   `tiny` - 가장 빠름, 정확도 낮음
-   `base` - 균형잡힌 성능 (기본값)
-   `small` - 더 정확함
-   `medium` - 높은 정확도
-   `large` - 최고 정확도, 느림

### 지원 언어

-   `korean` (기본값)
-   `english`
-   `japanese`
-   기타 Whisper 지원 언어

## 🐛 문제 해결

### 토큰 관련 오류

```
Could not download 'pyannote/speaker-diarization-3.1' pipeline
```

**해결방법**:

1. Hugging Face에서 해당 모델들의 사용자 동의를 수락하세요
2. 토큰이 올바르게 설정되었는지 확인하세요
3. 인터넷 연결 상태를 확인하세요

### 메모리 부족 오류

**증상**: `CUDA out of memory` 또는 `MemoryError`

**해결방법**:

1. 더 작은 모델 사용: `tiny` → `base` → `small` → `medium` → `large`
2. 서버 메모리 증설
3. 배치 크기 줄이기
4. GPU 메모리 정리 후 재시작

### 오디오 파일 관련 오류

**증상**: `Unsupported audio format` 또는 `File not found`

**해결방법**:

1. 지원되는 오디오 형식 사용: MP3, WAV, M4A, FLAC
2. 파일 경로가 올바른지 확인
3. 파일이 손상되지 않았는지 확인

### API 서버 연결 오류

**증상**: `Connection refused` 또는 `Connection timeout`

**해결방법**:

1. API 서버가 실행 중인지 확인: `http://localhost:8000/health`
2. 포트 8000이 사용 중인지 확인: `lsof -i :8000`
3. 방화벽 설정 확인
4. 서버 로그 확인: `logs/` 디렉토리

### 성능 최적화

**느린 처리 속도 개선**:

1. GPU 사용 확인: `torch.cuda.is_available()`
2. 더 작은 모델 사용
3. 오디오 파일 길이 단축
4. 서버 리소스 모니터링

### PM2 관련 문제 해결

**PM2 프로세스가 시작되지 않는 경우**

```bash
# PM2 상태 확인
pm2 status

# 로그 확인
pm2 logs whisperstt --lines 50

# 프로세스 삭제 후 재시작
pm2 delete whisperstt
pm2 start ecosystem.config.js
```

**PM2 메모리 부족 오류**

```bash
# 메모리 사용량 확인
pm2 monit

# 메모리 제한 설정 (ecosystem.config.js에서)
max_memory_restart: '512M'  # 512MB 제한
```

**PM2 자동 재시작이 안 되는 경우**

```bash
# PM2 설정 확인
pm2 show whisperstt

# 자동 재시작 활성화
pm2 restart whisperstt --update-env
```

### 로그 확인

**서버 로그 위치**:

-   PM2: `logs/pm2.log`, `logs/pm2-error.log`, `logs/pm2-out.log`
-   Gunicorn: `logs/gunicorn.log`
-   Supervisor: `/var/log/supervisor/whisperstt.log`

**PM2 로그 실시간 확인**

```bash
# 실시간 로그 보기
pm2 logs whisperstt --follow

# 특정 라인 수만 보기
pm2 logs whisperstt --lines 100

# 에러 로그만 보기
pm2 logs whisperstt --err

# 일반 로그만 보기
pm2 logs whisperstt --out
```

## 📜 설치 히스토리 (Installation History)

지금까지 진행된 프로젝트 설치 및 설정 순서입니다.

### 1. 시스템 필수 패키지 설치 (FFmpeg)
음성 파일 처리 및 변환을 위해 FFmpeg가 필수적입니다.

```bash
# Mac (Homebrew 사용 시)
brew install ffmpeg

# 설치 확인
ffmpeg -version
```

### 2. Python 가상환경(venv) 구성
프로젝트의 독립적인 실행 환경을 위해 가상환경을 생성하고 활성화했습니다.

```bash
# 1. 가상환경(.venv) 생성
python -m venv .venv

# 2. 가상환경 활성화
source .venv/bin/activate
```

### 3. 라이브러리 및 드라이버 설치 (NVIDIA 포함)
음성 인식(Whisper) 및 화자 분리(Pyannote)를 위한 Python 패키지들을 설치했습니다. `requirements.txt`에는 NVIDIA GPU 가속을 위한 CUDA 관련 라이브러리가 포함되어 있습니다.

```bash
# pip 패키지 관리자 최신화
pip install --upgrade pip

# 전체 의존성 설치 (NVIDIA CUDA, PyTorch, Whisper 등)
pip install -r requirements.txt
```

*주요 설치 패키지:*
- `openai-whisper`: 음성 인식 모델
- `pyannote.audio`: 화자 분리(Diarization)
- `torch`, `torchaudio`: 딥러닝 프레임워크
- `nvidia-*`: GPU 가속을 위한 NVIDIA 라이브러리 모음
- `fastapi`, `uvicorn`: API 서버 구동

### 4. 환경 설정 및 검증
설치 후 다음 스크립트들을 통해 정상 작동을 확인했습니다.

```bash
# FFmpeg 연동 확인
python test_ffmpeg_check.py

# 서버 실행 테스트
python api_server.py
```

## 📄 라이선스

MIT License

## 🤝 기여

이슈 리포트나 풀 리퀘스트를 환영합니다!
