"""
ComfyUI Custom Nodes for AI/ML API Image Generation
Supports:
- Google Nano Banana Pro (Gemini 3 Pro Image) - Text-to-Image
- Google Nano Banana Pro Edit (Gemini 3 Pro Image Edit) - Image-to-Image  
- ByteDance Seedream 4.5 - Text-to-Image & Image-to-Image
"""

import requests
import torch
import numpy as np
from PIL import Image
import io
import base64


def aspect_ratio_to_size(aspect_ratio: str, resolution: str = "1K") -> str:
    """Convert aspect ratio to pixel size for Seedream with resolution scaling"""
    # Base sizes at 1K
    size_map_1k = {
        '1:1': '1024x1024',
        '16:9': '1920x1080',
        '9:16': '1080x1920',
        '4:3': '1024x768',
        '3:4': '768x1024',
        '3:2': '1152x768',
        '2:3': '768x1152',
        '21:9': '2560x1080',
        '5:4': '1280x1024',
        '4:5': '1024x1280',
    }
    
    # 2K sizes (2x scale)
    size_map_2k = {
        '1:1': '2048x2048',
        '16:9': '2560x1440',
        '9:16': '1440x2560',
        '4:3': '2048x1536',
        '3:4': '1536x2048',
        '3:2': '2304x1536',
        '2:3': '1536x2304',
        '21:9': '3440x1440',
        '5:4': '2048x1638',
        '4:5': '1638x2048',
    }
    
    # 4K sizes
    size_map_4k = {
        '1:1': '4096x4096',
        '16:9': '3840x2160',
        '9:16': '2160x3840',
        '4:3': '4096x3072',
        '3:4': '3072x4096',
        '3:2': '4608x3072',
        '2:3': '3072x4608',
        '21:9': '5120x2160',
        '5:4': '4096x3276',
        '4:5': '3276x4096',
    }
    
    if resolution == "2K":
        return size_map_2k.get(aspect_ratio, '2048x2048')
    elif resolution == "4K":
        return size_map_4k.get(aspect_ratio, '4096x4096')
    else:
        return size_map_1k.get(aspect_ratio, '1024x1024')


class AIMLAPIImageGenerator:
    """
    Text-to-Image generation using Google Nano Banana Pro or ByteDance Seedream 4.5
    """
    
    def __init__(self):
        pass
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "api_key": ("STRING", {
                    "multiline": False,
                    "default": "",
                    "password": True,  # Hide API key in UI
                    "tooltip": "Your AI/ML API key from https://aimlapi.com/app/keys"
                }),
                "model": (["google/nano-banana-pro", "bytedance/seedream-4-5"], {
                    "default": "google/nano-banana-pro",
                    "tooltip": "Select the image generation model"
                }),
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "A serene landscape with mountains and a lake at sunset",
                    "tooltip": "Text description of the image to generate"
                }),
            },
            "optional": {
                "aspect_ratio": (["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "21:9", "5:4", "4:5"], {
                    "default": "1:1",
                    "tooltip": "Aspect ratio of the generated image"
                }),
                "resolution": (["1K", "2K", "4K"], {
                    "default": "1K",
                    "tooltip": "Image resolution"
                }),
                "num_images": ("INT", {
                    "default": 1,
                    "min": 1,
                    "max": 4,
                    "step": 1,
                    "tooltip": "Number of images to generate (Nano Banana only, 1-4)"
                }),
                "seed": ("INT", {
                    "default": -1,
                    "min": -1,
                    "max": 2147483647,
                    "tooltip": "Seed for reproducibility (Seedream only, -1 for random)"
                }),
                "guidance_scale": ("FLOAT", {
                    "default": 3.5,
                    "min": 0.0,
                    "max": 20.0,
                    "step": 0.1,
                    "tooltip": "Guidance scale (Seedream only)"
                }),
                "watermark": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "Add invisible watermark (Seedream only)"
                }),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "generate_image"
    CATEGORY = "AI/ML API"
    
    def generate_image(self, api_key, model, prompt, aspect_ratio="1:1", 
                      resolution="1K", num_images=1, seed=-1, guidance_scale=3.5, watermark=False):
        
        if not api_key or api_key.strip() == "":
            raise ValueError("API key is required. Get one from https://aimlapi.com/app/keys")
        
        url = "https://api.aimlapi.com/v1/images/generations"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Build request payload with model-specific fields (based on TypeScript code)
        payload = {
            "prompt": prompt,
            "model": model,
            "response_format": "url"  # Always request URLs, not base64
        }
        
        # Model-specific configurations
        if model == "bytedance/seedream-4-5":
            # Seedream uses 'size' parameter (e.g. "1024x1024"), NOT 'aspect_ratio'
            payload["size"] = aspect_ratio_to_size(aspect_ratio, resolution)
            payload["watermark"] = watermark
            payload["guidance_scale"] = guidance_scale
            if seed != -1:
                payload["seed"] = seed
        
        elif model == "google/nano-banana-pro":
            # Nano Banana uses 'aspect_ratio' and 'resolution'
            payload["aspect_ratio"] = aspect_ratio
            payload["resolution"] = resolution
            payload["num_images"] = num_images
        
        try:
            print(f"[AI/ML API] Requesting with payload: {payload}")  # Debug logging
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            
            # Check for HTTP errors and provide detailed error message
            if response.status_code != 200:
                error_msg = f"API request failed with status {response.status_code}"
                
                # Try to extract error details from response
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f": {error_data['error']}"
                    elif "message" in error_data:
                        error_msg += f": {error_data['message']}"
                    else:
                        error_msg += f": {error_data}"
                except:
                    error_msg += f": {response.text[:300]}"
                
                # Add helpful tips for common errors
                if response.status_code == 403:
                    error_msg += "\n\nTroubleshooting 403 Forbidden:\n"
                    error_msg += "- Verify your API key is correct at https://aimlapi.com/app/keys\n"
                    error_msg += "- Check if your API key has sufficient credits\n"
                    error_msg += "- Ensure your API key hasn't expired\n"
                    error_msg += "- Try generating a new API key"
                elif response.status_code == 401:
                    error_msg += "\n\nAPI key is invalid or missing. Get a valid key from https://aimlapi.com/app/keys"
                elif response.status_code == 429:
                    error_msg += "\n\nRate limit exceeded. Please wait a moment and try again."
                elif response.status_code >= 500:
                    error_msg += "\n\nAPI server error. Please try again later."
                
                raise ValueError(error_msg)
            
            result = response.json()
            print(f"[AI/ML API] Response received: {list(result.keys())}")  # Debug logging
            
            # Handle different response formats (data vs images) - based on TypeScript code
            image_data_list = None
            if "data" in result and result["data"]:
                # Standard format (Seedream, Imagen, Nano Banana)
                image_data_list = result["data"]
            elif "images" in result and result["images"]:
                # Flux format
                image_data_list = result["images"]
            
            if not image_data_list:
                raise ValueError(f"No images returned from API. Response: {result}")
            
            # Download and convert images
            images = []
            for img_data in image_data_list:
                # Get image URL or base64
                if "url" in img_data:
                    img_response = requests.get(img_data["url"], timeout=30)
                    img_response.raise_for_status()
                    image = Image.open(io.BytesIO(img_response.content))
                elif "b64_json" in img_data and img_data["b64_json"]:
                    image_bytes = base64.b64decode(img_data["b64_json"])
                    image = Image.open(io.BytesIO(image_bytes))
                else:
                    raise ValueError(f"No image URL or base64 data in response: {img_data}")
                
                # Convert to RGB if needed
                if image.mode != "RGB":
                    image = image.convert("RGB")
                
                # Convert PIL Image to torch tensor (ComfyUI format)
                image_np = np.array(image).astype(np.float32) / 255.0
                image_tensor = torch.from_numpy(image_np)[None,]
                images.append(image_tensor)
            
            # Concatenate all images
            if len(images) > 1:
                output = torch.cat(images, dim=0)
            else:
                output = images[0]
            
            print(f"[AI/ML API] Successfully generated {len(images)} image(s)")
            return (output,)
            
        except requests.exceptions.RequestException as e:
            raise ValueError(f"Network error: {str(e)}")
        except Exception as e:
            if "API request failed" in str(e) or "Troubleshooting" in str(e):
                raise  # Re-raise our custom error messages
            raise ValueError(f"Error generating image: {str(e)}")


class AIMLAPIImageEditor:
    """
    Image-to-Image editing using Google Nano Banana Pro Edit or ByteDance Seedream 4.5
    """
    
    def __init__(self):
        pass
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "api_key": ("STRING", {
                    "multiline": False,
                    "default": "",
                    "password": True,  # Hide API key in UI
                    "tooltip": "Your AI/ML API key from https://aimlapi.com/app/keys"
                }),
                "model": (["google/nano-banana-pro-edit", "bytedance/seedream-4-5"], {
                    "default": "google/nano-banana-pro-edit",
                    "tooltip": "Select the image editing model"
                }),
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "Transform the scene to autumn with colorful falling leaves",
                    "tooltip": "Text description of how to edit the image"
                }),
                "image": ("IMAGE", {
                    "tooltip": "Input image(s) to edit (supports batching)"
                }),
            },
            "optional": {
                "aspect_ratio": (["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "21:9", "5:4", "4:5"], {
                    "default": "1:1",
                    "tooltip": "Aspect ratio (Nano Banana only)"
                }),
                "resolution": (["1K", "2K", "4K"], {
                    "default": "1K",
                    "tooltip": "Output image resolution"
                }),
                "num_images": ("INT", {
                    "default": 1,
                    "min": 1,
                    "max": 4,
                    "step": 1,
                    "tooltip": "Number of images to generate (Nano Banana only, 1-4)"
                }),
                "seed": ("INT", {
                    "default": -1,
                    "min": -1,
                    "max": 2147483647,
                    "tooltip": "Seed for reproducibility (Seedream only, -1 for random)"
                }),
                "guidance_scale": ("FLOAT", {
                    "default": 3.5,
                    "min": 0.0,
                    "max": 20.0,
                    "step": 0.1,
                    "tooltip": "Guidance scale (Seedream only)"
                }),
                "watermark": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "Add invisible watermark (Seedream only)"
                }),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "edit_image"
    CATEGORY = "AI/ML API"
    
    def tensor_to_base64(self, tensor):
        """Convert ComfyUI image tensor to base64 string"""
        # Convert tensor to PIL Image
        i = 255. * tensor.cpu().numpy()
        img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))
        
        # Convert to base64
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        img_bytes = buffer.getvalue()
        img_base64 = base64.b64encode(img_bytes).decode('utf-8')
        
        return f"data:image/png;base64,{img_base64}"
    
    def edit_image(self, api_key, model, prompt, image,
                   aspect_ratio="1:1", resolution="1K", num_images=1, 
                   seed=-1, guidance_scale=3.5, watermark=False):
        
        if not api_key or api_key.strip() == "":
            raise ValueError("API key is required. Get one from https://aimlapi.com/app/keys")
        
        url = "https://api.aimlapi.com/v1/images/generations"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Convert input images to base64 (ComfyUI natively supports batching)
        image_urls = []
        for i in range(image.shape[0]):
            img_tensor = image[i]
            img_base64 = self.tensor_to_base64(img_tensor)
            image_urls.append(img_base64)
        
        # Limit to 14 images (API maximum)
        if len(image_urls) > 14:
            print(f"[AI/ML API] Warning: API supports max 14 images, using first 14 of {len(image_urls)}")
            image_urls = image_urls[:14]
        
        # Build request payload based on model
        payload = {
            "model": model,
            "prompt": prompt,
            "image_urls": image_urls,
            "response_format": "url"
        }
        
        # Model-specific configurations
        if model == "google/nano-banana-pro-edit":
            payload["aspect_ratio"] = aspect_ratio
            payload["resolution"] = resolution
            payload["num_images"] = num_images
        
        elif model == "bytedance/seedream-4-5":
            # Seedream uses 'size' parameter
            payload["size"] = aspect_ratio_to_size(aspect_ratio, resolution)
            payload["watermark"] = watermark
            payload["guidance_scale"] = guidance_scale
            if seed != -1:
                payload["seed"] = seed
        
        try:
            print(f"[AI/ML API] Editing with {len(image_urls)} image(s)")
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            
            # Check for HTTP errors and provide detailed error message
            if response.status_code != 200:
                error_msg = f"API request failed with status {response.status_code}"
                
                # Try to extract error details from response
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_msg += f": {error_data['error']}"
                    elif "message" in error_data:
                        error_msg += f": {error_data['message']}"
                    else:
                        error_msg += f": {error_data}"
                except:
                    error_msg += f": {response.text[:300]}"
                
                # Add helpful tips for common errors
                if response.status_code == 403:
                    error_msg += "\n\nTroubleshooting 403 Forbidden:\n"
                    error_msg += "- Verify your API key is correct at https://aimlapi.com/app/keys\n"
                    error_msg += "- Check if your API key has sufficient credits\n"
                    error_msg += "- Ensure your API key hasn't expired\n"
                    error_msg += "- Try generating a new API key"
                elif response.status_code == 401:
                    error_msg += "\n\nAPI key is invalid or missing. Get a valid key from https://aimlapi.com/app/keys"
                elif response.status_code == 429:
                    error_msg += "\n\nRate limit exceeded. Please wait a moment and try again."
                elif response.status_code >= 500:
                    error_msg += "\n\nAPI server error. Please try again later."
                
                raise ValueError(error_msg)
            
            result = response.json()
            
            # Handle different response formats
            image_data_list = None
            if "data" in result and result["data"]:
                image_data_list = result["data"]
            elif "images" in result and result["images"]:
                image_data_list = result["images"]
            
            if not image_data_list:
                raise ValueError(f"No images returned from API. Response: {result}")
            
            # Download and convert images
            images = []
            for img_data in image_data_list:
                if "url" in img_data:
                    img_response = requests.get(img_data["url"], timeout=30)
                    img_response.raise_for_status()
                    output_image = Image.open(io.BytesIO(img_response.content))
                elif "b64_json" in img_data and img_data["b64_json"]:
                    image_bytes = base64.b64decode(img_data["b64_json"])
                    output_image = Image.open(io.BytesIO(image_bytes))
                else:
                    raise ValueError(f"No image URL or base64 data in response: {img_data}")
                
                # Convert to RGB if needed
                if output_image.mode != "RGB":
                    output_image = output_image.convert("RGB")
                
                # Convert PIL Image to torch tensor (ComfyUI format)
                image_np = np.array(output_image).astype(np.float32) / 255.0
                image_tensor = torch.from_numpy(image_np)[None,]
                images.append(image_tensor)
            
            # Concatenate all images
            if len(images) > 1:
                output = torch.cat(images, dim=0)
            else:
                output = images[0]
            
            print(f"[AI/ML API] Successfully edited image(s)")
            return (output,)
            
        except requests.exceptions.RequestException as e:
            raise ValueError(f"Network error: {str(e)}")
        except Exception as e:
            if "API request failed" in str(e) or "Troubleshooting" in str(e):
                raise  # Re-raise our custom error messages
            raise ValueError(f"Error editing image: {str(e)}")


# Node class mappings for ComfyUI
NODE_CLASS_MAPPINGS = {
    "AIMLAPIImageGenerator": AIMLAPIImageGenerator,
    "AIMLAPIImageEditor": AIMLAPIImageEditor,
}

# Display names for the nodes in the UI
NODE_DISPLAY_NAME_MAPPINGS = {
    "AIMLAPIImageGenerator": "AI/ML API Image Generator (Nano Banana Pro / Seedream 4.5)",
    "AIMLAPIImageEditor": "AI/ML API Image Editor (Nano Banana Pro Edit / Seedream 4.5)",
}
