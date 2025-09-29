"""
WhisperSTT 라이브러리 패키지
음성인식 및 화자분석을 위한 모듈들을 포함합니다.
"""

from .transcription import transcribe_audio, transcribe_with_speakers
from .speaker_analysis import analyze_speakers, get_speaker_info
from .audio_utils import load_audio, save_audio_segment, cleanup_temp_files

__version__ = "1.0.0"
__all__ = [
    "transcribe_audio",
    "transcribe_with_speakers", 
    "analyze_speakers",
    "get_speaker_info",
    "load_audio",
    "save_audio_segment",
    "cleanup_temp_files"
]
