#!/usr/bin/env python3
"""
Generate native mode prompt packs for host agent image generation.
Outputs structured JSON and Markdown prompt packs without external API calls.
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Background style prompts from the reference document (same as generate_showcase.py)
BACKGROUND_STYLES = {
    "void": """THE VOID (绝对虚空)
Absolute black (#000000) background with extremely fine silver/white high-contrast micro noise.
Cold, sharp electronic film grain texture. Minimal atmosphere light - only a faint, icy white or blue glow
at the extreme corner, like distant starlight at the edge of the universe.""",

    "frosted": """FROSTED HORIZON (磨砂穹顶)
Deep titanium gray or midnight slate gray base, not pure black. Organic film-like dust noise texture,
resembling unpolished rough metal or stone surface. Large area but extremely low saturation cold-toned
light halo (low-saturation gray-blue), edges completely dissolved like mist.""",

    "fluid": """FLUID ABYSS (流体深渊)
Deep midnight purple or extremely dark Klein blue base. Noise texture with slight color tint,
blending with the base to create deep-sea sediment or nebula texture. Fluid fusion light -
dark orange on right side, dark blue on left side, slowly interweaving in the dark space center.""",

    "spotlight": """STUDIO SPOTLIGHT (物理影棚)
Extremely dark warm carbon gray base. Slightly larger grain simulating low-light camera photography,
like paper print grain in weak light. Single-side softbox or spotlight creating natural vignette,
editorial magazine quality with professional photography feel.""",

    "analog_liquid": """ANALOG LIQUID (物理流体)
Solid color base - choose ONE color only: vibrant orange (#FF6B00), Klein blue (#002FA7), or lime green (#00FF41).
Physical liquid textures with metallic shimmer overlaying the solid base - gold dust flow, metallic mica powder
suspended in liquid, iridescent pigments creating rainbow oil slick effects. Dry mineral textures like crushed
gemstones. Macro photography of natural materials - copper oxidation, rust patterns, gold leaf fragments.
Extreme grainy texture like thermal imaging or pushed film grain. Create maximum contrast between chaotic
organic texture and ultra-clean sharp vector logo.""",

    "led_matrix": """LED MATRIX (数字硬件)
Black background with glowing dot matrix patterns creating waves of light. Simulate old-school CRT displays,
LED billboards, or halftone printing dots. Retro computer display artifacts with modern execution.
Waves of glowing points creating depth, logo as solid entity floating above. Cyberpunk and retro-futurism
aesthetics with hardcore geek appeal.""",

    "editorial": """EDITORIAL PAPER (纸本编辑)
Off-white, alabaster, or pearl white base (not pure white). High-grade watercolor or rough art paper
texture suggesting physical paper tactile quality. Natural light diffuse reflection with slight warm
gray vignette in corners. Humanistic, independent magazine aesthetic.""",

    "iridescent": """IRIDESCENT FROST (幻彩透砂)
Extremely light silver-gray or cold white base, creating calm, rational experimental space.
Extremely fine micro noise, simulating high-density frosted glass or sandblasted aluminum surface.
Restrained holographic/iridescent atmosphere light - faint low-saturation light purple, light blue
or soft pink fluid diffused light in the clean background depth, like through thick frosted glass.""",

    "morning": """MORNING AURA (晨雾光域)
Warm ivory or extremely light cream color base. Soft noise blending into base like morning mist or dust,
creating thin layer of atmospheric haze. Large area blurred low-saturation pastel colors (mint green,
baby blue, dawn orange) dissolving into warm white. Warm, intelligent, pressure-free atmosphere.""",

    "clinical": """CLINICAL STUDIO (无菌影棚)
Pure white or extremely light cold gray base. High-frequency sharp cold-toned digital micro noise with
enhanced sharpness. Pure light/shadow structure - large softbox from top/side creating smooth gray-white
gradient. Sterile space with geometric order, creating 3D depth in 2D presentation.""",

    "ui_container": """UI CONTAINER (容器化界面)
Clean gradient or solid color background with minimal digital noise. Frosted glass container effect
(like app icon base) with rounded corners and subtle transparency. Micro-shadows creating depth illusion.
UI-native presentation suggesting interactivity and digital product context. Logo sits in transparent
container with modern interface design language.""",

    "swiss_flat": """SWISS FLAT (瑞士扁平)
100% pure solid color background - deep vintage green, rich burgundy, or classic navy. Absolutely no
gradients, no noise, no effects. Pure graphic design with zero tricks. Just perfect color and form.
Extreme confidence and timeless authority. Classic Swiss International Style with absolute flatness."""
}

# Dark and light style classification
DARK_STYLES = ["void", "frosted", "fluid", "spotlight", "analog_liquid", "led_matrix"]
LIGHT_STYLES = ["editorial", "iridescent", "morning", "clinical", "ui_container", "swiss_flat"]


def generate_prompt_pack(
    logo_name: str,
    reference_image_path: str,
    style: str,
    output_dir: str,
    product_description: str = ""
) -> bool:
    """
    Generate a prompt pack for native image generation.

    Args:
        logo_name: Name of the logo/product
        reference_image_path: Path to reference logo image (PNG)
        style: Background style key
        output_dir: Directory to save prompt pack files
        product_description: Optional product description for context

    Returns:
        True if successful, False otherwise
    """
    if style not in BACKGROUND_STYLES:
        print(f"Error: Unknown style '{style}'. Available: {list(BACKGROUND_STYLES.keys())}")
        return False

    # Determine logo color based on background style
    is_dark_bg = style in DARK_STYLES
    logo_color = "pure white (#FFFFFF)" if is_dark_bg else "pure black (#000000)"
    logo_color_hex = "#FFFFFF" if is_dark_bg else "#000000"

    # Build the prompt (same as generate_showcase.py)
    style_description = BACKGROUND_STYLES[style]

    prompt = f"""Extract the core graphic from the reference image as a pure flat single-color vector structure,
removing all decorations. Use high-contrast atmosphere background, delicate film grain noise,
and rigorous micro-typography to create a cutting-edge, restrained, and highly digital order showcase effect.

LOGO PROCESSING:
- Strip background and outer frames
- Extract core graphic only, preserve graphic details
- Extremely flat: 100% solid color flat vector in {logo_color}
- Sharp, clear edges
- The logo MUST be rendered in {logo_color} to ensure maximum contrast with the background

BACKGROUND CONSTRUCTION:
{style_description}

TYPOGRAPHY AND LAYOUT:
Use classic Swiss-style typography logic with extreme proportion contrast.

- Main subject centered: Place the pure flat logo graphic at the absolute visual center with huge breathing space
- Micro-typography: Remove any large, obtrusive titles. Use extremely small font size (6pt to 9pt)
  and clean sans-serif fonts (Inter, Helvetica, Geist) in corners or bottom center
- Text content suggestions (strictly aligned):
  Left corner: {logo_name.upper()}
  Right corner: v. 1.0.0 // 2026
  Bottom center: {product_description.upper() if product_description else 'DIGITAL IDENTITY SYSTEM'}

CRITICAL: The logo graphic MUST be {logo_color}, perfectly centered, extracted from the reference image,
rendered as pure flat vector with sharp edges."""

    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    # Build prompt pack structure
    prompt_pack = {
        "metadata": {
            "schema_version": "1.0",
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "logo_name": logo_name,
            "product_description": product_description,
            "generator_version": "1.0.0"
        },
        "logo_assets": {
            "svg_code": "",  # Could be populated if SVG path provided
            "png_reference_path": reference_image_path,
            "design_rationale": f"Logo design for {logo_name}"
        },
        "global_style_constraints": {
            "color_system": f"monochrome ({logo_color})",
            "typography": "Swiss micro-typography: Inter/Helvetica, 6-9pt, extreme letter-spacing",
            "composition": "logo centered with 40-50% negative space",
            "technical_requirements": {
                "aspect_ratio": "16:9",
                "resolution": "2K",
                "logo_size": "30-40% of canvas width"
            }
        },
        "showcase_scenes": [
            {
                "scene_id": style,
                "style_name": style_description.split('\n')[0].strip('"""').strip(),
                "prompt": prompt,
                "negative_prompt": "Do not add colors, gradients, shadows, 3D effects, realistic textures, or photographic elements. Avoid busy backgrounds, multiple focal points, or decorative ornaments.",
                "expected_mood": style_description.strip('"""').strip()
            }
        ],
        "usage_instructions_for_native_agent": {
            "recommended_workflow": "1. Load the reference PNG from png_reference_path. 2. For each scene in showcase_scenes, use the prompt field as the image generation prompt. 3. Ensure the logo is rendered in the specified color and centered. 4. Output images at 2K resolution with 16:9 aspect ratio.",
            "parameter_suggestions": {
                "guidance_scale": 7.5,
                "steps": 50,
                "sampler": "DPM++ 2M Karras"
            },
            "quality_checklist": [
                "Logo is pure flat vector (no gradients)",
                "Logo color matches scene specification",
                "Background matches style description exactly",
                "Micro-typography is present and correctly placed",
                "Overall composition has generous negative space"
            ]
        }
    }

    # Write JSON prompt pack
    json_file = output_path / f"{logo_name}_prompt_pack.json"
    try:
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(prompt_pack, f, indent=2, ensure_ascii=False)
        print(f"OK JSON prompt pack saved: {json_file}")
    except Exception as e:
        print(f"Error saving JSON prompt pack: {e}")
        return False

    # Write Markdown summary
    md_file = output_path / f"{logo_name}_prompt_pack.md"
    md_content = f"""# Prompt Pack for {logo_name}

## Metadata
- **Schema Version**: {prompt_pack['metadata']['schema_version']}
- **Generated At**: {prompt_pack['metadata']['generated_at']}
- **Logo Name**: {prompt_pack['metadata']['logo_name']}
- **Product Description**: {prompt_pack['metadata']['product_description']}

## Global Style Constraints
- **Color System**: {prompt_pack['global_style_constraints']['color_system']}
- **Typography**: {prompt_pack['global_style_constraints']['typography']}
- **Composition**: {prompt_pack['global_style_constraints']['composition']}
- **Technical Requirements**: {json.dumps(prompt_pack['global_style_constraints']['technical_requirements'], indent=2)}

## Showcase Scenes

### {prompt_pack['showcase_scenes'][0]['style_name']}
**Scene ID**: {prompt_pack['showcase_scenes'][0]['scene_id']}

**Prompt**:
```text
{prompt_pack['showcase_scenes'][0]['prompt']}
```

**Negative Prompt**:
```text
{prompt_pack['showcase_scenes'][0]['negative_prompt']}
```

**Expected Mood**: {prompt_pack['showcase_scenes'][0]['expected_mood']}

## Usage Instructions for Native Agent
**Recommended Workflow**:
{prompt_pack['usage_instructions_for_native_agent']['recommended_workflow']}

**Parameter Suggestions**:
```json
{json.dumps(prompt_pack['usage_instructions_for_native_agent']['parameter_suggestions'], indent=2)}
```

**Quality Checklist**:
{chr(10).join(f"- {item}" for item in prompt_pack['usage_instructions_for_native_agent']['quality_checklist'])}

---
*Generated by Logo Generator Native Mode*
"""

    try:
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
        print(f"OK Markdown prompt pack saved: {md_file}")
    except Exception as e:
        print(f"Error saving Markdown prompt pack: {e}")
        return False

    return True


def generate_all_styles_prompt_pack(
    logo_name: str,
    reference_image_path: str,
    output_dir: str,
    product_description: str = ""
) -> bool:
    """
    Generate a single prompt pack containing all 12 showcase scenes.

    Args:
        logo_name: Name of the logo/product
        reference_image_path: Path to reference logo image (PNG)
        output_dir: Directory to save prompt pack files
        product_description: Optional product description for context

    Returns:
        True if successful, False otherwise
    """
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    # Build scenes for all styles
    scenes = []
    for style_key, style_description in BACKGROUND_STYLES.items():
        is_dark_bg = style_key in DARK_STYLES
        logo_color = "pure white (#FFFFFF)" if is_dark_bg else "pure black (#000000)"

        prompt = f"""Extract the core graphic from the reference image as a pure flat single-color vector structure,
removing all decorations. Use high-contrast atmosphere background, delicate film grain noise,
and rigorous micro-typography to create a cutting-edge, restrained, and highly digital order showcase effect.

LOGO PROCESSING:
- Strip background and outer frames
- Extract core graphic only, preserve graphic details
- Extremely flat: 100% solid color flat vector in {logo_color}
- Sharp, clear edges
- The logo MUST be rendered in {logo_color} to ensure maximum contrast with the background

BACKGROUND CONSTRUCTION:
{style_description}

TYPOGRAPHY AND LAYOUT:
Use classic Swiss-style typography logic with extreme proportion contrast.

- Main subject centered: Place the pure flat logo graphic at the absolute visual center with huge breathing space
- Micro-typography: Remove any large, obtrusive titles. Use extremely small font size (6pt to 9pt)
  and clean sans-serif fonts (Inter, Helvetica, Geist) in corners or bottom center
- Text content suggestions (strictly aligned):
  Left corner: {logo_name.upper()}
  Right corner: v. 1.0.0 // 2026
  Bottom center: {product_description.upper() if product_description else 'DIGITAL IDENTITY SYSTEM'}

CRITICAL: The logo graphic MUST be {logo_color}, perfectly centered, extracted from the reference image,
rendered as pure flat vector with sharp edges."""

        scenes.append({
            "scene_id": style_key,
            "style_name": style_description.split('\n')[0].strip('"""').strip(),
            "prompt": prompt,
            "negative_prompt": "Do not add colors, gradients, shadows, 3D effects, realistic textures, or photographic elements. Avoid busy backgrounds, multiple focal points, or decorative ornaments.",
            "expected_mood": style_description.strip('"""').strip()
        })

    # Use the first scene's logo color for global constraints
    first_is_dark = list(BACKGROUND_STYLES.keys())[0] in DARK_STYLES
    first_logo_color = "pure white (#FFFFFF)" if first_is_dark else "pure black (#000000)"

    prompt_pack = {
        "metadata": {
            "schema_version": "1.0",
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "logo_name": logo_name,
            "product_description": product_description,
            "generator_version": "1.0.0"
        },
        "logo_assets": {
            "svg_code": "",
            "png_reference_path": reference_image_path,
            "design_rationale": f"Logo design for {logo_name}"
        },
        "global_style_constraints": {
            "color_system": f"monochrome (adaptive: white on dark, black on light)",
            "typography": "Swiss micro-typography: Inter/Helvetica, 6-9pt, extreme letter-spacing",
            "composition": "logo centered with 40-50% negative space",
            "technical_requirements": {
                "aspect_ratio": "16:9",
                "resolution": "2K",
                "logo_size": "30-40% of canvas width"
            }
        },
        "showcase_scenes": scenes,
        "usage_instructions_for_native_agent": {
            "recommended_workflow": "1. Load the reference PNG from png_reference_path. 2. For each scene in showcase_scenes, use the prompt field as the image generation prompt. 3. Ensure the logo is rendered in the specified color and centered. 4. Output images at 2K resolution with 16:9 aspect ratio.",
            "parameter_suggestions": {
                "guidance_scale": 7.5,
                "steps": 50,
                "sampler": "DPM++ 2M Karras"
            },
            "quality_checklist": [
                "Logo is pure flat vector (no gradients)",
                "Logo color matches scene specification",
                "Background matches style description exactly",
                "Micro-typography is present and correctly placed",
                "Overall composition has generous negative space"
            ]
        }
    }

    # Write JSON prompt pack
    json_file = output_path / f"{logo_name}_prompt_pack.json"
    try:
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(prompt_pack, f, indent=2, ensure_ascii=False)
        print(f"OK JSON prompt pack saved: {json_file}")
    except Exception as e:
        print(f"Error saving JSON prompt pack: {e}")
        return False

    # Write Markdown summary
    md_file = output_path / f"{logo_name}_prompt_pack.md"
    md_lines = [
        f"# Prompt Pack for {logo_name}",
        "",
        "## Metadata",
        f"- **Schema Version**: {prompt_pack['metadata']['schema_version']}",
        f"- **Generated At**: {prompt_pack['metadata']['generated_at']}",
        f"- **Logo Name**: {prompt_pack['metadata']['logo_name']}",
        f"- **Product Description**: {prompt_pack['metadata']['product_description']}",
        "",
        "## Global Style Constraints",
        f"- **Color System**: {prompt_pack['global_style_constraints']['color_system']}",
        f"- **Typography**: {prompt_pack['global_style_constraints']['typography']}",
        f"- **Composition**: {prompt_pack['global_style_constraints']['composition']}",
        f"- **Technical Requirements**:",
        f"  - Aspect ratio: {prompt_pack['global_style_constraints']['technical_requirements']['aspect_ratio']}",
        f"  - Resolution: {prompt_pack['global_style_constraints']['technical_requirements']['resolution']}",
        f"  - Logo size: {prompt_pack['global_style_constraints']['technical_requirements']['logo_size']}",
        "",
        f"## Showcase Scenes ({len(scenes)} styles)",
        "",
    ]

    for scene in scenes:
        md_lines.extend([
            f"### {scene['style_name']}",
            f"**Scene ID**: {scene['scene_id']}",
            "",
            "**Prompt**:",
            "```",
            scene['prompt'],
            "```",
            "",
            "**Negative Prompt**:",
            "```",
            scene['negative_prompt'],
            "```",
            "",
            f"**Expected Mood**: {scene['expected_mood'][:200]}...",
            "",
        ])

    md_lines.extend([
        "## Usage Instructions for Native Agent",
        f"**Recommended Workflow**: {prompt_pack['usage_instructions_for_native_agent']['recommended_workflow']}",
        "",
        "**Parameter Suggestions**:",
        "```json",
        json.dumps(prompt_pack['usage_instructions_for_native_agent']['parameter_suggestions'], indent=2),
        "```",
        "",
        "**Quality Checklist**:",
    ])
    for item in prompt_pack['usage_instructions_for_native_agent']['quality_checklist']:
        md_lines.append(f"- {item}")

    md_lines.extend([
        "",
        "---",
        "*Generated by Logo Generator Native Mode*",
    ])

    try:
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md_lines))
        print(f"OK Markdown prompt pack saved: {md_file}")
    except Exception as e:
        print(f"Error saving Markdown prompt pack: {e}")
        return False

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Generate native mode prompt packs for host agent image generation"
    )
    parser.add_argument("logo_name", help="Name of the logo/product")
    parser.add_argument("reference_image", help="Path to reference logo image (PNG)")
    parser.add_argument("--style",
                       choices=list(BACKGROUND_STYLES.keys()),
                       default="iridescent",
                       help="Background style")
    parser.add_argument("--output-dir", "-o",
                       default="output",
                       help="Output directory (default: output)")
    parser.add_argument("--description", "-d",
                       default="",
                       help="Product description for context")
    parser.add_argument("--all-styles",
                       action="store_true",
                       help="Generate prompt packs for all styles")

    args = parser.parse_args()

    if args.all_styles:
        # Generate a single prompt pack with all 12 styles
        success = generate_all_styles_prompt_pack(
            args.logo_name,
            args.reference_image,
            args.output_dir,
            args.description
        )
        sys.exit(0 if success else 1)
    else:
        # Generate single style
        success = generate_prompt_pack(
            args.logo_name,
            args.reference_image,
            args.style,
            args.output_dir,
            args.description
        )
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
