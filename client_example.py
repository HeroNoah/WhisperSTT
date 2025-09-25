"""
WhisperSTT API 클라이언트 예제
"""

import requests
import json

# API 서버 URL
API_BASE_URL = "http://localhost:8000"

def test_api_health():
    """API 서버 상태 확인"""
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print("✅ API 서버 상태:", response.json())
        return True
    except Exception as e:
        print("❌ API 서버 연결 실패:", e)
        return False

def transcribe_audio(file_path, language="korean", model="base"):
    """기본 음성인식"""
    try:
        with open(file_path, "rb") as f:
            files = {"file": f}
            data = {
                "language": language,
                "model": model
            }
            
            response = requests.post(f"{API_BASE_URL}/transcribe", files=files, data=data)
            
        if response.status_code == 200:
            result = response.json()
            print("✅ 음성인식 성공:")
            print(f"텍스트: {result['text']}")
            return result
        else:
            print(f"❌ 음성인식 실패: {response.json()}")
            return None
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return None

def analyze_speakers(file_path, auth_token=None):
    """화자분석"""
    try:
        with open(file_path, "rb") as f:
            files = {"file": f}
            data = {"auth_token": auth_token} if auth_token else {}
            
            response = requests.post(f"{API_BASE_URL}/analyze-speakers", files=files, data=data)
            
        if response.status_code == 200:
            result = response.json()
            print("✅ 화자분석 성공:")
            print(f"총 {result['total_segments']}개 구간")
            for segment in result['segments']:
                print(f"  {segment['speaker']}: {segment['start']:.1f}s - {segment['end']:.1f}s")
            return result
        else:
            print(f"❌ 화자분석 실패: {response.json()}")
            return None
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return None

def process_audio(file_path, language="korean", model="base", auth_token=None):
    """통합 처리 (화자분석 + 음성인식)"""
    try:
        with open(file_path, "rb") as f:
            files = {"file": f}
            data = {
                "language": language,
                "model": model,
                "auth_token": auth_token
            }
            
            response = requests.post(f"{API_BASE_URL}/process", files=files, data=data)
            
        if response.status_code == 200:
            result = response.json()
            print("✅ 통합 처리 성공:")
            print(f"총 {result['total_segments']}개 구간")
            
            print("\n=== 최종 결과 ===")
            for segment in result['results']:
                print(f"[{segment['speaker']}] {segment['start']:.1f}s-{segment['end']:.1f}s: {segment['text']}")
            
            if result['speaker_stats']:
                print("\n=== 화자 통계 ===")
                for speaker, stats in result['speaker_stats'].items():
                    print(f"{speaker}: {stats['segment_count']}개 구간, 총 {stats['total_duration']:.1f}초")
            
            return result
        else:
            print(f"❌ 통합 처리 실패: {response.json()}")
            return None
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return None

def main():
    """메인 실행 함수"""
    print("🎤 WhisperSTT API 클라이언트 테스트")
    print("=" * 50)
    
    # API 서버 상태 확인
    if not test_api_health():
        return
    
    # 테스트할 오디오 파일
    audio_file = "./record/2024.mp3"
    auth_token = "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"
    
    print(f"\n📁 테스트 파일: {audio_file}")
    
    # 1. 기본 음성인식 테스트
    print("\n1️⃣ 기본 음성인식 테스트")
    print("-" * 30)
    transcribe_audio(audio_file)
    
    # 2. 화자분석 테스트
    print("\n2️⃣ 화자분석 테스트")
    print("-" * 30)
    analyze_speakers(audio_file, auth_token)
    
    # 3. 통합 처리 테스트
    print("\n3️⃣ 통합 처리 테스트")
    print("-" * 30)
    process_audio(audio_file, auth_token=auth_token)

if __name__ == "__main__":
    main()

