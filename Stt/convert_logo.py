#!/usr/bin/env python3
"""
Convert UniqGuru logo from PDF to PNG format for use in GUI
"""

import os
import sys
from pathlib import Path

try:
    from pdf2image import convert_from_path
    from PIL import Image
except ImportError:
    print("Error: Required libraries not installed")
    print("\nPlease install:")
    print("  pip install pdf2image pillow")
    print("\nAlso install poppler:")
    print("  Windows: Download from https://github.com/oschwartz10612/poppler-windows/releases")
    print("  Linux: sudo apt-get install poppler-utils")
    print("  Mac: brew install poppler")
    sys.exit(1)


def convert_pdf_to_logo(pdf_path: str, output_dir: str = "assets"):
    """
    Convert PDF logo to PNG images for GUI use

    Args:
        pdf_path: Path to PDF file
        output_dir: Output directory for PNG files
    """
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)

    if not pdf_path.exists():
        print(f"Error: PDF file not found: {pdf_path}")
        print("\nPlease provide the correct path to your UniqGuru logo PDF")
        return False

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Converting {pdf_path.name} to PNG...")

    try:
        # Convert PDF to images
        images = convert_from_path(pdf_path, dpi=300)

        if not images:
            print("Error: No images found in PDF")
            return False

        # Take first page
        logo_image = images[0]

        # Save as high-res PNG
        full_path = output_dir / "uniqguru_logo_full.png"
        logo_image.save(full_path, "PNG")
        print(f"✓ Saved full-size logo: {full_path}")

        # Create smaller version for GUI (200x60 pixels for top bar)
        logo_small = logo_image.copy()
        logo_small.thumbnail((200, 60), Image.Resampling.LANCZOS)

        small_path = output_dir / "uniqguru_logo_small.png"
        logo_small.save(small_path, "PNG")
        print(f"✓ Saved GUI logo: {small_path} ({logo_small.width}x{logo_small.height})")

        # Create icon sizes for executable (16x16, 32x32, 48x48, 256x256)
        icon_sizes = [16, 32, 48, 256]
        icon_images = []

        for size in icon_sizes:
            icon_img = logo_image.copy()
            icon_img.thumbnail((size, size), Image.Resampling.LANCZOS)
            icon_images.append(icon_img)

        # Save as ICO (Windows icon)
        ico_path = output_dir / "uniqguru_logo.ico"
        icon_images[0].save(
            ico_path,
            format='ICO',
            sizes=[(img.width, img.height) for img in icon_images]
        )
        print(f"✓ Saved Windows icon: {ico_path}")

        print("\n✅ Logo conversion complete!")
        print(f"\nFiles created in '{output_dir}':")
        print("  - uniqguru_logo_full.png (high-res)")
        print("  - uniqguru_logo_small.png (for GUI)")
        print("  - uniqguru_logo.ico (for Windows executable)")

        return True

    except Exception as e:
        print(f"Error converting logo: {e}")
        return False


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Convert UniqGuru logo PDF to PNG/ICO")
    parser.add_argument(
        "pdf_path",
        nargs="?",
        default=r"C:\Users\cheeytan\Downloads\UniqGuru logo.pdf",
        help="Path to PDF logo file"
    )
    parser.add_argument(
        "--output",
        "-o",
        default="assets",
        help="Output directory (default: assets)"
    )

    args = parser.parse_args()

    print("=" * 60)
    print("UniqGuru Logo Converter")
    print("=" * 60)
    print()

    success = convert_pdf_to_logo(args.pdf_path, args.output)

    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()