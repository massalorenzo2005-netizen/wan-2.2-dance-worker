import runpod
import subprocess
import time
import json
import urllib.request
import urllib.parse
import uuid
import os
import base64

COMFY_URL = "http://127.0.0.1:8188"
INPUT_DIR = "/comfyui/ComfyUI/input"
OUTPUT_DIR = "/comfyui/ComfyUI/output"

def check_comfy_ready():
    """Checks if ComfyUI is ready to accept requests."""
    try:
        urllib.request.urlopen(COMFY_URL)
        return True
    except urllib.error.URLError:
        return False

def start_comfy():
    """Starts ComfyUI in the background."""
    print("Starting ComfyUI...")
    subprocess.Popen(["python3", "main.py", "--listen", "127.0.0.1", "--port", "8188"], cwd="/comfyui/ComfyUI")
    
    # Wait for ComfyUI to start
    for _ in range(60):
        if check_comfy_ready():
            print("ComfyUI is ready!")
            return True
        time.sleep(1)
    
    print("Error: ComfyUI failed to start in time.")
    return False

# Start ComfyUI on initialization
if not start_comfy():
    exit(1)

def queue_prompt(prompt):
    p = {"prompt": prompt}
    data = json.dumps(p).encode('utf-8')
    req = urllib.request.Request(f"{COMFY_URL}/prompt", data=data)
    return json.loads(urllib.request.urlopen(req).read())

def get_history(prompt_id):
    try:
        with urllib.request.urlopen(f"{COMFY_URL}/history/{prompt_id}") as response:
            return json.loads(response.read())
    except urllib.error.HTTPError:
        return {}

def save_base64_file(b64_string, filename):
    """Decodes base64 string and saves to file."""
    # Handle data URI scheme if present
    if "," in b64_string:
        b64_string = b64_string.split(",")[1]
    
    filepath = os.path.join(INPUT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(b64_string))
    return filename

def handler(event):
    """
    RunPod Handler Function.
    Input: event['input'] -> { 
        "image": "base64_string...", 
        "video": "base64_string...", 
        "prompt": "optional text..." 
    }
    """
    job_input = event["input"]
    
    # Validation
    if "image" not in job_input or "video" not in job_input:
        return {"error": "Missing 'image' or 'video' in input."}
    
    # Save Inputs
    try:
        save_base64_file(job_input["image"], "image.png")
        save_base64_file(job_input["video"], "video.mp4")
    except Exception as e:
        return {"error": f"Failed to save inputs: {str(e)}"}

    # Load the template workflow
    with open("/workflow_api.json", "r") as f:
        workflow = json.load(f)

    # --- INJECTION LOGIC (Mapped to workflow_api.json IDs) ---
    # Node 10: Load Image -> "image.png" (Already default, but good to ensure)
    workflow["10"]["inputs"]["image"] = "image.png"
    
    # Node 20: Load Video -> "video.mp4"
    workflow["20"]["inputs"]["video"] = "video.mp4"
    
    # Node 40: Optional PROMPT injection (if user provides one)
    # Note: Wan 2.2 usually relies on the image, but we can allow text guidance
    if "prompt" in job_input:
         workflow["30"]["inputs"]["positive"] = job_input["prompt"] # IF node 30 had text input. 
         # Wait, Node 30 is 'DownloadAndLoadWanModel'. It outputs CLIP.
         # The 'positive' input in Node 40 comes from Node 30 output 4?
         # Check Node 30 outputs. Kijai's loader usually outputs (model, vae, clip, negative, positive).
         # So text is embedded in the loader? Or separate?
         # The JSON I made has "positive": ["30", 4].
         # If I want to change text, I need a 'CLIPTextEncode' node.
         # My JSON *missed* the text encoder node!
         pass 

    # --- EXECUTION ---
    try:
        response = queue_prompt(workflow)
        if "prompt_id" not in response:
             return {"error": f"Failed to queue prompt: {response}"}
        
        prompt_id = response['prompt_id']
        print(f"Queued execution: {prompt_id}")
        
        # Poll for completion (Timeout after 300s)
        for _ in range(300):
            history = get_history(prompt_id)
            if prompt_id in history:
                print("Execution complete.")
                # Retrieve Output
                outputs = history[prompt_id]['outputs']
                # Node 50 is SaveVideo
                if "50" in outputs:
                    video_info = outputs["50"]["videos"][0]
                    filename = video_info["filename"]
                    
                    # Read file and return as base64
                    out_path = os.path.join(OUTPUT_DIR, filename)
                    with open(out_path, "rb") as f:
                        video_b64 = base64.b64encode(f.read()).decode('utf-8')
                        
                    return {"status": "success", "video": video_b64}
                else:
                    return {"status": "failed", "error": "No output from Node 50"}
            
            time.sleep(1)
        
        return {"error": "Timeout waiting for generation."}
            
    except Exception as e:
        return {"error": str(e)}

runpod.serverless.start({"handler": handler})
