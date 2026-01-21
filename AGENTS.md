# Development Guide for AI/ML API ComfyUI Nodes

## Goals

- Keep the node suite aligned with the latest AI/ML API capabilities for image and video generation.
- Provide a dependable reference implementation for ComfyUI custom nodes that other partners can extend.

## Code Organization

- Preserve the one-class-per-file structure. New nodes should live beside the existing modules and register themselves through `aimlapi_node_registry.py`.
- Share common helpers through `aimlapi_shared.py`. If at least two nodes will need a helper, move it into the shared module instead of copying snippets.
- Maintain clean imports: each node should only depend on `requests`, `torch`, `numpy`, `PIL`, and helpers from this package.

## API Integration Standards

- Read the latest model specs on <https://docs.aimlapi.com> before adding or changing parameters. Note the exact field names (for example `tail_image_url` vs `last_image_url`).
- Guard every network call with clear error messages that include the HTTP status code and any server-provided text.
- Always mask `api_key` inputs by using ComfyUI's password widget configuration from within the Python node definition.
- Use `run_video_job` for any `/v2/video/generations` flow so polling, timeouts, and retries stay consistent across nodes.

## Documentation Expectations

- Update `README.md` (user-facing) and `AGENTS.md` (internal practices) whenever you add a node or change installation behavior.
- Documentation must stay in plain Markdown with no emoji or GitHub-style checkboxes. Use bold text only for emphasis inside sentences, never as pseudo-headings.
- Describe new parameters under an appropriate heading and link to the AI/ML API reference page where possible.

## ComfyUI Node Coding Guidelines

### Node anatomy
- Expose the full metadata surface (`INPUT_TYPES`, `RETURN_TYPES`, `RETURN_NAMES`, `FUNCTION`, `CATEGORY`) exactly as ComfyUI expects so the UI can render widgets without instantiating your class. Use `@classmethod` for `INPUT_TYPES`, keep `RETURN_TYPES` aligned with the tuple your function returns, and set `CATEGORY` so users can find the node in the menu.citeturn5search8
- Register every class in `NODE_CLASS_MAPPINGS` (and optionally `NODE_DISPLAY_NAME_MAPPINGS`) inside `__init__.py`; ComfyUI’s loader only mounts nodes that appear in this mapping.citeturn5search6
- Mark special behavior explicitly: set `OUTPUT_NODE = True` for terminal nodes, use `EXPERIMENTAL = True` for prototypes, and `DEPRECATED = True` for legacy classes you plan to hide.citeturn4search4
- When you need prompt metadata or other implicit inputs, declare them under the `hidden` key in `INPUT_TYPES` so ComfyUI passes the values through its scheduler instead of relying on globals.citeturn5search9

### Type and widget discipline
- Use the official datatype names (`IMAGE`, `LATENT`, `MASK`, `AUDIO`, etc.) so the graph validator can stop invalid connections. Respect the documented tensor layouts—`IMAGE` is `[B, H, W, C]`, latent tensors are `[B, H, W, 4]`, and so on—when marshalling data to or from NumPy/PyTorch.citeturn3search3
- Build inputs via the `required`/`optional` dictionaries. For strings or lists, set sensible defaults; for numeric fields, always include `min`, `max`, and `step` so the UI enforces valid ranges. Dropdowns are expressed as simple string lists, while free-form text uses the `("STRING", {...})` tuple with flags such as `multiline` or `password`.citeturn3search5
- Mask credentials by setting `{"password": True}` in the widget options instead of hacking around the frontend.citeturn4search4
- Keep prompts and long text areas readable by enabling `multiline` and supplying tooltips; avoid encoding JSON or base64 blobs inside text widgets unless the API absolutely requires it.

### Execution, caching, and change detection
- Implement your logic in the method named by `FUNCTION` and return a tuple that matches `RETURN_TYPES`. Raising `ValueError` propagates cleanly to the UI, so prefer it for user-facing errors.citeturn5search8
- Only override `IS_CHANGED` when you need to control caching. Return a deterministic hash (string or number) for cacheable outputs, and return `float("NaN")` to force re-execution for streaming or time-dependent nodes, per the upstream guidance.citeturn4search4turn5search7
- Never busy-wait the scheduler. If a call requires polling (video jobs, async APIs), delegate to helpers like `run_video_job` so sleeps happen outside the core graph tick.
- Validate multi-frame inputs (`first_image`, `last_image`, masks) before hitting the API. Throw early if required tensors or URLs are missing instead of letting the remote endpoint fail.

### Client/server separation
- Remember ComfyUI’s client-server split: Python nodes run on the server, while optional widgets live in the web client. Only ship custom front-end assets when absolutely necessary; otherwise rely on standard widget types and keep the package server-only.citeturn5search0
- If you add a React/UI companion, follow the documented pattern of exposing routes through `PromptServer` while still registering the Python class through `NODE_CLASS_MAPPINGS`.citeturn5search6

### Packaging and distribution
- Keep all node modules plus `__init__.py`, `README.md`, and `AGENTS.md` at repo root so users (and ComfyUI Manager) can copy the folder directly into `custom_nodes`. Reference the official “Custom Nodes” management guide when describing install options.citeturn5search13
- Update both install scripts (`install_macos.sh`, `install_windows.bat`) whenever files change so manual installers remain in sync.
- Normalize logging with the `[AI/ML API]` prefix and avoid dumping full payloads or secrets to stdout.

## Testing and QA

- Run `PYTHONPYCACHEPREFIX=/tmp python -m py_compile *.py` before committing changes to ensure there are no syntax errors.
- For any new model integration, capture at least one successful response (URL only, not the media) and confirm that failure modes (401, 403, 429, 5xx) produce actionable error text.
- When feasible, add a minimal workflow JSON in `examples/` demonstrating how to wire the node inputs.

## Contribution Workflow

- Prefer small, focused pull requests. Each PR should touch one node or one shared concern (for example, polling or documentation).
- Reference the relevant AI/ML API doc URL inside the PR description so reviewers can verify parameter choices quickly.
- Keep commit messages in the format `type: short description` (for example, `feat: add fabric video node`).
- After merging, ensure the version in `__init__.py` and the changelog (if present) reflect the new release.

## Future Enhancements

- Consider adding automated download helpers for returned video URLs while keeping API keys server-side.
- Explore caching for repeated prompts once the API exposes idempotent identifiers.
- Monitor ComfyUI updates for native password widget improvements so we can remove any redundant masking logic in the future.
