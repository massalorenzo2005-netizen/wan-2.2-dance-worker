import requests
import base64
import time
import json
import os

# --- ACCESS CONFIGURATION ---
API_KEY = "YOUR_RUNPOD_API_KEY"
ENDPOINT_ID = "YOUR_ENDPOINT_ID"  # e.g., "vll...xxxxx"

# --- INPUT FILES ---
IMAGE_PATH = "my_girlfriend.png"   # Put your image here
VIDEO_PATH = "dance_video.mp4"     # Put the viral dance video here

def encode_file(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def run_job():
    url = f"https://api.runpod.ai/v2/{ENDPOINT_ID}/run"
    
    print(f"Encoding files... ({IMAGE_PATH}, {VIDEO_PATH})")
    payload = {
        "input": {
            "image": encode_file(IMAGE_PATH),
            "video": encode_file(VIDEO_PATH),
            "prompt": "a beautiful girl dancing, 4k, high quality"
        }
    }
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    print("Sending request to RunPod...")
    response = requests.post(url, json=payload, headers=headers)
    job = response.json()
    job_id = job["id"]
    print(f"Job started: {job_id}")
    
    # Poll for status
    status_url = f"https://api.runpod.ai/v2/{ENDPOINT_ID}/status/{job_id}"
    while True:
        res = requests.get(status_url, headers=headers).json()
        status = res["status"]
        print(f"Status: {status}")
        
        if status == "COMPLETED":
            output = res["output"]
            if "video" in output:
                video_data = base64.b64decode(output["video"])
                with open("final_dance.mp4", "wb") as f:
                    f.write(video_data)
                print("SUCCESS! Video saved to 'final_dance.mp4'")
            else:
                print("Job completed but no video returned:", output)
            break
            
        elif status == "FAILED":
            print("Job failed:", res.get("error"))
            break
            
        time.sleep(5)

if __name__ == "__main__":
    if not os.path.exists(IMAGE_PATH):
        print(f"Error: {IMAGE_PATH} not found. Please add a test image.")
    elif not os.path.exists(VIDEO_PATH):
        print(f"Error: {VIDEO_PATH} not found. Please add a test video.")
    else:
        run_job()
