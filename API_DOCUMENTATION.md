# WhisperSTT API 문서

## 📋 목차

- [API 개요](#api-개요)
- [기본 정보](#기본-정보)
- [인증](#인증)
- [엔드포인트](#엔드포인트)
  - [상태 확인](#상태-확인)
  - [음성인식](#음성인식)
  - [화자별 음성인식](#화자별-음성인식)
  - [마인드맵 생성](#마인드맵-생성)
  - [임시 파일 정리](#임시-파일-정리)
- [에러 처리](#에러-처리)
- [사용 예제](#사용-예제)
- [제한사항](#제한사항)

---

## API 개요

WhisperSTT API는 OpenAI Whisper를 기반으로 한 음성인식 및 화자분석 서비스를 제공하는 REST API입니다.

**기본 URL**: `http://localhost:8000` (또는 배포된 서버 주소)

**API 버전**: `1.0.0`

**문서 형식**: JSON

---

## 기본 정보

### 지원 오디오 형식

- `.wav` - WAV 오디오 파일
- `.mp3` - MP3 오디오 파일
- `.m4a` - M4A 오디오 파일
- `.3gp` - 3GP 오디오 파일
- `.aac` - AAC 오디오 파일
- `.ogg` - OGG 오디오 파일
- `.flac` - FLAC 오디오 파일
- `.wma` - WMA 오디오 파일

### 지원 언어

- `korean` (기본값) - 한국어
- `english` - 영어
- `japanese` - 일본어
- 기타 OpenAI Whisper가 지원하는 모든 언어

### 음성인식 모델

- `tiny` - 가장 빠름, 정확도 낮음
- `base` - 균형잡힌 성능 (기본값)
- `small` - 더 정확함
- `medium` - 높은 정확도
- `large` - 최고 정확도, 느림

---

## 인증

현재 버전에서는 인증이 필요하지 않습니다. 향후 버전에서 API 키 기반 인증이 추가될 수 있습니다.

**참고**: 화자분석 기능(`/transcribe-with-speakers`)을 사용하려면 Hugging Face 토큰이 서버에 설정되어 있어야 합니다.

---

## 엔드포인트

### 상태 확인

#### 1. API 상태 확인

서버의 현재 상태와 사용 가능한 엔드포인트 목록을 반환합니다.

**요청**

```http
GET /api/status
```

**응답 예시**

```json
{
  "message": "WhisperSTT API 서버가 실행 중입니다",
  "version": "1.0.0",
  "endpoints": {
    "transcribe": "/transcribe - 기본 음성인식",
    "transcribe-with-speakers": "/transcribe-with-speakers - 화자별 음성인식",
    "health": "/health - 서버 상태 확인"
  }
}
```

**상태 코드**: `200 OK`

---

#### 2. 헬스 체크

서버가 정상적으로 작동 중인지 확인합니다.

**요청**

```http
GET /health
```

**응답 예시**

```json
{
  "status": "healthy",
  "message": "서버가 정상적으로 작동 중입니다"
}
```

**상태 코드**: `200 OK`

---

### 음성인식

#### 3. 기본 음성인식

오디오 파일을 업로드하여 텍스트로 변환합니다.

**요청**

```http
POST /transcribe
Content-Type: multipart/form-data
```

**요청 파라미터**

| 파라미터 | 타입 | 필수 | 기본값 | 설명 |
|---------|------|------|--------|------|
| `file` | File | ✅ | - | 업로드할 오디오 파일 |
| `language` | String | ❌ | `korean` | 음성 언어 (예: `korean`, `english`, `japanese`) |
| `model` | String | ❌ | `base` | 사용할 Whisper 모델 (`tiny`, `base`, `small`, `medium`, `large`) |

**응답 예시**

```json
{
  "success": true,
  "text": "안녕하세요. 오늘 날씨가 좋네요.",
  "language": "korean",
  "model": "base"
}
```

**에러 응답**

```json
{
  "detail": "지원하지 않는 파일 형식입니다. 허용된 형식: .wav, .mp3, .m4a, .3gp, .aac, .ogg, .flac, .wma"
}
```

**상태 코드**

- `200 OK` - 성공
- `400 Bad Request` - 잘못된 요청 (지원하지 않는 파일 형식 등)
- `500 Internal Server Error` - 서버 오류

---

### 화자별 음성인식

#### 4. 화자별 음성인식

오디오 파일을 업로드하여 화자를 구분하고 각 화자의 발화를 텍스트로 변환합니다.

**요청**

```http
POST /transcribe-with-speakers
Content-Type: multipart/form-data
```

**요청 파라미터**

| 파라미터 | 타입 | 필수 | 기본값 | 설명 |
|---------|------|------|--------|------|
| `file` | File | ✅ | - | 업로드할 오디오 파일 |
| `language` | String | ❌ | `korean` | 음성 언어 (예: `korean`, `english`, `japanese`) |
| `model` | String | ❌ | `base` | 사용할 Whisper 모델 (`tiny`, `base`, `small`, `medium`, `large`) |

**응답 예시**

```json
{
  "success": true,
  "results": [
    {
      "speaker": "SPEAKER_00",
      "start": 0.0,
      "end": 3.5,
      "text": "안녕하세요. 오늘 날씨가 좋네요."
    },
    {
      "speaker": "SPEAKER_01",
      "start": 3.5,
      "end": 7.2,
      "text": "네, 정말 좋은 날씨입니다."
    }
  ],
  "speaker_stats": {
    "SPEAKER_00": {
      "segment_count": 5,
      "total_duration": 15.3,
      "average_duration": 3.06
    },
    "SPEAKER_01": {
      "segment_count": 4,
      "total_duration": 12.8,
      "average_duration": 3.2
    }
  },
  "total_segments": 9,
  "language": "korean",
  "model": "base"
}
```

**응답 필드 설명**

- `results`: 화자별 발화 구간 배열
  - `speaker`: 화자 식별자 (예: `SPEAKER_00`, `SPEAKER_01`)
  - `start`: 구간 시작 시간 (초)
  - `end`: 구간 종료 시간 (초)
  - `text`: 인식된 텍스트
- `speaker_stats`: 화자별 통계 정보
  - `segment_count`: 발화 구간 수
  - `total_duration`: 총 발화 시간 (초)
  - `average_duration`: 평균 발화 시간 (초)
- `total_segments`: 전체 구간 수

**에러 응답**

```json
{
  "detail": "지원하지 않는 파일 형식입니다. 허용된 형식: .wav, .mp3, .m4a, .3gp, .aac, .ogg, .flac, .wma"
}
```

**상태 코드**

- `200 OK` - 성공
- `400 Bad Request` - 잘못된 요청 (지원하지 않는 파일 형식 등)
- `500 Internal Server Error` - 서버 오류

---

### 마인드맵 생성

#### 5. 마인드맵 생성

텍스트를 분석하여 금융 상담 관련 마인드맵 구조를 생성합니다.

**요청**

```http
POST /generate-mindmap
Content-Type: application/json
```

**요청 본문**

```json
{
  "text": "대출 상담을 받고 싶습니다. 금리가 높아서 부담이 됩니다."
}
```

**요청 파라미터**

| 파라미터 | 타입 | 필수 | 설명 |
|---------|------|------|------|
| `text` | String | ✅ | 분석할 텍스트 |

**응답 예시**

```json
{
  "success": true,
  "mindmap": {
    "center": "대출",
    "branches": [
      {
        "name": "대출",
        "sub_branches": ["대출상담", "대출조건", "대출승인"],
        "frequency": 3
      },
      {
        "name": "금리",
        "sub_branches": ["금리인상", "기준금리", "고정금리"],
        "frequency": 2
      },
      {
        "name": "부채",
        "sub_branches": ["부채관리", "부채정리"],
        "frequency": 1
      }
    ],
    "center_frequency": 3
  }
}
```

**응답 필드 설명**

- `center`: 중심 키워드
- `branches`: 분기 배열
  - `name`: 카테고리 이름
  - `sub_branches`: 서브 키워드 배열
  - `frequency`: 키워드 빈도수
- `center_frequency`: 중심 키워드 빈도수

**에러 응답**

```json
{
  "success": false,
  "error": "텍스트가 없습니다"
}
```

**상태 코드**

- `200 OK` - 성공
- `200 OK` (에러) - 마인드맵 생성 실패 (응답 본문에 `success: false` 포함)

---

### 임시 파일 정리

#### 6. 임시 파일 정리

서버에 저장된 임시 파일들을 수동으로 정리합니다.

**요청**

```http
DELETE /cleanup
```

**응답 예시**

```json
{
  "success": true,
  "message": "5개의 임시 파일이 삭제되었습니다"
}
```

**상태 코드**

- `200 OK` - 성공
- `500 Internal Server Error` - 서버 오류

**참고**: 일반적으로 임시 파일은 자동으로 정리되므로 수동 호출이 필요하지 않습니다.

---

## 에러 처리

### HTTP 상태 코드

| 상태 코드 | 설명 |
|----------|------|
| `200 OK` | 요청 성공 |
| `400 Bad Request` | 잘못된 요청 (파일 형식 오류, 필수 파라미터 누락 등) |
| `500 Internal Server Error` | 서버 내부 오류 |

### 에러 응답 형식

```json
{
  "detail": "에러 메시지"
}
```

또는 (마인드맵 생성의 경우):

```json
{
  "success": false,
  "error": "에러 메시지"
}
```

### 일반적인 에러 상황

1. **지원하지 않는 파일 형식**
   ```json
   {
     "detail": "지원하지 않는 파일 형식입니다. 허용된 형식: .wav, .mp3, .m4a, .3gp, .aac, .ogg, .flac, .wma"
   }
   ```

2. **파일 업로드 실패**
   ```json
   {
     "detail": "오류 발생: 파일을 읽을 수 없습니다"
   }
   ```

3. **음성인식 실패**
   ```json
   {
     "detail": "음성인식에 실패했습니다"
   }
   ```

---

## 사용 예제

### cURL 예제

#### 기본 음성인식

```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@audio.mp3" \
  -F "language=korean" \
  -F "model=base"
```

#### 화자별 음성인식

```bash
curl -X POST "http://localhost:8000/transcribe-with-speakers" \
  -F "file=@audio.mp3" \
  -F "language=korean" \
  -F "model=base"
```

#### 마인드맵 생성

```bash
curl -X POST "http://localhost:8000/generate-mindmap" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "대출 상담을 받고 싶습니다. 금리가 높아서 부담이 됩니다."
  }'
```

#### 헬스 체크

```bash
curl -X GET "http://localhost:8000/health"
```

---

### Python 예제

#### 기본 음성인식

```python
import requests

# 파일 업로드 및 음성인식
with open("audio.mp3", "rb") as f:
    response = requests.post(
        "http://localhost:8000/transcribe",
        files={"file": f},
        data={
            "language": "korean",
            "model": "base"
        }
    )

if response.status_code == 200:
    result = response.json()
    print(f"인식된 텍스트: {result['text']}")
else:
    print(f"오류: {response.json()}")
```

#### 화자별 음성인식

```python
import requests

# 파일 업로드 및 화자별 음성인식
with open("audio.mp3", "rb") as f:
    response = requests.post(
        "http://localhost:8000/transcribe-with-speakers",
        files={"file": f},
        data={
            "language": "korean",
            "model": "base"
        }
    )

if response.status_code == 200:
    result = response.json()
    print(f"총 {result['total_segments']}개 구간")
    
    # 각 구간 출력
    for segment in result['results']:
        print(f"[{segment['speaker']}] {segment['start']:.1f}s-{segment['end']:.1f}s: {segment['text']}")
    
    # 화자 통계 출력
    if result['speaker_stats']:
        print("\n=== 화자 통계 ===")
        for speaker, stats in result['speaker_stats'].items():
            print(f"{speaker}: {stats['segment_count']}개 구간, 총 {stats['total_duration']:.1f}초")
else:
    print(f"오류: {response.json()}")
```

#### 마인드맵 생성

```python
import requests
import json

# 마인드맵 생성
response = requests.post(
    "http://localhost:8000/generate-mindmap",
    json={
        "text": "대출 상담을 받고 싶습니다. 금리가 높아서 부담이 됩니다."
    }
)

if response.status_code == 200:
    result = response.json()
    if result['success']:
        mindmap = result['mindmap']
        print(f"중심 키워드: {mindmap['center']}")
        for branch in mindmap['branches']:
            print(f"{branch['name']}: {', '.join(branch['sub_branches'])}")
    else:
        print(f"오류: {result.get('error', '알 수 없는 오류')}")
else:
    print(f"오류: {response.json()}")
```

#### 헬스 체크

```python
import requests

# 서버 상태 확인
response = requests.get("http://localhost:8000/health")
if response.status_code == 200:
    status = response.json()
    print(f"서버 상태: {status['status']}")
    print(f"메시지: {status['message']}")
```

---

### JavaScript (Fetch API) 예제

#### 기본 음성인식

```javascript
// 파일 업로드 및 음성인식
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('language', 'korean');
formData.append('model', 'base');

fetch('http://localhost:8000/transcribe', {
  method: 'POST',
  body: formData
})
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log('인식된 텍스트:', data.text);
    } else {
      console.error('오류:', data.detail);
    }
  })
  .catch(error => console.error('요청 실패:', error));
```

#### 화자별 음성인식

```javascript
// 파일 업로드 및 화자별 음성인식
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('language', 'korean');
formData.append('model', 'base');

fetch('http://localhost:8000/transcribe-with-speakers', {
  method: 'POST',
  body: formData
})
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log(`총 ${data.total_segments}개 구간`);
      
      // 각 구간 출력
      data.results.forEach(segment => {
        console.log(`[${segment.speaker}] ${segment.start}s-${segment.end}s: ${segment.text}`);
      });
      
      // 화자 통계 출력
      if (data.speaker_stats) {
        console.log('\n=== 화자 통계 ===');
        Object.entries(data.speaker_stats).forEach(([speaker, stats]) => {
          console.log(`${speaker}: ${stats.segment_count}개 구간, 총 ${stats.total_duration}초`);
        });
      }
    } else {
      console.error('오류:', data.detail);
    }
  })
  .catch(error => console.error('요청 실패:', error));
```

#### 마인드맵 생성

```javascript
// 마인드맵 생성
fetch('http://localhost:8000/generate-mindmap', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    text: '대출 상담을 받고 싶습니다. 금리가 높아서 부담이 됩니다.'
  })
})
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      const mindmap = data.mindmap;
      console.log(`중심 키워드: ${mindmap.center}`);
      mindmap.branches.forEach(branch => {
        console.log(`${branch.name}: ${branch.sub_branches.join(', ')}`);
      });
    } else {
      console.error('오류:', data.error);
    }
  })
  .catch(error => console.error('요청 실패:', error));
```

#### 헬스 체크

```javascript
// 서버 상태 확인
fetch('http://localhost:8000/health')
  .then(response => response.json())
  .then(data => {
    console.log(`서버 상태: ${data.status}`);
    console.log(`메시지: ${data.message}`);
  })
  .catch(error => console.error('요청 실패:', error));
```

---

## 제한사항

### 파일 크기 제한

- 현재 명시적인 파일 크기 제한은 없지만, 서버 리소스에 따라 제한될 수 있습니다.
- 권장 최대 파일 크기: 100MB

### 처리 시간

- 파일 길이와 선택한 모델에 따라 처리 시간이 달라집니다.
- 짧은 오디오 (1분 미만): 약 5-10초
- 중간 오디오 (1-5분): 약 10-30초
- 긴 오디오 (5분 이상): 30초 이상

### 동시 요청

- 현재 버전에서는 동시 요청 처리에 대한 명시적인 제한이 없습니다.
- 프로덕션 환경에서는 서버 리소스에 따라 제한이 필요할 수 있습니다.

### 화자분석 제한사항

- 화자분석 기능은 Hugging Face 토큰이 서버에 설정되어 있어야 합니다.
- 최소 2명 이상의 화자가 있는 오디오에서 가장 정확한 결과를 제공합니다.
- 단일 화자 오디오에서는 화자 구분이 제대로 작동하지 않을 수 있습니다.

---

## 추가 리소스

- **API 문서 (Swagger UI)**: `http://localhost:8000/docs`
- **ReDoc 문서**: `http://localhost:8000/redoc`
- **프로젝트 저장소**: [GitHub](https://github.com/your-username/WhisperSTT)

---

## 문의 및 지원

API 사용 중 문제가 발생하거나 질문이 있으시면 이슈를 등록해 주세요.

---

**문서 버전**: 1.0.0  
**최종 업데이트**: 2024년



