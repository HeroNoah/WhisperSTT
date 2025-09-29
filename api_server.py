"""
WhisperSTT FastAPI 서버
음성인식 및 화자분석을 위한 REST API
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import tempfile
import shutil
from typing import Optional, List, Dict, Any
import uvicorn
from dotenv import dotenv_values

from src.transcription import transcribe_audio, transcribe_with_speakers
from src.speaker_analysis import get_speaker_info

# .env 파일에서 직접 가져오기
config = dotenv_values(".env")
HF_TOKEN = config["HF_TOKEN"]

# FastAPI 앱 생성
app = FastAPI(
    title="WhisperSTT API",
    description="음성인식 및 화자분석을 위한 REST API",
    version="1.0.0"
)

# CORS 설정 (웹에서 접근 가능하도록)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 업로드된 파일 저장 디렉토리
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 정적 파일 서빙 설정
app.mount("/static", StaticFiles(directory="static"), name="static")

def cleanup_temp_files():
    """임시 파일들을 정리합니다"""
    try:
        import glob
        temp_files = glob.glob(os.path.join(UPLOAD_DIR, "*"))
        deleted_count = 0
        
        for file_path in temp_files:
            if os.path.exists(file_path):
                os.remove(file_path)
                deleted_count += 1
        
        return deleted_count
    except Exception as e:
        print(f"정리 중 오류 발생: {e}")
        return 0

# api 상태확인 엔드포인트 / json 형식으로 반환
@app.get("/")
async def root():
    """API 상태 확인"""
    return {
        "message": "WhisperSTT API 서버가 실행 중입니다",
        "version": "1.0.0",
        "endpoints": {
            "transcribe": "/transcribe - 기본 음성인식",
            "transcribe-with-speakers": "/transcribe-with-speakers - 화자별 음성인식",
            "health": "/health - 서버 상태 확인"
        }
    }

@app.get("/favicon.ico")
async def favicon():
    """파비콘"""
    return FileResponse("static/favicon.ico", media_type="image/svg+xml")

@app.get("/health")
async def health_check():
    """서버 상태 확인"""
    return {"status": "healthy", "message": "서버가 정상적으로 작동 중입니다"}

@app.post("/transcribe")
async def transcribe_endpoint(
    file: UploadFile = File(...),
    language: str = Form("korean"),
    model: str = Form("base")
	):
    """기본 음성인식 API"""
    try:
        # 파일 저장
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 음성인식 수행
        result = transcribe_audio(file_path, language=language, model=model)
        
        # 임시 파일 삭제
        os.remove(file_path)
        
        # 자동 cleanup 실행
        cleanup_temp_files()
        
        if result:
            return {
                "success": True,
                "text": result,
                "language": language,
                "model": model
            }
        else:
            raise HTTPException(status_code=500, detail="음성인식에 실패했습니다")
            
    except Exception as e:
        # 파일이 있다면 삭제
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"오류 발생: {str(e)}")

@app.post("/transcribe-with-speakers")
async def transcribe_with_speakers_endpoint(
    file: UploadFile = File(...),
    language: str = Form("korean"),
    model: str = Form("base")
	):
    """화자별 음성인식 API"""
    try:
        # 파일 저장
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 화자별 음성인식 수행
        results = transcribe_with_speakers(
            file_path, 
            language=language, 
            model=model, 
            auth_token=HF_TOKEN
        )
        
        # 임시 파일 삭제
        os.remove(file_path)
        
        # 자동 cleanup 실행
        cleanup_temp_files()
        
        if results:
            # 화자 통계 정보 추가
            speaker_stats = get_speaker_info(results)
            
            return {
                "success": True,
                "results": results,
                "speaker_stats": speaker_stats,
                "total_segments": len(results),
                "language": language,
                "model": model
            }
        else:
            raise HTTPException(status_code=500, detail="화자별 음성인식에 실패했습니다")
            
    except Exception as e:
        # 파일이 있다면 삭제
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"오류 발생: {str(e)}")

@app.delete("/cleanup")
async def cleanup_uploads():
    """업로드된 임시 파일들 정리 (수동 호출용)"""
    try:
        deleted_count = cleanup_temp_files()
        
        return {
            "success": True,
            "message": f"{deleted_count}개의 임시 파일이 삭제되었습니다"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"정리 중 오류 발생: {str(e)}")

if __name__ == "__main__":
    # 환경변수에서 서버 설정 가져오기
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8000))
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    print("🚀 WhisperSTT API 서버를 시작합니다...")
    print(f"📖 API 문서: http://localhost:{API_PORT}/docs")
    print(f"🔍 API 상태: http://localhost:{API_PORT}/")
    print(f"🌐 서버 주소: {API_HOST}:{API_PORT}")
    
    uvicorn.run(
        "api_server:app",
        host=API_HOST,
        port=API_PORT,
        reload=DEBUG  # 개발 모드 (코드 변경시 자동 재시작)
    )
