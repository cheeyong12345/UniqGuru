#!/usr/bin/env python3
"""
UniqGuru STT - Windows Installer Build Script
Automates the entire build process for Windows distribution
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

class WindowsBuilder:
    """Automated Windows build and installer creation"""

    def __init__(self, version: str = "1.0.0", bundle_model: bool = True):
        self.version = version
        self.bundle_model = bundle_model
        self.project_root = Path(__file__).parent
        self.dist_dir = self.project_root / "dist"
        self.build_dir = self.project_root / "build"
        self.models_dir = self.project_root / "models"

    def clean(self):
        """Clean previous builds"""
        print("🧹 Cleaning previous builds...")

        for dir in [self.dist_dir, self.build_dir]:
            if dir.exists():
                shutil.rmtree(dir)
                print(f"  ✓ Removed {dir}")

        print("✓ Clean complete\n")

    def download_model(self):
        """Download Whisper model if bundling"""
        if not self.bundle_model:
            print("⏭️  Skipping model download (on-demand mode)\n")
            return

        print("📥 Downloading Whisper large-v3 model...")

        model_path = self.models_dir / "whisper-large-v3"

        if model_path.exists():
            print("  ✓ Model already downloaded\n")
            return

        # Download using faster-whisper
        print("  This may take 5-10 minutes (~3GB download)...")

        subprocess.run([
            sys.executable, "-c",
            f"from faster_whisper import WhisperModel; "
            f"WhisperModel('large-v3', download_root='{self.models_dir}')"
        ], check=True)

        print("  ✓ Model downloaded\n")

    def build_executable(self):
        """Build executable with PyInstaller"""
        print("🔨 Building executable with PyInstaller...")

        spec_file = self.project_root / "uniqguru_stt.spec"

        if not spec_file.exists():
            print("  ❌ Spec file not found: uniqguru_stt.spec")
            print("  Run: pyi-makespec --onedir --windowed main.py")
            sys.exit(1)

        subprocess.run([
            "pyinstaller",
            str(spec_file),
            "--clean",
            "--noconfirm",
        ], check=True)

        print("  ✓ Executable built\n")

    def create_installer(self):
        """Create installer with Inno Setup"""
        print("📦 Creating installer with Inno Setup...")

        # Update version in Inno script
        iss_file = self.project_root / "installer.iss"

        if not iss_file.exists():
            print("  ❌ Installer script not found: installer.iss")
            sys.exit(1)

        # Read and update version
        with open(iss_file, 'r') as f:
            content = f.read()

        content = content.replace("AppVersion=1.0.0", f"AppVersion={self.version}")

        with open(iss_file, 'w') as f:
            f.write(content)

        # Compile installer
        subprocess.run([
            "iscc",
            str(iss_file),
        ], check=True)

        print("  ✓ Installer created\n")

    def sign_files(self, cert_path: str = None, cert_password: str = None):
        """Code sign executable and installer"""
        if not cert_path:
            print("⏭️  Skipping code signing (no certificate provided)\n")
            return

        print("🔐 Code signing files...")

        files_to_sign = [
            self.dist_dir / "UniqGuruSTT" / "UniqGuruSTT.exe",
            self.dist_dir / "installer" / f"UniqGuru_STT_Setup_v{self.version}.exe",
        ]

        for file in files_to_sign:
            if not file.exists():
                print(f"  ⚠️  File not found: {file}")
                continue

            subprocess.run([
                "signtool", "sign",
                "/f", cert_path,
                "/p", cert_password,
                "/tr", "http://timestamp.digicert.com",
                "/td", "SHA256",
                "/fd", "SHA256",
                str(file),
            ], check=True)

            print(f"  ✓ Signed: {file.name}")

        print("✓ Code signing complete\n")

    def build(self, sign_cert: str = None, sign_password: str = None):
        """Run complete build process"""
        print("=" * 60)
        print(f"UniqGuru STT - Windows Build v{self.version}")
        print(f"Bundle Model: {self.bundle_model}")
        print("=" * 60)
        print()

        try:
            self.clean()

            if self.bundle_model:
                self.download_model()

            self.build_executable()
            self.create_installer()

            if sign_cert:
                self.sign_files(sign_cert, sign_password)

            print("=" * 60)
            print("✅ BUILD COMPLETE!")
            print("=" * 60)

            installer_path = self.dist_dir / "installer" / f"UniqGuru_STT_Setup_v{self.version}.exe"

            if installer_path.exists():
                size_mb = installer_path.stat().st_size / 1024 / 1024
                print(f"\n📦 Installer: {installer_path}")
                print(f"📊 Size: {size_mb:.1f} MB")

        except Exception as e:
            print(f"\n❌ BUILD FAILED: {e}")
            sys.exit(1)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Build UniqGuru STT Windows installer")
    parser.add_argument("--version", default="1.0.0", help="Version number")
    parser.add_argument("--no-bundle-model", action="store_true", help="Don't bundle Whisper model")
    parser.add_argument("--cert", help="Path to code signing certificate (.pfx)")
    parser.add_argument("--cert-password", help="Certificate password")

    args = parser.parse_args()

    builder = WindowsBuilder(
        version=args.version,
        bundle_model=not args.no_bundle_model
    )

    builder.build(
        sign_cert=args.cert,
        sign_password=args.cert_password
    )