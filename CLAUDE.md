# WhisperSTT

음성 파일을 텍스트로 바꾸고 화자를 구분하는 Python 라이브러리 겸 REST API 서버이다. Whisper로 받아쓰고 pyannote.audio로 화자를 나눈다.

## 상태
- 마지막 커밋: 2025-11-28
- 쉬는 중

## 스택
- Python, FastAPI, uvicorn, gunicorn
- openai-whisper, pyannote.audio, torch
- 배포 설정: PM2(`ecosystem.config.js`), Supervisor(`supervisor.conf`)

## 실행
```bash
pip install -r requirements.txt
python stt.py                          # record/ 의 오디오를 로컬에서 처리
python api_server.py                   # 개발 모드 API 서버
gunicorn -c gunicorn_config.py api_server:app   # 프로덕션
./start_server.sh                      # 실행 방식을 골라 시작
python test_server.py                  # 서버 테스트
```

## 구조
- `src/` — 음성인식(`transcription.py`) 화자분석(`speaker_analysis.py`) 오디오 처리(`audio_utils.py`)
- `api_server.py` — FastAPI 서버 진입 파일
- `stt.py` — 로컬 실행용 스크립트
- `client_example.py` — API 호출 예제
- `static/` — 웹 화면(`index.html` `mindmap.html`)
- `record/` — 테스트용 오디오
- `uploads/` — 업로드된 세션 파일
- `API_DOCUMENTATION.md` `USER_GUIDE.md` — API 문서와 사용 안내

## 규칙
- 설정값은 `.env` 를 `dotenv_values` 로 읽는다.
