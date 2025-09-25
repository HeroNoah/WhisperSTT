"""
WhisperSTT - 음성인식 및 화자분석 메인 실행 파일
"""

from transcription import transcribe_audio, transcribe_with_speakers
from speaker_analysis import get_speaker_info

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
    
    # 토큰 입력 (선택사항)
    auth_token = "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"  # 여기에 토큰을 입력하거나 None으로 두세요
    
    results = transcribe_with_speakers(audio_file, auth_token=auth_token)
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
