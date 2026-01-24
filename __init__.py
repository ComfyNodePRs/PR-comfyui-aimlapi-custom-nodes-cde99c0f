"""
AI/ML API Image Generation Nodes for ComfyUI

This package provides custom nodes for ComfyUI to generate and edit images
using AI/ML API's powerful models including Google Nano Banana Pro and 
ByteDance Seedream 4.5.

GitHub: https://github.com/yourusername/comfyui-aimlapi-nodes
Documentation: https://docs.aimlapi.com
"""

from .aimlapi_node_registry import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']

# Version info
__version__ = "1.2.0"
__author__ = "Konrad Bujak"
__license__ = "MIT"
