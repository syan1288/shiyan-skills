# Product Update Poster

A reusable workflow for turning product launches, release notes, and feature updates into clear vertical posters or image-generation briefs.

## Capabilities

- `SKILL.md`: guides message selection, layout choice, prompt drafting, and final review.
- `references/`: provides layout patterns, visual guidance, platform-background constraints, and prompt templates.
- `scripts/validate_poster.py`: checks image format, dimensions, file size, and symbolic links. It does not upload or modify the poster.
- `tests/`: exercises the validator's success and failure cases.

## Runtime profiles

| Profile | Installable | Runnable | Notes |
|---|---|---|---|
| Local agent with image generation | yes | yes | The writing workflow needs no extra package. Image creation depends on the host agent's image-generation capability. |
| Local Python | yes | yes | Validator tested with Python 3.12.14 and Pillow 12.3.0. |
| Cloud sandbox | yes | conditional | Image generation depends on the host; validator requires Pillow. |

## Prerequisites

- Python 3.9 or newer for the validator.
- Pillow for image inspection: `python3 -m pip install Pillow` in an environment you manage.

## Quickstart

```bash
python3 scripts/validate_poster.py poster.png
```

The default check expects a 1080 × 1920 PNG, JPEG, or WebP file smaller than 5 MiB. Pass `--width`, `--height`, and `--max-bytes` to use another target. Run tests with `python3 -m unittest discover -s tests -v` from this folder.

## Boundaries

- Use only brand assets and visual rules you have permission to use.
- The skill does not make network requests, upload files, or write outside the output paths explicitly supplied by the user.
- Image generation is provided by the host agent and is not included in this folder.

## Version note

Version 1.0.0, 2026-11-15. The validator and unit tests were run with Python 3.12.14 and Pillow 12.3.0; the image-generation workflow depends on the host agent.
