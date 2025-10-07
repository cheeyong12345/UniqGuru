#!/usr/bin/env python3
"""
UniqGuru STT Icon Generator

Generates a professional application icon for UniqGuru STT with:
- "UG" text branding
- Microphone symbol
- Professional blue/green gradient
- Multiple sizes: 16x16, 32x32, 48x48, 256x256
- ICO format for Windows compatibility
"""

from typing import Tuple
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter


class IconGenerator:
    """Generates application icons with UniqGuru branding."""

    # Professional color scheme
    GRADIENT_START = (33, 150, 243)  # Material Blue
    GRADIENT_END = (76, 175, 80)     # Material Green
    TEXT_COLOR = (255, 255, 255)     # White
    MIC_COLOR = (255, 255, 255)      # White
    SHADOW_COLOR = (0, 0, 0, 80)     # Semi-transparent black

    def __init__(self, output_dir: Path = Path("assets")):
        """
        Initialize the icon generator.

        Args:
            output_dir: Directory to save the generated icon
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_gradient_background(
        self,
        size: int,
        start_color: Tuple[int, int, int],
        end_color: Tuple[int, int, int]
    ) -> Image.Image:
        """
        Create a circular gradient background.

        Args:
            size: Size of the square image
            start_color: RGB tuple for gradient start
            end_color: RGB tuple for gradient end

        Returns:
            PIL Image with gradient background
        """
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Draw circular gradient from center
        center = size // 2
        max_radius = center

        for radius in range(max_radius, 0, -1):
            # Calculate color interpolation
            ratio = radius / max_radius
            r = int(start_color[0] * ratio + end_color[0] * (1 - ratio))
            g = int(start_color[1] * ratio + end_color[1] * (1 - ratio))
            b = int(start_color[2] * ratio + end_color[2] * (1 - ratio))

            # Draw circle
            bbox = [
                center - radius,
                center - radius,
                center + radius,
                center + radius
            ]
            draw.ellipse(bbox, fill=(r, g, b, 255))

        return img

    def draw_microphone(
        self,
        draw: ImageDraw.ImageDraw,
        size: int,
        color: Tuple[int, int, int]
    ) -> None:
        """
        Draw a microphone icon.

        Args:
            draw: ImageDraw object to draw on
            size: Size of the icon
            color: RGB tuple for microphone color
        """
        center_x = size // 2
        center_y = size // 2

        # Scale factors based on icon size
        scale = size / 256.0
        line_width = max(2, int(6 * scale))

        # Microphone capsule (rounded rectangle)
        mic_width = int(40 * scale)
        mic_height = int(60 * scale)
        mic_top = center_y - int(50 * scale)
        mic_left = center_x - mic_width // 2
        mic_right = center_x + mic_width // 2
        mic_bottom = mic_top + mic_height

        # Draw microphone body
        draw.rounded_rectangle(
            [mic_left, mic_top, mic_right, mic_bottom],
            radius=int(20 * scale),
            outline=color,
            width=line_width
        )

        # Microphone stand arc
        arc_top = mic_bottom
        arc_bottom = mic_bottom + int(40 * scale)
        arc_left = center_x - int(30 * scale)
        arc_right = center_x + int(30 * scale)

        draw.arc(
            [arc_left, arc_top, arc_right, arc_bottom],
            start=0,
            end=180,
            fill=color,
            width=line_width
        )

        # Microphone stand vertical line
        stand_top = arc_bottom - int(5 * scale)
        stand_bottom = stand_top + int(20 * scale)

        draw.line(
            [center_x, stand_top, center_x, stand_bottom],
            fill=color,
            width=line_width
        )

        # Microphone base
        base_width = int(50 * scale)
        base_y = stand_bottom

        draw.line(
            [center_x - base_width // 2, base_y, center_x + base_width // 2, base_y],
            fill=color,
            width=line_width
        )

    def draw_ug_text(
        self,
        draw: ImageDraw.ImageDraw,
        size: int,
        color: Tuple[int, int, int]
    ) -> None:
        """
        Draw "UG" text with fallback to default font.

        Args:
            draw: ImageDraw object to draw on
            size: Size of the icon
            color: RGB tuple for text color
        """
        # Calculate font size based on icon size
        font_size = int(size * 0.35)

        # Try to use a better font, fall back to default
        try:
            # Try common system fonts
            font_paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                "/System/Library/Fonts/Helvetica.ttc",
                "C:\\Windows\\Fonts\\arialbd.ttf",
                "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
            ]

            font = None
            for font_path in font_paths:
                if Path(font_path).exists():
                    font = ImageFont.truetype(font_path, font_size)
                    break

            if font is None:
                # Use default font
                font = ImageFont.load_default()
        except Exception:
            # Fall back to default font
            font = ImageFont.load_default()

        # Draw text centered
        text = "UG"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        x = (size - text_width) // 2
        y = (size - text_height) // 2 - int(size * 0.05)  # Slight upward adjustment

        # Draw shadow for depth
        shadow_offset = max(1, int(size * 0.01))
        draw.text(
            (x + shadow_offset, y + shadow_offset),
            text,
            font=font,
            fill=self.SHADOW_COLOR
        )

        # Draw main text
        draw.text((x, y), text, font=font, fill=color)

    def generate_icon(self, size: int, style: str = "combined") -> Image.Image:
        """
        Generate an icon of the specified size.

        Args:
            size: Size of the square icon
            style: Icon style - "text", "microphone", or "combined"

        Returns:
            PIL Image of the icon
        """
        # Create gradient background
        img = self.create_gradient_background(size, self.GRADIENT_START, self.GRADIENT_END)
        draw = ImageDraw.Draw(img)

        if style == "text":
            # Draw just the UG text
            self.draw_ug_text(draw, size, self.TEXT_COLOR)
        elif style == "microphone":
            # Draw just the microphone
            self.draw_microphone(draw, size, self.MIC_COLOR)
        else:  # combined
            # Draw UG text with small microphone indicator
            if size >= 48:
                self.draw_ug_text(draw, size, self.TEXT_COLOR)

                # Add small microphone in corner for larger icons
                if size >= 256:
                    # Create small microphone overlay
                    mic_size = size // 4
                    mic_img = Image.new("RGBA", (mic_size, mic_size), (0, 0, 0, 0))
                    mic_draw = ImageDraw.Draw(mic_img)
                    self.draw_microphone(mic_draw, mic_size, self.MIC_COLOR)

                    # Position in bottom right with padding
                    padding = size // 16
                    img.paste(
                        mic_img,
                        (size - mic_size - padding, size - mic_size - padding),
                        mic_img
                    )
            else:
                # For small icons, just use UG text
                self.draw_ug_text(draw, size, self.TEXT_COLOR)

        # Apply subtle anti-aliasing for smoother appearance
        if size > 32:
            img = img.filter(ImageFilter.SMOOTH)

        return img

    def generate_all_sizes(self, style: str = "combined") -> None:
        """
        Generate icons in all required sizes and save as ICO file.

        Args:
            style: Icon style - "text", "microphone", or "combined"
        """
        sizes = [16, 32, 48, 256]
        icons = []

        print(f"Generating UniqGuru STT icon in {len(sizes)} sizes...")

        for size in sizes:
            print(f"  Creating {size}x{size} icon...")
            icon = self.generate_icon(size, style)
            icons.append(icon)

            # Also save individual PNG for reference
            png_path = self.output_dir / f"icon_{size}x{size}.png"
            icon.save(png_path, "PNG")
            print(f"    Saved: {png_path}")

        # Save as ICO file with all sizes
        ico_path = self.output_dir / "icon.ico"
        icons[0].save(
            ico_path,
            format="ICO",
            sizes=[(size, size) for size in sizes]
        )
        print(f"\nMain icon saved: {ico_path}")
        print(f"Icon generation complete!")

    def generate_preview(self) -> None:
        """Generate a preview image showing all icon sizes."""
        sizes = [16, 32, 48, 256]
        padding = 20

        # Calculate preview size
        preview_width = sum(sizes) + padding * (len(sizes) + 1)
        preview_height = max(sizes) + padding * 2 + 30  # Extra space for labels

        preview = Image.new("RGB", (preview_width, preview_height), (240, 240, 240))
        draw = ImageDraw.Draw(preview)

        x_offset = padding
        for size in sizes:
            # Generate icon
            icon = self.generate_icon(size, "combined")

            # Calculate position (align to bottom)
            y_offset = preview_height - size - padding - 20

            # Paste icon
            preview.paste(icon, (x_offset, y_offset), icon)

            # Draw label
            label = f"{size}x{size}"
            bbox = draw.textbbox((0, 0), label)
            label_width = bbox[2] - bbox[0]
            draw.text(
                (x_offset + (size - label_width) // 2, y_offset + size + 5),
                label,
                fill=(0, 0, 0)
            )

            x_offset += size + padding

        # Save preview
        preview_path = self.output_dir / "icon_preview.png"
        preview.save(preview_path, "PNG")
        print(f"Preview image saved: {preview_path}")


def main() -> None:
    """Main entry point for icon generation."""
    print("=" * 60)
    print("UniqGuru STT Icon Generator")
    print("=" * 60)
    print()

    # Create icon generator
    generator = IconGenerator(output_dir=Path("assets"))

    # Generate all icon sizes
    generator.generate_all_sizes(style="combined")

    # Generate preview
    print()
    generator.generate_preview()

    print()
    print("=" * 60)
    print("Icon generation completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
