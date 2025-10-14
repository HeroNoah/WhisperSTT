import librosa
import soundfile as sf
import os

def load_audio(file_path, sr=16000):
    """오디오 파일을 로드합니다 (16kHz 최적화, 다양한 포맷 지원)"""
    try:
        # 파일 존재 확인
        if not os.path.exists(file_path):
            print(f"파일을 찾을 수 없습니다: {file_path}")
            return None, None
        
        # 파일 크기 확인 (너무 작은 파일 제외)
        file_size = os.path.getsize(file_path)
        if file_size < 1000:  # 1KB 미만
            print(f"파일이 너무 작습니다: {file_path} ({file_size} bytes)")
            return None, None
        
        # librosa 최적화 옵션 사용 (다양한 포맷 지원)
        audio, sample_rate = librosa.load(
            file_path, 
            sr=sr,
            mono=True,  # 모노로 변환
            offset=0.0,  # 시작점
            duration=None,  # 전체 길이
            res_type='kaiser_fast'  # 빠른 리샘플링
        )
        
        # 오디오 길이 확인 (너무 짧은 오디오 제외)
        if len(audio) < sr * 0.1:  # 0.1초 미만
            print(f"오디오가 너무 짧습니다: {len(audio)/sr:.2f}초")
            return None, None
            
        return audio, sample_rate
        
    except Exception as e:
        print(f"오디오 로드 오류 ({file_path}): {e}")
        return None, None

def save_audio_segment(audio, sr, start_time, end_time, output_path):
    """오디오의 특정 구간을 추출하여 저장합니다 (안전한 처리)"""
    try:
        # 구간 길이 검증
        segment_duration = end_time - start_time
        if segment_duration < 0.1:  # 0.1초 미만
            print(f"구간이 너무 짧음: {segment_duration:.3f}초")
            return False
        
        # 샘플 인덱스 계산 (안전한 범위 확인)
        start_sample = int(start_time * sr)
        end_sample = int(end_time * sr)
        
        # 오디오 길이 확인
        audio_length = len(audio)
        if start_sample >= audio_length or end_sample > audio_length:
            print(f"구간이 오디오 범위를 벗어남: {start_sample}-{end_sample} (총 {audio_length})")
            return False
        
        # 구간 추출
        segment_audio = audio[start_sample:end_sample]
        
        # 구간이 비어있는지 확인
        if len(segment_audio) == 0:
            print("추출된 구간이 비어있음")
            return False
        
        # 안전한 저장 (16kHz 모노로 강제)
        sf.write(output_path, segment_audio, sr, format='WAV', subtype='PCM_16')
        return True
        
    except Exception as e:
        print(f"오디오 구간 저장 오류: {e}")
        return False

def cleanup_temp_files(pattern="temp_*.wav"):
    """임시 파일들을 정리합니다"""
    try:
        import glob
        temp_files = glob.glob(pattern)
        for file in temp_files:
            if os.path.exists(file):
                os.remove(file)
    except Exception as e:
        print(f"임시 파일 정리 오류: {e}")

