# WhisperSTT 사용 스펙

외부에서 WhisperSTT API를 사용하기 위한 스펙 문서입니다.

## 📋 목차

-   [서비스 개요](#서비스-개요)
-   [API 기본 정보](#api-기본-정보)
-   [지원 기능](#지원-기능)
-   [API 엔드포인트 스펙](#api-엔드포인트-스펙)
-   [요청/응답 형식](#요청응답-형식)
-   [에러 처리](#에러-처리)
-   [사용 예제](#사용-예제)
-   [제한사항 및 주의사항](#제한사항-및-주의사항)

---

## 서비스 개요

WhisperSTT는 음성인식 및 화자분석을 제공하는 REST API 서비스입니다.

### 제공 기능

-   🎤 **음성인식**: 오디오 파일을 텍스트로 변환
-   👥 **화자분석**: 다중 화자 대화에서 화자 구분 및 분석
-   📊 **통계 분석**: 화자별 발화 시간 및 구간 통계
-   🗺️ **마인드맵 생성**: 텍스트 분석을 통한 마인드맵 구조 생성

### 사용 사례

-   회의록 자동 작성
-   인터뷰 전사
-   음성 강의 자동 필기
-   고객 상담 기록 분석
-   다중 화자 대화 분석

---

## API 기본 정보

### 기본 URL

```
http://localhost:8000
```

또는 배포된 서버 주소

### API 버전

`1.0.0`

### 인증

현재 버전에서는 인증이 필요하지 않습니다.

**참고**: 화자분석 기능은 서버 측에서 Hugging Face 토큰이 설정되어 있어야 합니다.

### Content-Type

-   파일 업로드: `multipart/form-data`
-   JSON 요청: `application/json`
-   응답: `application/json`

---

## 지원 기능

### 지원 오디오 형식

-   `.wav` - WAV 오디오 파일
-   `.mp3` - MP3 오디오 파일
-   `.m4a` - M4A 오디오 파일
-   `.3gp` - 3GP 오디오 파일
-   `.aac` - AAC 오디오 파일
-   `.ogg` - OGG 오디오 파일
-   `.flac` - FLAC 오디오 파일
-   `.wma` - WMA 오디오 파일

### 지원 언어

-   `korean` (기본값) - 한국어
-   `english` - 영어
-   `japanese` - 일본어
-   기타 OpenAI Whisper가 지원하는 모든 언어

### 음성인식 모델

| 모델     | 속도      | 정확도    | 메모리 사용량 |
| -------- | --------- | --------- | ------------- |
| `tiny`   | 매우 빠름 | 낮음      | 낮음          |
| `base`   | 빠름      | 보통      | 보통 (기본값) |
| `small`  | 보통      | 높음      | 높음          |
| `medium` | 느림      | 매우 높음 | 매우 높음     |
| `large`  | 매우 느림 | 최고      | 최고          |

---

## API 엔드포인트 스펙

### 1. 상태 확인

#### GET /api/status

API 서버 상태 및 엔드포인트 목록 조회

**요청**

```http
GET /api/status
```

**응답**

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

---

#### GET /health

서버 헬스 체크

**요청**

```http
GET /health
```

**응답**

```json
{
	"status": "healthy",
	"message": "서버가 정상적으로 작동 중입니다"
}
```

---

### 2. 음성인식

#### POST /transcribe

기본 음성인식 - 오디오 파일을 텍스트로 변환

**요청**

```http
POST /transcribe
Content-Type: multipart/form-data
```

**요청 파라미터**

| 파라미터   | 타입   | 필수 | 기본값   | 설명                                                      |
| ---------- | ------ | ---- | -------- | --------------------------------------------------------- |
| `file`     | File   | ✅   | -        | 업로드할 오디오 파일                                      |
| `language` | String | ❌   | `korean` | 음성 언어                                                 |
| `model`    | String | ❌   | `base`   | Whisper 모델 (`tiny`, `base`, `small`, `medium`, `large`) |

**응답**

```json
{
	"success": true,
	"text": "인식된 텍스트 내용",
	"language": "korean",
	"model": "base"
}
```

**에러 응답**

```json
{
	"detail": "에러 메시지"
}
```

---

#### POST /transcribe-with-speakers

화자별 음성인식 - 다중 화자 대화에서 화자를 구분하여 텍스트 변환

**요청**

```http
POST /transcribe-with-speakers
Content-Type: multipart/form-data
```

**요청 파라미터**

| 파라미터   | 타입   | 필수 | 기본값   | 설명                 |
| ---------- | ------ | ---- | -------- | -------------------- |
| `file`     | File   | ✅   | -        | 업로드할 오디오 파일 |
| `language` | String | ❌   | `korean` | 음성 언어            |
| `model`    | String | ❌   | `base`   | Whisper 모델         |

**응답**

```json
{
	"success": true,
	"results": [
		{
			"speaker": "SPEAKER_00",
			"start": 0.0,
			"end": 3.5,
			"text": "첫 번째 화자의 발화 내용"
		},
		{
			"speaker": "SPEAKER_01",
			"start": 3.5,
			"end": 7.2,
			"text": "두 번째 화자의 발화 내용"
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

-   `results`: 화자별 발화 구간 배열
    -   `speaker`: 화자 식별자 (예: `SPEAKER_00`, `SPEAKER_01`)
    -   `start`: 구간 시작 시간 (초, float)
    -   `end`: 구간 종료 시간 (초, float)
    -   `text`: 인식된 텍스트 (string)
-   `speaker_stats`: 화자별 통계 정보 (object)
    -   `segment_count`: 발화 구간 수 (integer)
    -   `total_duration`: 총 발화 시간 (초, float)
    -   `average_duration`: 평균 발화 시간 (초, float)
-   `total_segments`: 전체 구간 수 (integer)

---

### 3. 마인드맵 생성

#### POST /generate-mindmap

텍스트를 분석하여 금융 상담 관련 마인드맵 구조 생성

**요청**

```http
POST /generate-mindmap
Content-Type: application/json
```

**요청 본문**

```json
{
	"text": "분석할 텍스트 내용"
}
```

**요청 파라미터**

| 파라미터 | 타입   | 필수 | 설명          |
| -------- | ------ | ---- | ------------- |
| `text`   | String | ✅   | 분석할 텍스트 |

**응답**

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
			}
		],
		"center_frequency": 3
	}
}
```

**응답 필드 설명**

-   `center`: 중심 키워드 (string)
-   `branches`: 분기 배열 (array)
    -   `name`: 카테고리 이름 (string)
    -   `sub_branches`: 서브 키워드 배열 (array of string)
    -   `frequency`: 키워드 빈도수 (integer)
-   `center_frequency`: 중심 키워드 빈도수 (integer)

---

### 4. 유틸리티

#### DELETE /cleanup

임시 파일 정리 (수동 호출용)

**요청**

```http
DELETE /cleanup
```

**응답**

```json
{
	"success": true,
	"message": "5개의 임시 파일이 삭제되었습니다"
}
```

**참고**: 일반적으로 임시 파일은 자동으로 정리되므로 수동 호출이 필요하지 않습니다.

---

## 요청/응답 형식

### 요청 형식

#### 파일 업로드 요청

```http
POST /transcribe HTTP/1.1
Host: localhost:8000
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary7MA4YWxkTrZu0gW

------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="file"; filename="audio.mp3"
Content-Type: audio/mpeg

[파일 바이너리 데이터]
------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="language"

korean
------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="model"

base
------WebKitFormBoundary7MA4YWxkTrZu0gW--
```

#### JSON 요청

```http
POST /generate-mindmap HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "text": "대출 상담을 받고 싶습니다."
}
```

### 응답 형식

모든 응답은 JSON 형식입니다.

**성공 응답**

```json
{
  "success": true,
  ...
}
```

**에러 응답**

```json
{
	"detail": "에러 메시지"
}
```

또는 (마인드맵의 경우)

```json
{
	"success": false,
	"error": "에러 메시지"
}
```

---

## 에러 처리

### HTTP 상태 코드

| 상태 코드                   | 설명                                                |
| --------------------------- | --------------------------------------------------- |
| `200 OK`                    | 요청 성공                                           |
| `400 Bad Request`           | 잘못된 요청 (파일 형식 오류, 필수 파라미터 누락 등) |
| `500 Internal Server Error` | 서버 내부 오류                                      |

### 일반적인 에러

#### 지원하지 않는 파일 형식

```json
{
	"detail": "지원하지 않는 파일 형식입니다. 허용된 형식: .wav, .mp3, .m4a, .3gp, .aac, .ogg, .flac, .wma"
}
```

**상태 코드**: `400 Bad Request`

#### 음성인식 실패

```json
{
	"detail": "음성인식에 실패했습니다"
}
```

**상태 코드**: `500 Internal Server Error`

#### 텍스트 없음 (마인드맵)

```json
{
	"success": false,
	"error": "텍스트가 없습니다"
}
```

**상태 코드**: `200 OK` (응답 본문에 `success: false` 포함)

---

## 사용 예제

### cURL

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
  -d '{"text": "대출 상담을 받고 싶습니다."}'
```

---

### Python

#### 기본 음성인식

```python
import requests

with open("audio.mp3", "rb") as f:
    response = requests.post(
        "http://localhost:8000/transcribe",
        files={"file": f},
        data={"language": "korean", "model": "base"}
    )

if response.status_code == 200:
    result = response.json()
    print(f"인식된 텍스트: {result['text']}")
```

#### 화자별 음성인식

```python
import requests

with open("audio.mp3", "rb") as f:
    response = requests.post(
        "http://localhost:8000/transcribe-with-speakers",
        files={"file": f},
        data={"language": "korean", "model": "base"}
    )

if response.status_code == 200:
    result = response.json()
    print(f"총 {result['total_segments']}개 구간")

    for segment in result['results']:
        print(f"[{segment['speaker']}] {segment['start']:.1f}s-{segment['end']:.1f}s: {segment['text']}")
```

#### 마인드맵 생성

```python
import requests

response = requests.post(
    "http://localhost:8000/generate-mindmap",
    json={"text": "대출 상담을 받고 싶습니다."}
)

if response.status_code == 200:
    result = response.json()
    if result['success']:
        mindmap = result['mindmap']
        print(f"중심 키워드: {mindmap['center']}")
```

---

### JavaScript (Fetch API)

#### 기본 음성인식

```javascript
const formData = new FormData();
formData.append("file", fileInput.files[0]);
formData.append("language", "korean");
formData.append("model", "base");

fetch("http://localhost:8000/transcribe", {
	method: "POST",
	body: formData,
})
	.then((response) => response.json())
	.then((data) => {
		if (data.success) {
			console.log("인식된 텍스트:", data.text);
		}
	});
```

#### 화자별 음성인식

```javascript
const formData = new FormData();
formData.append("file", fileInput.files[0]);
formData.append("language", "korean");
formData.append("model", "base");

fetch("http://localhost:8000/transcribe-with-speakers", {
	method: "POST",
	body: formData,
})
	.then((response) => response.json())
	.then((data) => {
		if (data.success) {
			console.log(`총 ${data.total_segments}개 구간`);
			data.results.forEach((segment) => {
				console.log(`[${segment.speaker}] ${segment.start}s-${segment.end}s: ${segment.text}`);
			});
		}
	});
```

#### 마인드맵 생성

```javascript
fetch("http://localhost:8000/generate-mindmap", {
	method: "POST",
	headers: {
		"Content-Type": "application/json",
	},
	body: JSON.stringify({
		text: "대출 상담을 받고 싶습니다.",
	}),
})
	.then((response) => response.json())
	.then((data) => {
		if (data.success) {
			console.log(`중심 키워드: ${data.mindmap.center}`);
		}
	});
```

---

## 제한사항 및 주의사항

### 파일 크기 제한

-   명시적인 파일 크기 제한은 없지만, 서버 리소스에 따라 제한될 수 있습니다.
-   권장 최대 파일 크기: 100MB

### 처리 시간

파일 길이와 선택한 모델에 따라 처리 시간이 달라집니다:

-   짧은 오디오 (1분 미만): 약 5-10초
-   중간 오디오 (1-5분): 약 10-30초
-   긴 오디오 (5분 이상): 30초 이상

### 동시 요청

-   현재 버전에서는 동시 요청 처리에 대한 명시적인 제한이 없습니다.
-   프로덕션 환경에서는 서버 리소스에 따라 제한이 필요할 수 있습니다.

### 화자분석 제한사항

-   화자분석 기능은 서버 측에서 Hugging Face 토큰이 설정되어 있어야 합니다.
-   최소 2명 이상의 화자가 있는 오디오에서 가장 정확한 결과를 제공합니다.
-   단일 화자 오디오에서는 화자 구분이 제대로 작동하지 않을 수 있습니다.

### 모델 선택 가이드

-   **빠른 처리 필요**: `tiny` 또는 `base` 모델 사용
-   **높은 정확도 필요**: `small`, `medium`, 또는 `large` 모델 사용
-   **메모리 제약**: `tiny` 또는 `base` 모델 사용

### 오디오 품질 권장사항

-   명확한 음질의 오디오에서 더 정확한 결과를 얻을 수 있습니다.
-   배경 소음이 적을수록 좋습니다.
-   샘플링 레이트: 16kHz 이상 권장

---

## 추가 리소스

-   **상세 API 문서**: [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)
-   **프로젝트 README**: [README.md](./README.md)
-   **API 문서 (Swagger UI)**: `http://localhost:8000/docs`
-   **ReDoc 문서**: `http://localhost:8000/redoc`

---

**문서 버전**: 1.0.0  
**최종 업데이트**: 2024년
