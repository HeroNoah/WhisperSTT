"""
WhisperSTT FastAPI 서버
음성인식 및 화자분석을 위한 REST API
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form, Request
from fastapi.responses import JSONResponse, FileResponse, RedirectResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import os
import tempfile
import shutil
import uuid
import threading
import time
from typing import Optional, List, Dict, Any
import uvicorn
from dotenv import dotenv_values
import re
from collections import Counter

from src.transcription import transcribe_audio, transcribe_with_speakers
from src.speaker_analysis import get_speaker_info

# Pydantic 모델 정의
class MindmapRequest(BaseModel):
    text: str

# .env 파일에서 직접 가져오기
config = dotenv_values(".env")
HF_TOKEN = config["HF_TOKEN"]

# 모델 캐싱을 위한 전역 설정
import whisper
_MODEL_CACHE = {}

def get_cached_model(model_name):
    """캐시된 모델을 가져오거나 새로 로드"""
    if model_name not in _MODEL_CACHE:
        print(f"서버 시작: 모델 로딩 중 - {model_name}")
        _MODEL_CACHE[model_name] = whisper.load_model(model_name)
        print(f"서버 시작: 모델 로딩 완료 - {model_name}")
    return _MODEL_CACHE[model_name]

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

# 템플릿 설정
templates = Jinja2Templates(directory="static")

# 허용된 오디오 파일 확장자
ALLOWED_EXTENSIONS = {'.wav', '.mp3', '.m4a', '.3gp', '.aac', '.ogg', '.flac', '.wma'}

def is_allowed_file(filename):
    """파일 확장자가 허용된 형식인지 확인"""
    if not filename:
        return False
    return any(filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS)

# 세션별 임시 디렉토리 관리
SESSION_TEMP_DIRS = {}
SESSION_LOCK = threading.Lock()

def create_session_temp_dir():
    """세션별 임시 디렉토리 생성"""
    session_id = str(uuid.uuid4())
    temp_dir = os.path.join(UPLOAD_DIR, f"session_{session_id}")
    os.makedirs(temp_dir, exist_ok=True)
    
    with SESSION_LOCK:
        SESSION_TEMP_DIRS[session_id] = {
            'path': temp_dir,
            'created_at': time.time()
        }
    
    return session_id, temp_dir

def cleanup_session_temp_dir(session_id):
    """세션별 임시 디렉토리 정리"""
    try:
        with SESSION_LOCK:
            if session_id in SESSION_TEMP_DIRS:
                temp_dir = SESSION_TEMP_DIRS[session_id]['path']
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)
                del SESSION_TEMP_DIRS[session_id]
                print(f"세션 {session_id} 임시 디렉토리 정리 완료")
    except Exception as e:
        print(f"세션 {session_id} 정리 중 오류: {e}")

def cleanup_old_sessions():
    """오래된 세션들 정리 (30분 이상)"""
    try:
        current_time = time.time()
        expired_sessions = []
        
        with SESSION_LOCK:
            for session_id, session_info in SESSION_TEMP_DIRS.items():
                if current_time - session_info['created_at'] > 1800:  # 30분
                    expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            cleanup_session_temp_dir(session_id)
            
        if expired_sessions:
            print(f"{len(expired_sessions)}개의 만료된 세션 정리 완료")
            
    except Exception as e:
        print(f"오래된 세션 정리 중 오류: {e}")

def cleanup_temp_files():
    """기존 임시 파일들을 정리합니다 (호환성 유지)"""
    try:
        import glob
        temp_files = glob.glob("temp_segment_*.wav")
        deleted_count = 0
        
        for file_path in temp_files:
            if os.path.exists(file_path):
                os.remove(file_path)
                deleted_count += 1
        
        # 오래된 세션들도 정리
        cleanup_old_sessions()
        
        return deleted_count
    except Exception as e:
        print(f"정리 중 오류 발생: {e}")
        return 0

def create_simple_mindmap(text):
    """계층적 금융 마인드맵 생성"""
    try:
        # 한국어 단어 추출 (더 정교한 패턴)
        words = re.findall(r'[가-힣]{2,}', text)  # 2글자 이상만
        
        # 금융 관련 중요 키워드 (카테고리별 분류)
        financial_categories = {
            '대출': ['대출', '대출금', '대출액', '대출한도', '대출조건', '대출승인', '대출거절', '대출심사', '대출상담', '대출신청', '대출서류'],
            '금리': ['금리', '금리인상', '금리인하', '기준금리', '시장금리', '고정금리', '변동금리', '우대금리', '할인금리', '가산금리', '최저금리'],
            '이자': ['이자', '이자율', '이자계산', '이자부담', '이자감면', '이자면제', '이자지연', '이자연체', '이자납부', '이자상환'],
            '회생': ['회생', '회생절차', '회생신청', '회생계획', '회생법원', '회생관리인', '개인회생', '기업회생'],
            '신용': ['신용', '신용등급', '신용평가', '신용조회', '신용정보', '신용카드', '신용대출', '신용한도', '신용상태', '신용관리'],
            '연체': ['연체', '연체료', '연체이자', '연체상태', '연체관리', '연체해결', '연체정리', '연체상담', '연체대응'],
            '상환': ['상환', '상환계획', '상환일', '상환방법', '상환조건', '상환일정', '상환능력', '상환여력', '상환부담'],
            '채무': ['채무', '채무정리', '채무상환', '채무관리', '채무해결', '채무상담', '채무조정', '채무면제', '채무감면'],
            '부채': ['부채', '부채관리', '부채정리', '부채상환', '부채해결', '부채상담', '부채조정', '부채면제', '부채감면'],
            '원금': ['원금', '원금상환', '원금감면', '원금면제', '원금조정', '원금정리', '원금관리', '원금해결'],
            '은행': ['은행', '금융기관', '금융사', '신한', '국민', '우리', '하나', '농협', '기업', '새마을', '신협', '우체국'],
            '핀테크': ['카카오', '토스', '네이버', '핀테크'],
            '금액': ['만원', '십만원', '백만원', '천만원', '억원', '조원', '원', '달러', '엔', '위안', '유로'],
            '기간': ['월', '년', '일', '개월', '년도', '기간', '만기', '기한', '마감', '종료', '시작', '완료'],
            '절차': ['승인', '거절', '심사', '검토', '확인', '조사', '평가', '판단', '결정', '처리', '진행', '완료'],
            '서류': ['서류', '증명서', '신청서', '계약서', '약관', '조건', '규정', '정책', '방침', '절차', '과정'],
            '상담': ['상담', '문의', '안내', '도움', '지원', '협조', '협력', '관리', '운영', '처리', '해결']
        }
        
        # 모든 금융 키워드 집합
        all_financial_keywords = set()
        for category_keywords in financial_categories.values():
            all_financial_keywords.update(category_keywords)
        
        # 일반 불용어 리스트
        stopwords = {
            '그', '이', '저', '것', '수', '있', '하', '되', '의', '가', '을', '를', '은', '는', '에', '와', '과', '도', '만', '부터', '까지', '로', '으로', '에서', '에게', '한테', '께', '보다', '처럼', '같이', '많이', '조금', '매우', '정말', '진짜', '완전', '너무', '아주', '꽤', '상당히',
            '이제', '그러면', '그런데', '그래서', '그리고', '하지만', '그러나', '그런', '이런', '저런', '어떤', '무엇', '누구', '언제', '어디', '왜', '어떻게', '얼마나', '얼마', '몇', '몇몇',
            '제가', '저는', '당신', '너', '우리', '그들', '그녀', '그', '그녀들', '저희', '당신들', '여러분', '본인', '자신', '스스로', '자기', '자신들', '본인들', '자기들', '스스로들',
            '네', '예', '아니요', '아니', '맞습니다', '맞아요', '틀렸습니다', '틀려요', '좋습니다', '좋아요', '나쁩니다', '나빠요',
            '감사합니다', '고맙습니다', '죄송합니다', '미안합니다', '실례합니다', '안녕하세요', '안녕히가세요', '안녕히계세요'
        }
        
        # 불용어 제거 및 길이 필터링
        filtered_words = [word for word in words if word not in stopwords and len(word) >= 2]
        
        # 빈도수 계산
        word_counts = Counter(filtered_words)
        
        # 카테고리별 키워드 수집
        category_scores = {}
        for category, keywords in financial_categories.items():
            category_score = 0
            found_keywords = []
            for keyword in keywords:
                if keyword in word_counts:
                    category_score += word_counts[keyword]
                    found_keywords.append((keyword, word_counts[keyword]))
            
            if category_score > 0:
                category_scores[category] = {
                    'score': category_score,
                    'keywords': sorted(found_keywords, key=lambda x: x[1], reverse=True)
                }
        
        # 상위 카테고리 선택 (최대 4개)
        top_categories = sorted(category_scores.items(), key=lambda x: x[1]['score'], reverse=True)[:4]
        
        if not top_categories:
            return {
                'center': '금융상담',
                'branches': [
                    {'name': '대출', 'sub_branches': ['대출상담', '대출조건', '대출승인']},
                    {'name': '이자', 'sub_branches': ['이자계산', '이자부담', '이자감면']},
                    {'name': '상환', 'sub_branches': ['상환계획', '상환일정', '상환방법']},
                    {'name': '신용', 'sub_branches': ['신용등급', '신용관리', '신용상담']}
                ],
                'center_frequency': 1
            }
        
        # 중심 키워드 (가장 높은 점수의 카테고리)
        center_category = top_categories[0][0]
        center_keyword = top_categories[0][1]['keywords'][0][0] if top_categories[0][1]['keywords'] else center_category
        
        # 분기 생성 (카테고리별로)
        branches = []
        for category, data in top_categories:
            sub_branches = [kw[0] for kw in data['keywords'][:3]]  # 각 카테고리당 최대 3개 서브키워드
            if not sub_branches:
                sub_branches = [category]
            
            branches.append({
                'name': category,
                'sub_branches': sub_branches,
                'frequency': data['score']
            })
        
        return {
            'center': center_keyword,
            'branches': branches,
            'center_frequency': top_categories[0][1]['score'] if top_categories else 1
        }
        
    except Exception as e:
        print(f"마인드맵 생성 오류: {e}")
        return {
            'center': '금융상담',
            'branches': [
                {'name': '대출', 'sub_branches': ['대출상담', '대출조건', '대출승인']},
                {'name': '이자', 'sub_branches': ['이자계산', '이자부담', '이자감면']},
                {'name': '상환', 'sub_branches': ['상환계획', '상환일정', '상환방법']},
                {'name': '신용', 'sub_branches': ['신용등급', '신용관리', '신용상담']}
            ],
            'center_frequency': 1
        }

# api 상태확인 엔드포인트 / json 형식으로 반환
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """웹 인터페이스 홈페이지"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/status")
async def api_status():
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
    session_id = None
    try:
        # 파일 형식 검증
        if not is_allowed_file(file.filename):
            raise HTTPException(
                status_code=400, 
                detail=f"지원하지 않는 파일 형식입니다. 허용된 형식: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # 세션별 임시 디렉토리 생성
        session_id, temp_dir = create_session_temp_dir()
        print(f"세션 {session_id} 시작 (기본): {file.filename}")
        
        # 파일 저장 (세션별 디렉토리에)
        file_path = os.path.join(temp_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 음성인식 수행
        result = transcribe_audio(file_path, language=language, model=model)
        
        # 자동 cleanup 실행 (오래된 세션들만)
        cleanup_old_sessions()
        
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
        print(f"세션 {session_id} 오류 (기본): {str(e)}")
        raise HTTPException(status_code=500, detail=f"오류 발생: {str(e)}")
        
    finally:
        # 세션 임시 디렉토리 정리
        if session_id:
            cleanup_session_temp_dir(session_id)

@app.post("/transcribe-with-speakers")
async def transcribe_with_speakers_endpoint(
    file: UploadFile = File(...),
    language: str = Form("korean"),
    model: str = Form("base")
	):
    """화자별 음성인식 API"""
    session_id = None
    try:
        # 파일 형식 검증
        if not is_allowed_file(file.filename):
            raise HTTPException(
                status_code=400, 
                detail=f"지원하지 않는 파일 형식입니다. 허용된 형식: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # 세션별 임시 디렉토리 생성
        session_id, temp_dir = create_session_temp_dir()
        print(f"세션 {session_id} 시작: {file.filename}")
        
        # 파일 저장 (세션별 디렉토리에)
        file_path = os.path.join(temp_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 화자별 음성인식 수행
        results = transcribe_with_speakers(
            file_path, 
            language=language, 
            model=model, 
            auth_token=HF_TOKEN
        )
        
        # 자동 cleanup 실행 (오래된 세션들만)
        cleanup_old_sessions()
        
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
        print(f"세션 {session_id} 오류: {str(e)}")
        raise HTTPException(status_code=500, detail=f"오류 발생: {str(e)}")
        
    finally:
        # 세션 임시 디렉토리 정리
        if session_id:
            cleanup_session_temp_dir(session_id)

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

@app.post("/generate-mindmap")
async def generate_mindmap_endpoint(request: MindmapRequest):
    """텍스트에서 마인드맵 생성"""
    try:
        text = request.text.strip()
        if not text:
            return {"success": False, "error": "텍스트가 없습니다"}
        
        # 마인드맵 생성
        mindmap = create_simple_mindmap(text)
        
        return {
            "success": True,
            "mindmap": mindmap
        }
    except Exception as e:
        print(f"마인드맵 생성 오류: {e}")
        return {"success": False, "error": str(e)}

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
