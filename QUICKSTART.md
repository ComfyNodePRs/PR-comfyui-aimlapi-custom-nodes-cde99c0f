# Quick Start for Your Setup

## Your Configuration

- **ComfyUI**: Desktop App at `/Applications/ComfyUI.app/`
- **User Directory**: `/Users/konrad/ComfyUI/`
- **Python**: `/Users/konrad/ComfyUI/.venv/bin/python`
- **Package Manager**: `uv`

## Fastest Install (3 Commands)

```bash
# 1. Copy files (you're already in ai_ml_api_custom_nodes directory)
cp aimlapi_image_nodes.py __init__.py ~/ComfyUI/custom_nodes/aimlapi_nodes/

# 2. Install dependencies with uv
cd ~/ComfyUI && uv pip install requests pillow

# 3. Restart ComfyUI desktop app
```

Done! 🎉

## Alternative: Use the Install Script

```bash
cd ~/wherever/ai_ml_api_custom_nodes
chmod +x install.sh
./install.sh
```

The updated script now:

- Detects `uv` automatically
- Finds your ComfyUI `.venv` Python
- Works with desktop app structure
- Falls back to manual instructions if needed

## Check If It Worked

After restarting ComfyUI:

1. **Look in the node menu** for category: "AI/ML API"
2. **Check console logs** for:

   ```
   0.0 seconds: /Users/konrad/ComfyUI/custom_nodes/aimlapi_nodes
   ```

## Do You Already Have Dependencies?

Quick check:

```bash
/Users/konrad/ComfyUI/.venv/bin/python -c "import requests, PIL, numpy, torch; print('✅ All good!')"
```

If it says "✅ All good!" then you don't need to install anything!

## Manual Dependency Install

If needed:

**Option 1: Using uv (recommended for you)**

```bash
cd ~/ComfyUI
uv pip install requests pillow numpy
```

**Option 2: Using pip directly**

```bash
/Users/konrad/ComfyUI/.venv/bin/python -m pip install requests pillow numpy
```

**Option 3: Activate venv first**

```bash
cd ~/ComfyUI
source .venv/bin/activate
pip install requests pillow numpy
```

## Verify the Node Files

Check that these files exist:

```bash
ls -l ~/ComfyUI/custom_nodes/aimlapi_nodes/
```

You should see:

- `aimlapi_image_nodes.py` (the main node)
- `__init__.py` (required for Python imports)

## First Test

1. Restart ComfyUI completely (Quit → Reopen)
2. Create new workflow
3. Right-click → Add Node → Search "AI/ML"
4. You should see:
   - AI/ML API Image Generator
   - AI/ML API Image Editor

## Get Your API Key

Before you can use the nodes:

1. Go to <https://aimlapi.com/app/keys>
2. Generate a new API key
3. Copy it
4. Paste into the node's `api_key` field (will show as ******)

## Quick Test Workflow

**Simple test:**

1. Add node: `AI/ML API Image Generator`
2. Set:
   - `api_key`: [your key]
   - `model`: `google/nano-banana-pro`
   - `prompt`: "a red apple"
   - `resolution`: `1K`
3. Add node: `PreviewImage`
4. Connect Generator → PreviewImage
5. Queue prompt

**You should see debug logs in console:**

```
[AI/ML API] Requesting with payload: {...}
[AI/ML API] Response received: ['data']
[AI/ML API] Successfully generated 1 image(s)
```

## Troubleshooting

### "No module named 'requests'"

```bash
cd ~/ComfyUI
uv pip install requests pillow
```

### "No AI/ML API category"

- Check files are in: `~/ComfyUI/custom_nodes/aimlapi_nodes/`
- Restart ComfyUI completely
- Check console for errors

### "403 Forbidden"

- Check API key is valid
- Check credit balance at <https://aimlapi.com/app/billing>

### Still Issues?

See `TROUBLESHOOTING.md` for comprehensive guide.

---

**That's it!** With `uv` and the desktop app, it's super simple. Just copy files, install deps, restart.
