import requests
import os

API_BASE_URL = "http://localhost:8000"
AUDIO_FILE = "./record/2024.mp3"

def test_transcribe():
    print(f"Testing /transcribe with {AUDIO_FILE}...")
    if not os.path.exists(AUDIO_FILE):
        print(f"File not found: {AUDIO_FILE}")
        return

    try:
        with open(AUDIO_FILE, "rb") as f:
            files = {"file": f}
            data = {"language": "korean", "model": "tiny"} # Use tiny for speed
            response = requests.post(f"{API_BASE_URL}/transcribe", files=files, data=data)
            
        if response.status_code == 200:
            print("✅ /transcribe Success!")
            print(str(response.json())[:200] + "...")
        else:
            print(f"❌ /transcribe Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_transcribe()
