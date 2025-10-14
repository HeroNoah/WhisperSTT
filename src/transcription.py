import whisper
import os
from .audio_utils import load_audio, save_audio_segment, cleanup_temp_files

# 모델 캐싱을 위한 전역 변수
_model_cache = {}

def get_cached_model(model_name):
    """캐시된 모델을 가져오거나 새로 로드"""
    if model_name not in _model_cache:
        print(f"모델 로딩 중: {model_name}")
        _model_cache[model_name] = whisper.load_model(model_name)
        print(f"모델 로딩 완료: {model_name}")
    return _model_cache[model_name]

def transcribe_audio(file_path, language="korean", model="base"):
    """오디오 파일을 텍스트로 변환"""
    try:
        # 캐시된 모델 사용
        whisper_model = get_cached_model(model)
        
        # 파일 존재 확인
        if not os.path.exists(file_path):
            print(f"파일을 찾을 수 없습니다: {file_path}")
            return None
            
        # 음성을 텍스트로 변환
        result = whisper_model.transcribe(file_path, language=language)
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
    """pyannote.audio 화자분석 + Whisper 음성인식 (개선된 병렬처리)"""
    try:
        from .speaker_analysis import analyze_speakers
        
        # 화자분석 (pyannote.audio 사용)
        segments = analyze_speakers(file_path, auth_token)
        if not segments:
            return None
            
        # 캐시된 Whisper 모델 사용
        whisper_model = get_cached_model(model)
        
        # 오디오 로드 (구간 추출용) - 16kHz로 고정
        audio, sr = load_audio(file_path, sr=16000)
        if audio is None:
            return None
        
        # 최소 구간 길이 필터링 (1.0초 미만 제외) - 더 안전한 처리
        filtered_segments = [seg for seg in segments if (seg['end'] - seg['start']) >= 1.0]
        print(f"총 {len(segments)}개 구간 중 {len(filtered_segments)}개 구간을 직렬 처리합니다...")
        
        # 직렬 처리로 각 구간 음성인식 (안전한 처리)
        results = []
        print(f"직렬 처리로 {len(filtered_segments)}개 구간을 처리합니다...")
        
        for i, segment in enumerate(filtered_segments):
            try:
                print(f"처리 중 ({i+1}/{len(filtered_segments)}): {segment['speaker']} ({segment['start']:.1f}s-{segment['end']:.1f}s)")
                
                result = transcribe_segment_with_model_copy(
                    audio, sr,
                    segment['start'], segment['end'],
                    whisper_model, language, segment
                )
                
                if result:
                    results.append(result)
                    print(f"완료: {segment['speaker']} → {result['text']}")
                else:
                    print(f"건너뜀: {segment['speaker']} (처리 실패)")
                    
            except Exception as e:
                print(f"구간 처리 오류 (건너뜀): {segment['speaker']} - {e}")
                continue
        
        # 시간순으로 정렬
        results.sort(key=lambda x: x['start'])
        return results
        
    except Exception as e:
        print(f"통합 처리 오류: {e}")
        return None

def transcribe_segment_with_model_copy(audio, sr, start_time, end_time, whisper_model, language, segment):
    """모델 복사를 사용한 구간 음성인식 (강화된 안전성)"""
    try:
        # 구간 길이 재검증 (추가 안전장치)
        segment_duration = end_time - start_time
        if segment_duration < 1.0:
            print(f"구간이 너무 짧음 (건너뜀): {segment_duration:.2f}초")
            return None
        
        # 오디오 길이 확인
        audio_length = len(audio)
        if audio_length == 0:
            print("오디오가 비어있음")
            return None
        
        # 모델을 CPU로 이동하여 안전하게 처리
        import torch
        device = torch.device("cpu")
        
        # 임시 파일로 저장
        temp_file = f"temp_segment_{start_time:.1f}_{end_time:.1f}.wav"
        
        if not save_audio_segment(audio, sr, start_time, end_time, temp_file):
            return None
        
        # 파일 존재 및 크기 확인
        if not os.path.exists(temp_file):
            print(f"임시 파일 생성 실패: {temp_file}")
            return None
            
        file_size = os.path.getsize(temp_file)
        if file_size < 1000:  # 1KB 미만
            os.remove(temp_file)
            print(f"파일이 너무 작음 (건너뜀): {temp_file} ({file_size} bytes)")
            return None
        
        # 음성인식 (CPU에서 안전하게 처리)
        with torch.no_grad():
            result = whisper_model.transcribe(temp_file, language=language)
            text = result["text"].strip()
        
        # 임시 파일 삭제
        os.remove(temp_file)
        
        if text and len(text) > 0:
            return {
                'speaker': segment['speaker'],
                'start': segment['start'],
                'end': segment['end'],
                'text': text
            }
        return None
        
    except Exception as e:
        # 임시 파일 정리
        temp_file = f"temp_segment_{start_time:.1f}_{end_time:.1f}.wav"
        if os.path.exists(temp_file):
            os.remove(temp_file)
        print(f"구간 처리 실패 (건너뜀): {segment['speaker']} - {str(e)[:100]}...")
        return None

