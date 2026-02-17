# Base image from RunPod (Official & Stable)
# Contains: Python 3.10, CUDA 11.8/12.1, PyTorch 2.x
FROM runpod/pytorch:2.1.0-py3.10-cuda11.8.0-devel-ubuntu22.04

# Core System Dependencies
RUN apt-get update && apt-get install -y \
    git \
    wget \
    ffmpeg \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements for the Handler and ComfyUI
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

# Setup ComfyUI Directory
WORKDIR /comfyui

# Copy the "Brain" of the worker
COPY handler.py /handler.py
COPY start.sh /start.sh
COPY workflow_api.json /workflow_api.json

# Make the start script executable
RUN chmod +x /start.sh

# The entrypoint is the startup script which handles node installation + server start
CMD ["/start.sh"]
