# Wan 2.2 Dance Transfer - RunPod Serverless Kit

This kit contains everything you need to deploy a **High-Quality Wan 2.2 Dance Transfer** worker on RunPod Serverless.
It fixes the common issues of other repos (missing nodes, low quality) by auto-installing the correct dependencies (`WanVideoWrapper`, `DWPose`, `ControlNet`) on startup.

## Files
- `Dockerfile`: Defines the system environment (Official RunPod Base).
- `start.sh`: The startup script that clones ComfyUI and installs the required nodes.
- `requirements.txt`: Python dependencies for the handler.
- `handler.py`: The API bridge that receives your Image+Video and runs the workflow.
- `workflow_api.json`: The "Brain" - a specific ComfyUI workflow for Dance Transfer.

## How to Deploy (Plug & Play)

### Step 1: Create a GitHub Repository
1. Create a new **Private** or **Public** repository on your GitHub (e.g., `wan-2.2-dance-worker`).
2. Upload ALL the files in this folder to the root of that repository.

### Step 2: Create RunPod Endpoint
1. Go to **RunPod Console** -> **Serverless** -> **New Endpoint**.
2. **Container Image**: Select "Web/Repository" or connect your GitHub account.
   - Choose your new `wan-2.2-dance-worker` repo.
   - **Dockerfile Path**: `Dockerfile` (default).
3. **GPU Configuration**:
   - Recommended: **RTX A6000** or **A100** (Wan 2.2 needs VRAM).
   - Disk Size: **50 GB** (strictly needed for models).
4. **Environment Variables**:
   - Key: `HF_TOKEN` (Optional, if you need to download gated models, but Kijai usually handles public ones).
   
### Step 3: Network Volume (CRITICAL)
1. Create a **Network Volume** in RunPod (e.g., 50GB) in the same data center.
2. Mount it to the endpoint at path: `/runpod-volume`.
   - *Reason*: The first time you run, the worker will download ~20GB of models here. Without this, it downloads every time (slow/wasteful).

### Step 4: Test it!
1. Wait for the endpoint to be "Ready".
2. Use the provided `test_client.py` on your computer to send a job.
   ```bash
   python test_client.py
   ```
   (Make sure to edit `test_client.py` with your `ENDPOINT_ID` and `API_KEY`).

## How it Works
When the container starts, `start.sh` checks if `ComfyUI` and `WanVideoWrapper` are installed. If not, it clones them.
Then it starts the API handler.
When you send a request, `handler.py` injects your image and video into the `workflow_api.json` and runs the generation.
