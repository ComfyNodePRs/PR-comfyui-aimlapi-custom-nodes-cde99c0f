#!/bin/bash

# AI/ML API ComfyUI Nodes Installation Script
# Updated for ComfyUI Desktop App + UV

echo "==================================================="
echo "AI/ML API ComfyUI Nodes Installation"
echo "==================================================="
echo ""

# Detect ComfyUI user directory (where custom_nodes should be)
if [ -d "$HOME/ComfyUI/custom_nodes" ]; then
    COMFYUI_DIR="$HOME/ComfyUI"
elif [ -d "../../ComfyUI/custom_nodes" ]; then
    COMFYUI_DIR="../../ComfyUI"
elif [ -d "../ComfyUI/custom_nodes" ]; then
    COMFYUI_DIR="../ComfyUI"
else
    echo "ComfyUI user directory not found!"
    echo "Expected: $HOME/ComfyUI/custom_nodes"
    read -p "Enter your ComfyUI user directory path: " COMFYUI_DIR
fi

echo "Using ComfyUI directory: $COMFYUI_DIR"
echo ""

# Create custom_nodes directory if it doesn't exist
CUSTOM_NODES_DIR="$COMFYUI_DIR/custom_nodes/aimlapi_nodes"
mkdir -p "$CUSTOM_NODES_DIR"

echo "Installing nodes to: $CUSTOM_NODES_DIR"
echo ""

# Copy files
echo "Copying node files..."
cp __init__.py "$CUSTOM_NODES_DIR/"
cp AGENTS.md "$CUSTOM_NODES_DIR/"
cp aimlapi_node_registry.py "$CUSTOM_NODES_DIR/"
cp aimlapi_shared.py "$CUSTOM_NODES_DIR/"
cp aimlapi_image_generator.py "$CUSTOM_NODES_DIR/"
cp aimlapi_image_editor.py "$CUSTOM_NODES_DIR/"
cp aimlapi_video_generator.py "$CUSTOM_NODES_DIR/"
cp aimlapi_video_with_audio.py "$CUSTOM_NODES_DIR/"
cp aimlapi_video_first_last.py "$CUSTOM_NODES_DIR/"
[ -f requirements.txt ] && cp requirements.txt "$CUSTOM_NODES_DIR/"
[ -f README.md ] && cp README.md "$CUSTOM_NODES_DIR/"
[ -f example_workflow.json ] && cp example_workflow.json "$CUSTOM_NODES_DIR/"

echo "Files copied successfully!"
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
echo ""

# Try to find Python in ComfyUI virtual environment
PYTHON_CMD=""

if [ -f "$COMFYUI_DIR/.venv/bin/python" ]; then
    PYTHON_CMD="$COMFYUI_DIR/.venv/bin/python"
    echo "Found Python at: $PYTHON_CMD"
elif [ -f "$COMFYUI_DIR/venv/bin/python" ]; then
    PYTHON_CMD="$COMFYUI_DIR/venv/bin/python"
    echo "Found Python at: $PYTHON_CMD"
else
    echo "Could not find ComfyUI Python environment"
    echo "Please install dependencies manually:"
    echo ""
    echo "  cd $COMFYUI_DIR"
    echo "  source .venv/bin/activate"
    echo "  uv pip install requests pillow numpy"
    echo ""
    echo "Or:"
    echo "  $COMFYUI_DIR/.venv/bin/python -m pip install requests pillow numpy"
    echo ""
    PYTHON_CMD=""
fi

if [ -n "$PYTHON_CMD" ]; then
    # Check if uv is available
    if command -v uv &> /dev/null; then
        echo "Installing with uv..."
        cd "$COMFYUI_DIR"
        uv pip install --python "$PYTHON_CMD" requests pillow numpy 2>/dev/null
        
        if [ $? -eq 0 ]; then
            echo "Dependencies installed with uv"
        else
            echo "uv install failed, trying pip..."
            "$PYTHON_CMD" -m pip install requests pillow numpy 2>/dev/null
            if [ $? -eq 0 ]; then
                echo "Dependencies installed with pip"
            else
                echo "Could not install dependencies automatically"
                echo "Please install manually: uv pip install requests pillow numpy"
            fi
        fi
    else
        echo "Installing with pip..."
        "$PYTHON_CMD" -m pip install requests pillow numpy 2>/dev/null
        
        if [ $? -eq 0 ]; then
            echo "Dependencies installed with pip"
        else
            echo "Could not install dependencies automatically"
            echo "Please install manually:"
            echo "  cd $COMFYUI_DIR"
            echo "  uv pip install requests pillow numpy"
        fi
    fi
fi

echo ""
echo "==================================================="
echo "Installation Complete!"
echo "==================================================="
echo ""
echo "Next steps:"
echo "1. Get your API key from: https://aimlapi.com/app/keys"
echo "2. Restart ComfyUI desktop app"
echo "3. Look for 'AI/ML API' category in the node menu"
echo "4. Load example_workflow.json for a working example"
echo ""
echo "Files installed in:"
echo "  $CUSTOM_NODES_DIR"
echo ""
echo "Documentation:"
echo "  README.md - Usage and installation details"
echo "  AGENTS.md - Development guidelines"
echo "==================================================="
