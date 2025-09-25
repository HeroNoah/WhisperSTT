"""
WhisperSTT FastAPI 서버
음성인식 및 화자분석을 위한 REST API
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import tempfile
import shutil
from typing import Optional, List, Dict, Any
import uvicorn

from transcription import transcribe_audio, transcribe_with_speakers
from speaker_analysis import get_speaker_info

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

@app.get("/")
async def root():
    """API 상태 확인"""
    return {
        "message": "WhisperSTT API 서버가 실행 중입니다",
        "version": "1.0.0",
        "endpoints": {
            "transcribe": "/transcribe - 기본 음성인식",
            "analyze-speakers": "/analyze-speakers - 화자분석",
            "process": "/process - 통합 처리 (화자분석 + 음성인식)",
            "health": "/health - 서버 상태 확인"
        }
    }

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

@app.post("/analyze-speakers")
async def analyze_speakers_endpoint(
    file: UploadFile = File(...),
    auth_token: Optional[str] = Form(None)
	):
    """화자분석 API"""
    try:
        from speaker_analysis import analyze_speakers
        
        # 파일 저장
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 화자분석 수행
        segments = analyze_speakers(file_path, auth_token=auth_token)
        
        # 임시 파일 삭제
        os.remove(file_path)
        
        if segments:
            return {
                "success": True,
                "segments": segments,
                "total_segments": len(segments)
            }
        else:
            raise HTTPException(status_code=500, detail="화자분석에 실패했습니다")
            
    except Exception as e:
        # 파일이 있다면 삭제
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"오류 발생: {str(e)}")

@app.post("/process")
async def process_endpoint(
    file: UploadFile = File(...),
    language: str = Form("korean"),
    model: str = Form("base"),
    auth_token: Optional[str] = Form(None)
	):
    """통합 처리 API (화자분석 + 음성인식)"""
    try:
        # 파일 저장
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 통합 처리 수행
        results = transcribe_with_speakers(
            file_path, 
            language=language, 
            model=model, 
            auth_token=auth_token
        )
        
        # 임시 파일 삭제
        os.remove(file_path)
        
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
            raise HTTPException(status_code=500, detail="통합 처리에 실패했습니다")
            
    except Exception as e:
        # 파일이 있다면 삭제
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"오류 발생: {str(e)}")

@app.delete("/cleanup")
async def cleanup_uploads():
    """업로드된 임시 파일들 정리"""
    try:
        import glob
        temp_files = glob.glob(os.path.join(UPLOAD_DIR, "*"))
        deleted_count = 0
        
        for file_path in temp_files:
            if os.path.exists(file_path):
                os.remove(file_path)
                deleted_count += 1
        
        return {
            "success": True,
            "message": f"{deleted_count}개의 임시 파일이 삭제되었습니다"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"정리 중 오류 발생: {str(e)}")

if __name__ == "__main__":
    print("🚀 WhisperSTT API 서버를 시작합니다...")
    print("📖 API 문서: http://localhost:8000/docs")
    print("🔍 API 상태: http://localhost:8000/")
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # 개발 모드 (코드 변경시 자동 재시작)
    )
