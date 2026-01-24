from .aimlapi_shared import (
    DEFAULT_VIDEO_POLL_INTERVAL,
    DEFAULT_VIDEO_TIMEOUT,
    prepare_image_value,
    run_video_job,
)


class AIMLAPIVideoFirstLast:
    """Generate motion between supplied first/last frames for supported models."""

    MODEL_CONFIG = {
        "kling-ai/video-o1-image-to-video": {
            "requires_last": False,
            "last_field": "last_image_url",
            "supports_aspect_ratio": True,
        },
        "google/veo-3-1-first-last-image-to-video-fast": {
            "requires_last": True,
            "last_field": "last_image_url",
            "supports_aspect_ratio": True,
            "supports_resolution": True,
            "resolutions": {"720p", "1080p"},
            "supports_generate_audio": True,
        },
        "runway/gen4_turbo": {
            "requires_last": False,
            "last_field": "tail_image_url",
            "supports_aspect_ratio": True,
            "supports_seed": True,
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
                "model": (list(cls.MODEL_CONFIG.keys()), {
                    "default": "kling-ai/video-o1-image-to-video",
                    "tooltip": "Select which keyframe-aware model to run",
                }),
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "Smooth cinematic camera push between both frames",
                    "tooltip": "High-level direction for the interpolation",
                }),
            },
            "optional": {
                "first_image": ("IMAGE", {
                    "tooltip": "Starting frame tensor",
                }),
                "first_image_url": ("STRING", {
                    "default": "",
                    "tooltip": "HTTPS link or data URI if no tensor is provided",
                }),
                "last_image": ("IMAGE", {
                    "tooltip": "Ending frame tensor",
                }),
                "last_image_url": ("STRING", {
                    "default": "",
                    "tooltip": "HTTPS link or data URI for the ending frame",
                }),
                "duration": ("INT", {
                    "default": 8,
                    "min": 4,
                    "max": 12,
                    "tooltip": "Video duration (seconds)",
                }),
                "aspect_ratio": (["16:9", "9:16", "4:3", "3:4", "1:1", "21:9"], {
                    "default": "16:9",
                    "tooltip": "Framing passed to models that support it",
                }),
                "resolution": (["720p", "1080p"], {
                    "default": "1080p",
                    "tooltip": "Only used by Google Veo first/last",
                }),
                "seed": ("INT", {
                    "default": -1,
                    "min": -1,
                    "max": 999_999_999,
                    "tooltip": "Seed (Runway Gen-4 Turbo only, -1 for random)",
                }),
                "generate_audio": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "Toggle audio generation if the model supports it",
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
    FUNCTION = "generate_video_with_keyframes"
    CATEGORY = "AI/ML API"

    def generate_video_with_keyframes(self, api_key, model, prompt, first_image=None, first_image_url="",
                                      last_image=None, last_image_url="", duration=8, aspect_ratio="16:9",
                                      resolution="1080p", seed=-1, generate_audio=False,
                                      poll_interval=DEFAULT_VIDEO_POLL_INTERVAL,
                                      poll_timeout=DEFAULT_VIDEO_TIMEOUT):
        config = self.MODEL_CONFIG.get(model)
        if not config:
            raise ValueError(f"Unsupported model '{model}'")

        first_value = prepare_image_value(
            first_image, first_image_url, required=True, field_label="First image"
        )

        last_value = prepare_image_value(
            last_image, last_image_url, required=config.get("requires_last", False), field_label="Last image"
        )

        payload = {
            "model": model,
            "prompt": prompt,
            "image_url": first_value,
        }

        last_field = config.get("last_field", "last_image_url")
        if last_value:
            payload[last_field] = last_value

        if duration and duration > 0:
            payload["duration"] = duration

        if config.get("supports_aspect_ratio"):
            payload["aspect_ratio"] = aspect_ratio

        if config.get("supports_resolution"):
            allowed_res = config.get("resolutions") or set()
            if resolution not in allowed_res:
                raise ValueError(
                    f"Resolution '{resolution}' is not supported for {model}. Supported: {sorted(allowed_res)}"
                )
            payload["resolution"] = resolution

        if config.get("supports_generate_audio"):
            payload["generate_audio"] = bool(generate_audio)

        if config.get("supports_seed") and seed >= 0:
            payload["seed"] = seed

        video_url, generation_id = run_video_job(
            api_key,
            payload,
            timeout=max(int(poll_timeout), 60),
            interval=max(float(poll_interval), 1.0),
        )
        return (video_url, generation_id)
