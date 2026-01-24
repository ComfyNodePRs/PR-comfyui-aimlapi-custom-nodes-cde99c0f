from .aimlapi_shared import (
    DEFAULT_VIDEO_POLL_INTERVAL,
    DEFAULT_VIDEO_TIMEOUT,
    prepare_image_value,
    run_video_job,
)


class AIMLAPIVideoWithAudio:
    """Generate video synced to an external audio track via Fabric 1.0."""

    MODEL_NAME = "veed/fabric-1.0"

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
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "A singer performing under colorful stage lights",
                    "tooltip": "Optional storyboarding prompt",
                }),
                "audio_url": ("STRING", {
                    "default": "",
                    "tooltip": "HTTPS link or data URI for the driving audio track",
                }),
            },
            "optional": {
                "image": ("IMAGE", {
                    "tooltip": "Reference frame for the performer",
                }),
                "image_url": ("STRING", {
                    "default": "",
                    "tooltip": "Fallback URL/data URI if no image tensor is provided",
                }),
                "resolution": (["720p", "1080p"], {
                    "default": "1080p",
                    "tooltip": "Fabric currently supports 720p or 1080p output",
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
    FUNCTION = "generate_video_with_audio"
    CATEGORY = "AI/ML API"

    def generate_video_with_audio(self, api_key, prompt, audio_url, image=None, image_url="",
                                  resolution="1080p", poll_interval=DEFAULT_VIDEO_POLL_INTERVAL,
                                  poll_timeout=DEFAULT_VIDEO_TIMEOUT):
        audio_value = (audio_url or "").strip()
        if not audio_value:
            raise ValueError("audio_url is required for Fabric 1.0")

        reference_image = prepare_image_value(
            image, image_url, required=True, field_label="Reference image"
        )

        payload = {
            "model": self.MODEL_NAME,
            "image_url": reference_image,
            "audio_url": audio_value,
            "resolution": resolution,
        }

        if prompt and prompt.strip():
            payload["prompt"] = prompt.strip()

        video_url, generation_id = run_video_job(
            api_key,
            payload,
            timeout=max(int(poll_timeout), 60),
            interval=max(float(poll_interval), 1.0),
        )
        return (video_url, generation_id)
