---
name: product-update-poster
description: Plan and create clear vertical posters for product launches, release notes, and feature updates. Use when turning a set of updates into a concise visual brief, image-generation prompt, or poster quality check.
---

# Product Update Poster

Create a vertical poster that communicates a product or release update at a glance. Use the user's supplied brand guidance and assets when available; otherwise keep the design neutral and do not invent a logo, mascot, product interface, or brand colors.

## Workflow

1. Identify the audience, destination, key message, and any required brand or platform rules. Ask the user when a missing detail would change the content or layout.
2. Reduce the update to one headline, one supporting line, and up to five short feature labels. Preserve exact product names supplied by the user; do not invent metrics or claims.
3. Choose a layout from `references/poster-layouts.md` and apply the visual guidance in `references/visual-style.md`.
4. If the poster sits behind a platform-owned dialog or controls, follow `references/platform-background.md` and preserve its safe areas. Otherwise use the standalone poster layout.
5. Draft the image brief or generation prompt from `references/prompt-templates.md`. Keep all visible text short, correctly spelled, and readable at the final display size.
6. Review the result for hierarchy, legibility, factual accuracy, brand compliance, and safe areas. Use `scripts/validate_poster.py` for basic file checks when Pillow is installed.

## Output

Provide the final image or a ready-to-use visual brief, plus a concise note describing its audience, dimensions, and any assumptions. Keep optional decorative elements secondary to the update itself.

## Boundaries

- Use only assets and brand guidance the user is authorized to provide.
- Do not reproduce a real product UI unless the user supplies it and asks for that treatment.
- Do not add unsupported performance claims, customer data, confidential roadmap details, or unapproved logos.
- The validator checks file properties only; it cannot verify copy, visual quality, or brand permissions.
