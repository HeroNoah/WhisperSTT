"""
WhisperSTT - 음성인식 및 화자분석 메인 실행 파일
"""

import os
from dotenv import dotenv_values
from src.transcription import transcribe_audio, transcribe_with_speakers
from src.speaker_analysis import get_speaker_info

# .env 파일에서 직접 가져오기
config = dotenv_values(".env")
HF_TOKEN = config["HF_TOKEN"]
print("HF_TOKEN: ", HF_TOKEN)

def main():
    """메인 실행 함수"""
    audio_file = "./record/2024.mp3"
    
    # 기본 음성인식 (주석 해제하여 사용)
    # print("=== 기본 음성인식 ===")
    # text = transcribe_audio(audio_file)
    # if text:
    #     print("변환된 텍스트:")
    #     print(text)
    
    # 화자분석 + 음성인식
    print("\n=== 화자분석 + 음성인식 ===")
    
    # 환경변수에서 토큰 가져오기
    if not HF_TOKEN:
        print("⚠️  HF_TOKEN 환경변수가 설정되지 않았습니다.")
        print("   화자분석 기능을 사용하려면 다음 명령어로 토큰을 설정하세요:")
        print("   export HF_TOKEN=your_huggingface_token")
        return
    
    results = transcribe_with_speakers(audio_file, auth_token=HF_TOKEN)
    if results:
        print("\n=== 최종 결과 ===")
        for result in results:
            print(f"[{result['speaker']}] {result['start']:.1f}s-{result['end']:.1f}s: {result['text']}")
        
        # 화자 통계 정보 출력
        print("\n=== 화자 통계 ===")
        speaker_stats = get_speaker_info(results)
        if speaker_stats:
            for speaker, stats in speaker_stats.items():
                print(f"{speaker}: {stats['segment_count']}개 구간, 총 {stats['total_duration']:.1f}초")
    else:
        print("화자분석에 실패했습니다. 토큰이 필요할 수 있습니다.")

if __name__ == "__main__":
    main()
