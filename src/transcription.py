import whisper
import os
from .audio_utils import load_audio, save_audio_segment, cleanup_temp_files

def transcribe_audio(file_path, language="korean", model="base"):
    """오디오 파일을 텍스트로 변환"""
    try:
        # 모델 로드
        model = whisper.load_model(model)
        
        # 파일 존재 확인
        if not os.path.exists(file_path):
            print(f"파일을 찾을 수 없습니다: {file_path}")
            return None
            
        # 음성을 텍스트로 변환
        result = model.transcribe(file_path, language=language)
        return result["text"]
        
    except Exception as e:
        print(f"오류 발생: {e}")
        return None

def transcribe_audio_segment(audio, sr, start_time, end_time, whisper_model, language="korean"):
    """오디오의 특정 구간을 텍스트로 변환"""
    try:
        # 임시 파일로 저장
        temp_file = f"temp_segment_{start_time:.1f}_{end_time:.1f}.wav"
        
        if not save_audio_segment(audio, sr, start_time, end_time, temp_file):
            return None
        
        # 음성인식
        result = whisper_model.transcribe(temp_file, language=language)
        text = result["text"].strip()
        
        # 임시 파일 삭제
        os.remove(temp_file)
        
        return text
        
    except Exception as e:
        print(f"구간 음성인식 오류: {e}")
        return None

def transcribe_with_speakers(file_path, language="korean", model="base", auth_token=None):
    """pyannote.audio 화자분석 + Whisper 음성인식"""
    try:
        from .speaker_analysis import analyze_speakers
        
        # 화자분석 (pyannote.audio 사용)
        segments = analyze_speakers(file_path, auth_token)
        if not segments:
            return None
            
        # Whisper 모델 로드
        whisper_model = whisper.load_model(model)
        
        # 오디오 로드 (구간 추출용)
        audio, sr = load_audio(file_path)
        if audio is None:
            return None
        
        results = []
        
        # 각 화자 구간마다 음성인식
        for i, segment in enumerate(segments):
            print(f"화자 {segment['speaker']}: {segment['start']:.1f}s - {segment['end']:.1f}s")
            
            # 해당 구간 음성인식
            text = transcribe_audio_segment(
                audio, sr, 
                segment['start'], segment['end'], 
                whisper_model, language
            )
            
            if text:
                results.append({
                    'speaker': segment['speaker'],
                    'start': segment['start'],
                    'end': segment['end'],
                    'text': text
                })
                print(f"  → {text}")
            
        return results
        
    except Exception as e:
        print(f"통합 처리 오류: {e}")
        return None

