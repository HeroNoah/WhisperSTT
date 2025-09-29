from pyannote.audio import Pipeline

def analyze_speakers(file_path, auth_token=None):
    """pyannote.audio를 사용한 정확한 화자분석"""
    try:
        # pyannote.audio Pipeline 로드
        if auth_token:
            pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-3.1", 
                                              use_auth_token=auth_token)
        else:
            # 토큰 없이 사용 (제한적)
            pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-3.1")
        
        # 화자분석 수행
        diarization = pipeline(file_path)
        
        # 결과를 segments로 변환
        segments = []
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            segments.append({
                'start': turn.start,
                'end': turn.end,
                'speaker': speaker
            })
        
        return segments
        
    except Exception as e:
        print(f"화자분석 오류: {e}")
        print("토큰이 필요할 수 있습니다. Hugging Face에서 토큰을 발급받아 주세요.")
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

