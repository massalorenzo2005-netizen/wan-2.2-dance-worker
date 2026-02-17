#!/bin/bash

# 1. Clone ComfyUI if not present
if [ ! -d "/comfyui/ComfyUI" ]; then
    echo "Cloning ComfyUI..."
    git clone https://github.com/comfyanonymous/ComfyUI.git /comfyui/ComfyUI
else
    echo "ComfyUI already exists."
fi

# 2. Install Custom Nodes (The "Overlay" Magic)
cd /comfyui/ComfyUI/custom_nodes

# Wan 2.2 Wrapper (Crucial for the Model)
if [ ! -d "ComfyUI-WanVideoWrapper" ]; then
    echo "Installing WanVideoWrapper..."
    git clone https://github.com/kijai/ComfyUI-WanVideoWrapper.git
    pip install -r ComfyUI-WanVideoWrapper/requirements.txt
fi

# DWPose / ControlNet Aux (Crucial for Dance)
if [ ! -d "comfyui_controlnet_aux" ]; then
    echo "Installing ControlNet Aux..."
    git clone https://github.com/Fannovel16/comfyui_controlnet_aux.git
    pip install -r comfyui_controlnet_aux/requirements.txt
fi

# IPAdapter Plus (Crucial for Face/Body Consistency)
if [ ! -d "ComfyUI_IPAdapter_plus" ]; then
    echo "Installing IPAdapter Plus..."
    git clone https://github.com/cubiq/ComfyUI_IPAdapter_plus.git
fi

# VideoHelperSuite (Crucial for Video Input/Output)
if [ ! -d "ComfyUI-VideoHelperSuite" ]; then
    echo "Installing VideoHelperSuite..."
    git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git
    pip install -r ComfyUI-VideoHelperSuite/requirements.txt
fi

# 3. Model Management (Persistent Storage Check)
# Check if /runpod-volume is mounted. If so, symlink models there.
if [ -d "/runpod-volume" ]; then
    echo "Persistent volume detected. Linking models..."
    rm -rf /comfyui/ComfyUI/models
    ln -s /runpod-volume/models /comfyui/ComfyUI/models
else
    echo "WARNING: No persistent volume found. Models will be lost on restart."
fi

# 4. Start the Handler
echo "Starting RunPod Handler..."
cd /
python3 -u handler.py
