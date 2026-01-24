from .aimlapi_shared import (
    DEFAULT_VIDEO_POLL_INTERVAL,
    DEFAULT_VIDEO_TIMEOUT,
    prepare_image_value,
    run_video_job,
)


class AIMLAPIVideoGenerator:
    """Generate videos from prompts plus optional reference frames."""

    MODELS = {
        "ltxv/ltxv-2": {
            "requires_image": False,
            "resolutions": {"1080p", "1440p", "2160p"},
            "supports_fps": True,
        },
        "google/veo-3-1-image-to-video": {
            "requires_image": True,
            "resolutions": {"720p", "1080p"},
            "supports_fps": False,
        },
    }

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "api_key": ("STRING", {
                    "multiline": False,
                    "default": "",
                    "password": True,
                    "tooltip": "Your AI/ML API key from https://aimlapi.com/app/keys",
                }),
                "model": (list(cls.MODELS.keys()), {
                    "default": "ltxv/ltxv-2",
                    "tooltip": "Choose between LTXV-2 or Google Veo 3.1 image-to-video",
                }),
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "A cinematic drone shot over neon-lit city streets at night",
                    "tooltip": "Scene description for the video",
                }),
            },
            "optional": {
                "image": ("IMAGE", {
                    "tooltip": "Optional reference frame. Required for Google Veo 3.1 image-to-video",
                }),
                "image_url": ("STRING", {
                    "default": "",
                    "tooltip": "HTTPS link or data URI for the reference frame",
                }),
                "duration": ("INT", {
                    "default": 8,
                    "min": 4,
                    "max": 12,
                    "tooltip": "Video duration (seconds)",
                }),
                "resolution": (["720p", "1080p", "1440p", "2160p"], {
                    "default": "1080p",
                    "tooltip": "Output resolution. LTXV supports up to 4K, Veo supports up to 1080p",
                }),
                "aspect_ratio": (["16:9", "9:16", "4:3", "3:4", "1:1", "21:9"], {
                    "default": "16:9",
                    "tooltip": "Aspect ratio for framing",
                }),
                "fps": ("INT", {
                    "default": 24,
                    "min": 12,
                    "max": 60,
                    "tooltip": "Frames per second (LTXV only)",
                }),
                "generate_audio": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "Toggle model-generated audio when supported",
                }),
                "poll_interval": ("FLOAT", {
                    "default": DEFAULT_VIDEO_POLL_INTERVAL,
                    "min": 1.0,
                    "max": 30.0,
                    "step": 1.0,
                    "tooltip": "Seconds between status checks",
                }),
                "poll_timeout": ("INT", {
                    "default": DEFAULT_VIDEO_TIMEOUT,
                    "min": 60,
                    "max": 1800,
                    "tooltip": "Maximum seconds to wait before timing out",
                }),
            },
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("video_url", "generation_id")
    FUNCTION = "generate_video"
    CATEGORY = "AI/ML API"

    def generate_video(self, api_key, model, prompt, image=None, image_url="",
                       duration=8, resolution="1080p", aspect_ratio="16:9",
                       fps=24, generate_audio=True, poll_interval=DEFAULT_VIDEO_POLL_INTERVAL,
                       poll_timeout=DEFAULT_VIDEO_TIMEOUT):
        config = self.MODELS.get(model)
        if not config:
            raise ValueError(f"Unsupported model '{model}'")

        resolved_image = prepare_image_value(
            image, image_url, required=config.get("requires_image", False), field_label="Image"
        )

        payload = {
            "model": model,
            "prompt": prompt,
            "aspect_ratio": aspect_ratio,
            "generate_audio": bool(generate_audio),
        }

        if resolved_image:
            payload["image_url"] = resolved_image

        if duration and duration > 0:
            payload["duration"] = duration

        allowed_res = config.get("resolutions")
        if resolution and allowed_res:
            if resolution not in allowed_res:
                raise ValueError(
                    f"Resolution '{resolution}' is not supported for {model}. Supported: {sorted(allowed_res)}"
                )
            payload["resolution"] = resolution
        elif resolution:
            payload["resolution"] = resolution

        if config.get("supports_fps") and fps and fps > 0:
            payload["fps"] = fps

        video_url, generation_id = run_video_job(
            api_key,
            payload,
            timeout=max(int(poll_timeout), 60),
            interval=max(float(poll_interval), 1.0),
        )
        return (video_url, generation_id)
