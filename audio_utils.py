import librosa
import soundfile as sf
import os

def load_audio(file_path, sr=16000):
    """오디오 파일을 로드합니다"""
    try:
        audio, sample_rate = librosa.load(file_path, sr=sr)
        return audio, sample_rate
    except Exception as e:
        print(f"오디오 로드 오류: {e}")
        return None, None

def save_audio_segment(audio, sr, start_time, end_time, output_path):
    """오디오의 특정 구간을 추출하여 저장합니다"""
    try:
        start_sample = int(start_time * sr)
        end_sample = int(end_time * sr)
        segment_audio = audio[start_sample:end_sample]
        
        sf.write(output_path, segment_audio, sr)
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

