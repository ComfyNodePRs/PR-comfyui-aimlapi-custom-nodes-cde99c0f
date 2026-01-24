# Manual Installation for ComfyUI Desktop App

## Quick Install (No Script Needed)

Since you're using the ComfyUI desktop app with `uv`, just follow these simple steps:

### Step 1: Copy Files

```bash
# You're already in the right directory
cd ~/ComfyUI/custom_nodes/

# Create the folder if it doesn't exist
mkdir -p aimlapi_nodes

# Copy all the Python files
cp ~/Downloads/ai_ml_api_custom_nodes/*.py aimlapi_nodes/
cp ~/Downloads/ai_ml_api_custom_nodes/requirements.txt aimlapi_nodes/
```

Or manually:
1. Go to `/Users/konrad/ComfyUI/custom_nodes/`
2. Create folder `aimlapi_nodes`
3. Copy these files into it:
   - `aimlapi_image_nodes.py`
   - `__init__.py`
   - `requirements.txt`

### Step 2: Install Dependencies with UV

```bash
# Use your ComfyUI virtual environment
cd /Users/konrad/ComfyUI

# Activate venv (if not already active)
source .venv/bin/activate

# Install with uv
uv pip install requests pillow numpy torch
```

**Or if you prefer:**
```bash
# Direct path to your Python
/Users/konrad/ComfyUI/.venv/bin/python -m pip install requests pillow numpy torch
```

**Or use uv directly:**
```bash
cd /Users/konrad/ComfyUI
uv pip install --python .venv/bin/python requests pillow numpy torch
```

### Step 3: Restart ComfyUI

Just restart the ComfyUI desktop app. The nodes should appear in the "AI/ML API" category.

## Verify Installation

After restarting, you should see:
- Two new nodes under "AI/ML API" category:
  - AI/ML API Image Generator
  - AI/ML API Image Editor

## What Dependencies Are Needed?

The node requires:
- `requests` - For API calls
- `Pillow` (PIL) - For image processing
- `numpy` - For array operations
- `torch` - For tensor operations (already in ComfyUI)

Most of these are already installed with ComfyUI. You might only need `requests`.

## Quick Test: Do You Already Have the Dependencies?

```bash
/Users/konrad/ComfyUI/.venv/bin/python -c "import requests, PIL, numpy, torch; print('✅ All dependencies installed!')"
```

If you see "✅ All dependencies installed!" then you're good to go!

If you see an error about missing modules, install them:
```bash
/Users/konrad/ComfyUI/.venv/bin/python -m pip install requests pillow
```

## Troubleshooting

### "Module not found" after restart
- Check that files are in: `/Users/konrad/ComfyUI/custom_nodes/aimlapi_nodes/`
- Check that both `aimlapi_image_nodes.py` and `__init__.py` are present
- Restart ComfyUI completely (quit and reopen)

### "pip: command not found"
- Don't use the install.sh script
- Use manual installation above
- Use `uv` or direct Python path

### Check if nodes loaded
Look in ComfyUI console for:
```
0.0 seconds: /Users/konrad/ComfyUI/custom_nodes/aimlapi_nodes
```

This means the node loaded successfully!

## Desktop App Structure

Your setup:
- **ComfyUI App**: `/Applications/ComfyUI.app/`
- **User Directory**: `/Users/konrad/ComfyUI/`
- **Custom Nodes**: `/Users/konrad/ComfyUI/custom_nodes/`
- **Python**: `/Users/konrad/ComfyUI/.venv/bin/python`
- **Package Manager**: `uv`

## Files You Need

Minimum required files in `/Users/konrad/ComfyUI/custom_nodes/aimlapi_nodes/`:
```
aimlapi_nodes/
├── __init__.py
└── aimlapi_image_nodes.py
```

Optional files:
```
├── requirements.txt
├── README.md
├── BATCHING_GUIDE.md
├── TROUBLESHOOTING.md
└── EXAMPLES.md
```

## One-Line Install (Using UV)

```bash
mkdir -p ~/ComfyUI/custom_nodes/aimlapi_nodes && \
cp ai_ml_api_custom_nodes/{aimlapi_image_nodes.py,__init__.py} ~/ComfyUI/custom_nodes/aimlapi_nodes/ && \
cd ~/ComfyUI && uv pip install requests pillow && \
echo "✅ Installation complete! Restart ComfyUI."
```

---

**That's it!** No complex scripts needed. Just copy the files and restart ComfyUI.
