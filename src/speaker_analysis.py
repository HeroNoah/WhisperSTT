from pyannote.audio import Pipeline
import torch

def analyze_speakers(file_path, auth_token=None):
    """pyannote.audio를 사용한 정확한 화자분석 (안전한 처리)"""
    try:
        # GPU 메모리 정리
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        # 오디오 파일 전처리 및 변환 (3GP 등 특수 포맷 대응)
        import librosa
        import soundfile as sf
        import os
        import tempfile
        
        temp_wav_path = None
        try:
            # 오디오 로드 및 길이 확인
            audio, sr = librosa.load(file_path, sr=16000, mono=True)
            duration = len(audio) / sr
            print(f"오디오 길이: {duration:.2f}초")
            
            # 너무 짧은 오디오는 제외
            if duration < 2.0:
                print("오디오가 너무 짧습니다 (2초 미만)")
                return None
            
            # 3GP, M4A 등 특수 포맷을 안전한 WAV로 변환
            if file_path.lower().endswith(('.3gp', '.m4a', '.aac')):
                print("특수 포맷 파일을 WAV로 변환 중...")
                temp_wav_path = tempfile.mktemp(suffix='.wav')
                sf.write(temp_wav_path, audio, sr)
                processed_file_path = temp_wav_path
            else:
                processed_file_path = file_path
                
        except Exception as e:
            print(f"오디오 전처리 오류: {e}")
            return None
        
        # pyannote.audio Pipeline 로드
        if auth_token:
            pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-3.1", 
                                              use_auth_token=auth_token)
        else:
            # 토큰 없이 사용 (제한적)
            pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-3.1")
        
        # CPU에서 안전하게 처리
        pipeline = pipeline.to(torch.device("cpu"))
        
        # 화자분석 수행 (안전한 처리)
        with torch.no_grad():
            diarization = pipeline(processed_file_path)
        
        # 임시 파일 정리
        if temp_wav_path and os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
        
        # 결과를 segments로 변환
        segments = []
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            # 구간 길이 검증 (너무 짧은 구간 제외)
            duration = turn.end - turn.start
            if duration >= 0.5:  # 0.5초 이상만 포함
                segments.append({
                    'start': turn.start,
                    'end': turn.end,
                    'speaker': speaker
                })
        
        print(f"화자분석 완료: {len(segments)}개 구간 발견")
        return segments
        
    except Exception as e:
        # 임시 파일 정리
        if 'temp_wav_path' in locals() and temp_wav_path and os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
            
        print(f"화자분석 오류: {e}")
        if "token" in str(e).lower() or "auth" in str(e).lower():
            print("토큰이 필요할 수 있습니다. Hugging Face에서 토큰을 발급받아 주세요.")
        elif "tensor" in str(e).lower() or "size" in str(e).lower():
            print("오디오 파일 형식 문제입니다. 다른 형식으로 변환해보세요.")
        return None

def get_speaker_info(segments):
    """화자 정보를 분석하여 통계를 제공합니다"""
    if not segments:
        return None
    
    speaker_stats = {}
    for segment in segments:
        speaker = segment['speaker']
        duration = segment['end'] - segment['start']
        
        if speaker not in speaker_stats:
            speaker_stats[speaker] = {
                'total_duration': 0,
                'segment_count': 0,
                'segments': []
            }
        
        speaker_stats[speaker]['total_duration'] += duration
        speaker_stats[speaker]['segment_count'] += 1
        speaker_stats[speaker]['segments'].append(segment)
    
    return speaker_stats

