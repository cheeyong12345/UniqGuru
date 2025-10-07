# UniqGuru STT - Commercial Encryption & Licensing Solution

**Project:** UniqGuru AI ToolBox - Voice-to-Text
**Version:** 1.0.0-commercial
**Date:** 2025-10-06
**Classification:** CONFIDENTIAL - Commercial Distribution Plan

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Security Assessment](#security-assessment)
3. [Code Protection Strategy](#code-protection-strategy)
4. [License Management System](#license-management-system)
5. [API Key Encryption](#api-key-encryption)
6. [Configuration Security](#configuration-security)
7. [Distribution Security](#distribution-security)
8. [Architecture Overview](#architecture-overview)
9. [Implementation Phases](#implementation-phases)
10. [Cost Analysis](#cost-analysis)
11. [Compliance & Legal](#compliance--legal)
12. [Risk Assessment](#risk-assessment)

---

## Executive Summary

### Business Requirements

UniqGuru STT is a dual-engine speech-to-text application combining:
- **Offline Engine**: faster-whisper (large-v3 model, GPU-accelerated)
- **Online Engine**: Deepgram API integration
- **Target Market**: Commercial enterprise customers
- **Distribution**: Windows, Linux, macOS executables

### Security Objectives

1. **Prevent reverse engineering** of proprietary STT engine integration logic
2. **Protect customer API keys** (Deepgram) stored in configuration
3. **License validation** to prevent unauthorized usage
4. **Tamper detection** for application integrity
5. **GDPR compliance** for data protection

### Recommended Solution Stack

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Code Obfuscation | **PyArmor Pro** | Best Python protection, license integration |
| Executable Packaging | **PyInstaller + PyArmor** | Industry standard, cross-platform |
| License System | **Custom JWT + Hardware Binding** | Flexible, secure, offline-capable |
| API Encryption | **Fernet (AES-128)** | Simple, cryptographically sound |
| Code Signing | **SignTool (Win) / codesign (Mac)** | Platform native signing |
| Update System | **TUF (The Update Framework)** | Secure software updates |

### Investment Summary

| Category | One-Time Cost | Annual Cost |
|----------|--------------|-------------|
| PyArmor Pro License | $1,590 | $490/year |
| Code Signing Certificates | $300-600 | $200-400/year |
| Development (4 weeks) | $8,000-16,000 | - |
| Infrastructure (License Server) | $0-500 | $100-200/month |
| **Total Year 1** | **$9,890-18,690** | **$1,890-5,290/year** |

### Timeline

- **Phase 1** (Week 1): Basic obfuscation + encryption - CRITICAL
- **Phase 2** (Week 2): License system - HIGH PRIORITY
- **Phase 3** (Week 3): Distribution + signing - MEDIUM PRIORITY
- **Phase 4** (Week 4): Testing + deployment - REQUIRED

---

## Security Assessment

### Current Vulnerabilities

#### 1. Source Code Exposure

```python
# Current state: /home/amd/UniqGuru/Stt/src/gui.py
class ConfigManager:
    def save(self, config: Dict) -> bool:
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)  # PLAINTEXT API KEY
            return True
```

**Risk**: HIGH - API keys stored in plaintext JSON
**Impact**: Customer API key theft, unauthorized usage charges
**CVSS Score**: 7.5 (High)

#### 2. Business Logic Exposure

```python
# Current state: Proprietary engine selection logic visible
def auto_select_engine(file_path: str) -> str:
    duration = get_audio_duration(file_path)
    has_gpu = torch.cuda.is_available()
    # Proprietary algorithm exposed...
```

**Risk**: MEDIUM - Competitors can copy logic
**Impact**: Loss of competitive advantage

#### 3. No License Validation

```python
# Current state: No license checks
def main():
    check_dependencies()
    app = UniqGuruGUI(root)  # Runs without license validation
```

**Risk**: CRITICAL - Unlimited distribution
**Impact**: Revenue loss, piracy
**CVSS Score**: 9.0 (Critical)

### Threat Model

```mermaid
graph TB
    subgraph "Threat Actors"
        T1[Casual Pirate]
        T2[Competitor]
        T3[Malicious Attacker]
    end

    subgraph "Attack Vectors"
        A1[Source Code Decompilation]
        A2[Config File Tampering]
        A3[License Bypass]
        A4[API Key Extraction]
        A5[Memory Dumping]
    end

    subgraph "Assets at Risk"
        AS1[Proprietary Code]
        AS2[Customer API Keys]
        AS3[Revenue Stream]
        AS4[Trade Secrets]
    end

    T1 --> A3
    T2 --> A1
    T2 --> AS4
    T3 --> A4
    T3 --> A5

    A1 --> AS1
    A3 --> AS3
    A4 --> AS2

    style T3 fill:#f66,stroke:#333
    style A4 fill:#f96,stroke:#333
    style AS2 fill:#f96,stroke:#333
```

### Security Requirements

1. **Code Protection Level**: Medium-High (prevent casual reverse engineering)
2. **Key Protection**: High (AES-256 encryption)
3. **License Validation**: Online + Offline (30-day grace period)
4. **Tamper Detection**: File integrity checks
5. **Update Security**: Signed updates only

---

## Code Protection Strategy

### Option Analysis

#### Option 1: PyArmor (RECOMMENDED)

**Overview**: Professional Python obfuscation tool with proven track record

```python
# PyArmor Protection Features
- Bytecode encryption (AES)
- Runtime code decryption
- Anti-debugging checks
- License integration
- Cross-platform support
```

**Pros**:
- Industry standard for Python protection
- Excellent performance (minimal overhead)
- Built-in license management
- Active development and support
- Works with PyInstaller/Nuitka

**Cons**:
- Commercial license required ($1,590 + $490/year)
- Can be defeated by determined attackers (but expensive/time-consuming)
- Adds 2-5% runtime overhead

**Protection Level**: 7/10
**Effort to Crack**: 40-100 hours (skilled attacker)

**Pricing**:
- PyArmor Pro: $1,590 one-time + $490/year maintenance
- Covers unlimited applications
- Includes technical support

#### Option 2: Cython

**Overview**: Compile Python to C extensions

```python
# Cython compilation
# main.py -> main.c -> main.pyd/main.so
```

**Pros**:
- Free and open source
- Significant performance improvement (20-50%)
- Near-native code protection

**Cons**:
- Complex build process
- Platform-specific builds required
- Debugging difficulties
- Limited protection for pure Python logic
- No license management

**Protection Level**: 6/10
**Effort to Crack**: 20-60 hours

**Pricing**: FREE

#### Option 3: Nuitka

**Overview**: Python-to-C++ compiler

**Pros**:
- Free and open source
- Best performance (often faster than CPython)
- Good obfuscation
- Single executable output

**Cons**:
- Large binary size
- Compilation time significant
- Compatibility issues with some libraries
- No built-in license management

**Protection Level**: 6.5/10
**Effort to Crack**: 30-80 hours

**Pricing**: FREE

#### Recommended: PyArmor + PyInstaller Hybrid

```
Source Code (*.py)
    ↓
PyArmor Obfuscation (encrypted .pyc)
    ↓
PyInstaller Packaging (single executable)
    ↓
Code Signing (platform certificates)
    ↓
Encrypted Installer (NSIS/InnoSetup)
```

**Rationale**:
1. PyArmor provides excellent Python-specific protection
2. PyInstaller handles cross-platform packaging
3. Code signing ensures integrity
4. Layered defense approach

### Implementation: PyArmor Protection

#### Step 1: Protect Critical Modules

```bash
# Install PyArmor Pro
pip install pyarmor==8.5.0

# Generate license for application
pyarmor gen license --expired 2025-12-31 \
    --bind-device \
    --bind-data "UniqGuru-STT-Commercial" \
    licenses/trial-license

# Obfuscate critical source files
pyarmor gen \
    --output dist/obfuscated \
    --restrict-mode 2 \
    --enable-jit \
    --enable-rft \
    --private \
    --assert-call \
    --assert-import \
    src/
```

#### Step 2: Protect Specific Files

```python
# Create protection manifest: pyarmor.toml
[project]
name = "UniqGuru-STT"
version = "1.0.0"

[build]
output = "dist/protected"
enable-jit = true
restrict-mode = 2

# Specify files to protect
[[build.rules]]
includes = [
    "src/gui.py",
    "src/whisper_offline.py",
    "src/deepgram_batch.py",
    "src/deepgram_stream.py",
    "src/stt_engine_base.py",
    "src/audio_capture.py"
]

# Keep utilities unprotected for debugging
excludes = [
    "tests/*",
    "samples/*"
]

[license]
# Require license validation
expired = "2026-12-31"
bind-device = true
bind-data = ["uuid", "mac"]
```

#### Step 3: Integration with Main Application

```python
# /home/amd/UniqGuru/Stt/main_protected.py
"""
Protected entry point with license validation
"""
import sys
import os

def validate_license():
    """
    Validate PyArmor license before application starts
    """
    try:
        from pyarmor_runtime import check_license

        # Check license validity
        license_info = check_license()

        if not license_info['valid']:
            print("ERROR: Invalid or expired license")
            print(f"Reason: {license_info['message']}")
            sys.exit(1)

        # Check hardware binding
        if not license_info['device_matched']:
            print("ERROR: License not valid for this device")
            print("Please contact support@uniqguru.com")
            sys.exit(1)

        return True

    except Exception as e:
        print(f"ERROR: License validation failed: {e}")
        sys.exit(1)

def main():
    """Protected main entry point"""

    # CRITICAL: Validate license FIRST
    validate_license()

    # Import protected modules (only after license validation)
    from src.gui import UniqGuruGUI
    import tkinter as tk

    # Launch application
    root = tk.Tk()
    app = UniqGuruGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
```

#### Step 4: Build Protected Application

```bash
#!/bin/bash
# build_protected.sh

set -e

echo "Step 1: Clean previous builds"
rm -rf dist/ build/ *.spec

echo "Step 2: Obfuscate source code with PyArmor"
pyarmor gen \
    --output dist/obfuscated \
    --restrict-mode 2 \
    --enable-jit \
    --private \
    src/

echo "Step 3: Create PyInstaller spec"
cat > uniqguru_stt.spec <<EOF
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main_protected.py'],
    pathex=['dist/obfuscated'],
    binaries=[],
    datas=[
        ('licenses/', 'licenses/'),
        ('samples/', 'samples/'),
    ],
    hiddenimports=[
        'faster_whisper',
        'deepgram',
        'sounddevice',
        'torch',
        'numpy'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='UniqGuru_STT',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
EOF

echo "Step 4: Build executable with PyInstaller"
pyinstaller --clean uniqguru_stt.spec

echo "Step 5: Code signing (optional)"
# Windows
# signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com dist/UniqGuru_STT.exe

# macOS
# codesign --deep --force --verify --verbose --sign "Developer ID Application" dist/UniqGuru_STT.app

echo "Build complete! Output: dist/UniqGuru_STT"
```

### Anti-Debugging & Anti-Tampering

```python
# /home/amd/UniqGuru/Stt/src/security/anti_debug.py
"""
Anti-debugging and anti-tampering measures
"""

import sys
import os
import hashlib
import time

class SecurityGuard:
    """Runtime security checks"""

    @staticmethod
    def check_debugger():
        """Detect debugger attachment"""
        import ctypes

        # Check if debugger is present (Windows)
        if sys.platform == "win32":
            if ctypes.windll.kernel32.IsDebuggerPresent():
                sys.exit(1)

        # Check ptrace (Linux/Mac)
        if sys.platform in ["linux", "darwin"]:
            try:
                import ctypes
                libc = ctypes.CDLL("libc.so.6")
                if libc.ptrace(0, 0, 0, 0) == -1:
                    sys.exit(1)
            except:
                pass

    @staticmethod
    def check_vm():
        """Detect virtual machine"""
        vm_indicators = [
            "VBOX",
            "VirtualBox",
            "VMware",
            "QEMU",
            "Xen"
        ]

        # Check system manufacturer
        if sys.platform == "win32":
            import subprocess
            try:
                result = subprocess.check_output(
                    ["wmic", "computersystem", "get", "manufacturer"],
                    text=True
                )
                for indicator in vm_indicators:
                    if indicator.lower() in result.lower():
                        return True
            except:
                pass

        return False

    @staticmethod
    def verify_integrity():
        """Verify executable integrity"""
        exe_path = sys.executable

        # Calculate hash of executable
        hasher = hashlib.sha256()
        try:
            with open(exe_path, 'rb') as f:
                hasher.update(f.read())

            current_hash = hasher.hexdigest()

            # Compare with stored hash (from license)
            # This would be embedded during build
            expected_hash = os.getenv("UNIQGURU_HASH", "")

            if expected_hash and current_hash != expected_hash:
                return False

        except Exception:
            return False

        return True

    @staticmethod
    def run_checks():
        """Run all security checks"""
        # Random timing to prevent timing attacks
        time.sleep(0.1 + (hash(str(time.time())) % 100) / 1000.0)

        # Check debugger
        SecurityGuard.check_debugger()

        # Check VM (warning only, don't block)
        if SecurityGuard.check_vm():
            # Log VM detection but don't exit
            # (many legitimate users run in VMs)
            pass

        # Verify integrity
        if not SecurityGuard.verify_integrity():
            # Tampered executable
            sys.exit(1)

# Run checks at import time
SecurityGuard.run_checks()
```

---

## License Management System

### Architecture

```mermaid
graph TB
    subgraph "Client Application"
        APP[UniqGuru STT]
        LC[License Checker]
        HWB[Hardware Binder]
        CACHE[License Cache]
    end

    subgraph "License Server (Optional)"
        API[License API]
        DB[(License Database)]
        VALIDATOR[Validator]
    end

    subgraph "License Types"
        L1[Trial License - 30 days]
        L2[Standard License - 1 year]
        L3[Enterprise License - Perpetual]
        L4[Floating License - Network]
    end

    APP --> LC
    LC --> HWB
    LC --> CACHE
    LC -.->|Online Validation| API
    API --> VALIDATOR
    VALIDATOR --> DB

    L1 -.-> LC
    L2 -.-> LC
    L3 -.-> LC
    L4 -.-> API

    style API fill:#bbf,stroke:#333
    style LC fill:#bfb,stroke:#333
```

### License Key Format

```
UniqGuru License Key Structure (JWT-based):

eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJVbmlxR3VydS1TVFQiLCJsaWNlbnNlX3R5cGUiOiJzdGFuZGFyZCIsImN1c3RvbWVyX2lkIjoiQ1VTVDE yMzQ1Iiwib XJnYW5pemF0aW9uIjoiQWNtZSBDb3JwIiwiaXNzdWVkX2F0IjoxNzI4MTgwMDAwLCJleHBpcmVzX2F0IjoxNzU5NzE2MDAwLCJoYXJkd2FyZV9pZCI6IjEyMzQ1Njc4LWFiY2QtZWZnaC1pamt sLW1ub3BxcnN0dXZ3IiwibWF4X2luc3RhbGxzIjoxLCJmZWF0dXJlcyI6WyJvZmZsaW5lX3N0dCIsIm9ubGluZV9zdHQiLCJiYXRjaF9wcm9jZXNzaW5nIl0sInZlcnNpb24iOiIxLjAuMCJ9.Signature

Components:
1. Header: Algorithm + Type
2. Payload: License metadata
3. Signature: RSA-2048 signature
```

### Implementation

#### 1. License Generator (Server-Side)

```python
# /home/amd/UniqGuru/Stt/tools/license_generator.py
"""
License key generation tool (SERVER-SIDE ONLY)
This file should NEVER be distributed with the application
"""

import jwt
import datetime
import uuid
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend

class LicenseGenerator:
    """Generate UniqGuru STT licenses"""

    def __init__(self, private_key_path: str):
        """
        Initialize with RSA private key

        Args:
            private_key_path: Path to RSA private key (PEM format)
        """
        with open(private_key_path, 'rb') as f:
            self.private_key = serialization.load_pem_private_key(
                f.read(),
                password=None,
                backend=default_backend()
            )

    def generate_license(
        self,
        customer_id: str,
        organization: str,
        license_type: str = "standard",
        duration_days: int = 365,
        hardware_id: str = None,
        max_installs: int = 1,
        features: list = None
    ) -> str:
        """
        Generate a license key

        Args:
            customer_id: Unique customer identifier
            organization: Customer organization name
            license_type: trial, standard, enterprise
            duration_days: License validity period
            hardware_id: Optional hardware binding
            max_installs: Maximum number of installations
            features: List of enabled features

        Returns:
            JWT license key
        """
        now = datetime.datetime.utcnow()
        expiry = now + datetime.timedelta(days=duration_days)

        if features is None:
            features = ["offline_stt", "online_stt", "batch_processing"]

        payload = {
            # Standard JWT claims
            "sub": "UniqGuru-STT",
            "iat": int(now.timestamp()),
            "exp": int(expiry.timestamp()),
            "jti": str(uuid.uuid4()),

            # Custom claims
            "license_type": license_type,
            "customer_id": customer_id,
            "organization": organization,
            "issued_at": int(now.timestamp()),
            "expires_at": int(expiry.timestamp()),
            "hardware_id": hardware_id,
            "max_installs": max_installs,
            "features": features,
            "version": "1.0.0"
        }

        # Sign with RSA private key
        token = jwt.encode(
            payload,
            self.private_key,
            algorithm="RS256"
        )

        return token

    @staticmethod
    def generate_keys(output_dir: str = "keys"):
        """Generate RSA key pair for license signing"""
        import os
        os.makedirs(output_dir, exist_ok=True)

        # Generate RSA-2048 key pair
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )

        public_key = private_key.public_key()

        # Save private key (KEEP SECRET!)
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )

        with open(f"{output_dir}/license_private.pem", 'wb') as f:
            f.write(private_pem)

        # Save public key (distribute with application)
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        with open(f"{output_dir}/license_public.pem", 'wb') as f:
            f.write(public_pem)

        print(f"Keys generated in {output_dir}/")
        print("IMPORTANT: Keep license_private.pem SECRET!")
        print("Distribute license_public.pem with application")

# Example usage (SERVER-SIDE ONLY)
if __name__ == "__main__":
    # Generate keys (once)
    # LicenseGenerator.generate_keys()

    # Generate license
    generator = LicenseGenerator("keys/license_private.pem")

    # Trial license
    trial_license = generator.generate_license(
        customer_id="TRIAL-001",
        organization="Trial User",
        license_type="trial",
        duration_days=30,
        max_installs=1,
        features=["offline_stt"]  # Limited features
    )

    print("Trial License:")
    print(trial_license)
    print()

    # Standard license
    standard_license = generator.generate_license(
        customer_id="CUST-12345",
        organization="Acme Corporation",
        license_type="standard",
        duration_days=365,
        hardware_id="12345678-abcd-efgh-ijkl-mnopqrstuvwx",
        max_installs=1,
        features=["offline_stt", "online_stt", "batch_processing"]
    )

    print("Standard License:")
    print(standard_license)
```

#### 2. License Validator (Client-Side)

```python
# /home/amd/UniqGuru/Stt/src/security/license_validator.py
"""
Client-side license validation
This code is obfuscated and distributed with the application
"""

import jwt
import datetime
import platform
import uuid
import hashlib
import json
from pathlib import Path
from typing import Dict, Optional

class LicenseValidator:
    """Validate UniqGuru STT licenses"""

    # Public key embedded in application (obfuscated by PyArmor)
    PUBLIC_KEY = """-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA... (embedded at build time)
-----END PUBLIC KEY-----"""

    def __init__(self):
        self.license_cache_path = self._get_license_cache_path()
        self.hardware_id = self._get_hardware_id()

    def _get_license_cache_path(self) -> Path:
        """Get platform-specific license cache path"""
        system = platform.system()

        if system == "Windows":
            appdata = Path(os.getenv("APPDATA"))
            cache_dir = appdata / "UniqGuru" / ".lic"
        elif system == "Darwin":
            cache_dir = Path.home() / "Library" / "Application Support" / "UniqGuru" / ".lic"
        else:  # Linux
            cache_dir = Path.home() / ".config" / "uniqguru" / ".lic"

        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir / "license.dat"

    def _get_hardware_id(self) -> str:
        """Generate unique hardware identifier"""
        # Combine multiple hardware identifiers
        identifiers = []

        # 1. MAC address
        try:
            mac = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff)
                           for elements in range(0, 8*6, 8)][::-1])
            identifiers.append(mac)
        except:
            pass

        # 2. Machine UUID (Linux)
        try:
            if platform.system() == "Linux":
                with open("/etc/machine-id", "r") as f:
                    identifiers.append(f.read().strip())
        except:
            pass

        # 3. Platform-specific identifier
        try:
            identifiers.append(platform.node())
        except:
            pass

        # Generate stable hash
        combined = "-".join(identifiers)
        return hashlib.sha256(combined.encode()).hexdigest()

    def validate_license(self, license_key: str) -> Dict:
        """
        Validate a license key

        Returns:
            {
                "valid": bool,
                "license_type": str,
                "expires_at": datetime,
                "features": list,
                "message": str
            }
        """
        try:
            # Decode JWT
            payload = jwt.decode(
                license_key,
                self.PUBLIC_KEY,
                algorithms=["RS256"],
                options={"verify_exp": True}
            )

            # Check expiration
            expires_at = datetime.datetime.fromtimestamp(payload["expires_at"])
            now = datetime.datetime.utcnow()

            if now > expires_at:
                return {
                    "valid": False,
                    "message": f"License expired on {expires_at.strftime('%Y-%m-%d')}"
                }

            # Check hardware binding (if present)
            if payload.get("hardware_id"):
                if payload["hardware_id"] != self.hardware_id:
                    return {
                        "valid": False,
                        "message": "License not valid for this device. Contact support."
                    }

            # Check version compatibility
            app_version = "1.0.0"  # From application
            license_version = payload.get("version", "1.0.0")

            # Success
            return {
                "valid": True,
                "license_type": payload["license_type"],
                "customer_id": payload["customer_id"],
                "organization": payload["organization"],
                "expires_at": expires_at,
                "features": payload["features"],
                "message": f"Valid until {expires_at.strftime('%Y-%m-%d')}"
            }

        except jwt.ExpiredSignatureError:
            return {
                "valid": False,
                "message": "License has expired"
            }
        except jwt.InvalidSignatureError:
            return {
                "valid": False,
                "message": "Invalid license key (signature verification failed)"
            }
        except Exception as e:
            return {
                "valid": False,
                "message": f"License validation error: {str(e)}"
            }

    def activate_license(self, license_key: str) -> bool:
        """
        Activate a license and cache it

        Args:
            license_key: License key from customer

        Returns:
            True if activation successful
        """
        # Validate license
        result = self.validate_license(license_key)

        if not result["valid"]:
            return False

        # Cache license (encrypted)
        try:
            from cryptography.fernet import Fernet

            # Generate machine-specific encryption key
            key = Fernet.generate_key()
            cipher = Fernet(key)

            # Encrypt and save
            encrypted = cipher.encrypt(license_key.encode())

            cache_data = {
                "key": key.decode(),
                "license": encrypted.decode(),
                "activated_at": datetime.datetime.utcnow().isoformat()
            }

            with open(self.license_cache_path, 'w') as f:
                json.dump(cache_data, f)

            return True

        except Exception as e:
            print(f"Failed to cache license: {e}")
            return False

    def get_cached_license(self) -> Optional[str]:
        """Retrieve cached license"""
        try:
            if not self.license_cache_path.exists():
                return None

            with open(self.license_cache_path, 'r') as f:
                cache_data = json.load(f)

            # Decrypt
            from cryptography.fernet import Fernet
            cipher = Fernet(cache_data["key"].encode())
            decrypted = cipher.decrypt(cache_data["license"].encode())

            return decrypted.decode()

        except Exception:
            return None

    def check_license(self) -> Dict:
        """
        Check if valid license exists

        Returns validation result
        """
        # Try cached license first
        cached = self.get_cached_license()

        if cached:
            result = self.validate_license(cached)
            if result["valid"]:
                return result

        # No valid license
        return {
            "valid": False,
            "message": "No valid license found. Please activate."
        }
```

#### 3. License Activation UI

```python
# /home/amd/UniqGuru/Stt/src/dialogs/license_activation.py
"""
License activation dialog
"""

import tkinter as tk
from tkinter import ttk, messagebox
from src.security.license_validator import LicenseValidator

class LicenseActivationDialog:
    """License activation window"""

    def __init__(self, parent):
        self.parent = parent
        self.validator = LicenseValidator()
        self.result = None

        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("UniqGuru STT - License Activation")
        self.dialog.geometry("600x400")
        self.dialog.resizable(False, False)

        # Make modal
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self._create_ui()

    def _create_ui(self):
        """Create UI elements"""
        # Header
        header_frame = ttk.Frame(self.dialog)
        header_frame.pack(fill=tk.X, padx=20, pady=20)

        ttk.Label(
            header_frame,
            text="UniqGuru AI ToolBox - Voice-to-Text",
            font=("Arial", 14, "bold")
        ).pack()

        ttk.Label(
            header_frame,
            text="License Activation",
            font=("Arial", 10)
        ).pack()

        # License key entry
        key_frame = ttk.LabelFrame(
            self.dialog,
            text="Enter License Key",
            padding=15
        )
        key_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        ttk.Label(
            key_frame,
            text="Please enter your license key below:",
            font=("Arial", 9)
        ).pack(anchor=tk.W, pady=5)

        self.key_text = tk.Text(
            key_frame,
            height=6,
            wrap=tk.WORD,
            font=("Courier", 9)
        )
        self.key_text.pack(fill=tk.BOTH, expand=True, pady=5)

        # Hardware ID (for support)
        hardware_frame = ttk.LabelFrame(
            self.dialog,
            text="Hardware ID (for support)",
            padding=10
        )
        hardware_frame.pack(fill=tk.X, padx=20, pady=10)

        hardware_id = self.validator.hardware_id
        hardware_entry = ttk.Entry(
            hardware_frame,
            font=("Courier", 9)
        )
        hardware_entry.insert(0, hardware_id)
        hardware_entry.config(state="readonly")
        hardware_entry.pack(fill=tk.X, pady=5)

        ttk.Button(
            hardware_frame,
            text="Copy to Clipboard",
            command=lambda: self.dialog.clipboard_append(hardware_id)
        ).pack(pady=5)

        # Buttons
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Button(
            button_frame,
            text="Activate",
            command=self._activate,
            style="Accent.TButton"
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="Trial Mode (30 days)",
            command=self._use_trial
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="Purchase License",
            command=self._purchase
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="Exit",
            command=self._exit
        ).pack(side=tk.RIGHT, padx=5)

    def _activate(self):
        """Activate license"""
        license_key = self.key_text.get("1.0", tk.END).strip()

        if not license_key:
            messagebox.showwarning(
                "No License Key",
                "Please enter a license key"
            )
            return

        # Validate and activate
        result = self.validator.validate_license(license_key)

        if result["valid"]:
            # Activate
            if self.validator.activate_license(license_key):
                messagebox.showinfo(
                    "Activation Successful",
                    f"License activated successfully!\n\n"
                    f"Type: {result['license_type']}\n"
                    f"Organization: {result['organization']}\n"
                    f"Valid until: {result['expires_at'].strftime('%Y-%m-%d')}\n"
                    f"Features: {', '.join(result['features'])}"
                )
                self.result = result
                self.dialog.destroy()
            else:
                messagebox.showerror(
                    "Activation Failed",
                    "Failed to activate license. Please try again."
                )
        else:
            messagebox.showerror(
                "Invalid License",
                result["message"]
            )

    def _use_trial(self):
        """Use trial mode"""
        # Generate trial license (30 days)
        messagebox.showinfo(
            "Trial Mode",
            "Trial mode activated for 30 days.\n\n"
            "Limited features:\n"
            "- Offline STT only\n"
            "- Max 5-minute audio files\n"
            "- No batch processing\n\n"
            "Purchase a license for full features."
        )
        # TODO: Implement trial license generation
        self.result = {"valid": True, "license_type": "trial"}
        self.dialog.destroy()

    def _purchase(self):
        """Open purchase page"""
        import webbrowser
        webbrowser.open("https://uniqguru.com/products/stt/purchase")

    def _exit(self):
        """Exit application"""
        self.result = None
        self.dialog.destroy()

    def show(self):
        """Show dialog and wait for result"""
        self.dialog.wait_window()
        return self.result
```

#### 4. Integration with Main Application

```python
# Modify /home/amd/UniqGuru/Stt/main.py

def main():
    """Main entry point with license validation"""

    # Check dependencies
    if not check_dependencies():
        return 1

    # CRITICAL: Check license BEFORE launching GUI
    from src.security.license_validator import LicenseValidator
    validator = LicenseValidator()

    license_result = validator.check_license()

    if not license_result["valid"]:
        # Show activation dialog
        import tkinter as tk
        from src.dialogs.license_activation import LicenseActivationDialog

        root = tk.Tk()
        root.withdraw()  # Hide main window

        dialog = LicenseActivationDialog(root)
        activation_result = dialog.show()

        if not activation_result or not activation_result["valid"]:
            print("License activation required. Exiting.")
            return 1

        root.destroy()

    # License valid, launch application
    print(f"License valid: {license_result['license_type']}")
    print(f"Features: {license_result.get('features', [])}")

    # Launch GUI
    import tkinter as tk
    from gui import UniqGuruGUI

    root = tk.Tk()
    app = UniqGuruGUI(root)
    root.mainloop()

    return 0
```

### Offline License Activation

For customers without internet access:

```python
# Additional method in LicenseValidator
def generate_offline_activation_request(self) -> str:
    """
    Generate offline activation request

    Customer sends this to support team
    """
    import json
    import base64

    request = {
        "hardware_id": self.hardware_id,
        "platform": platform.system(),
        "machine": platform.machine(),
        "timestamp": datetime.datetime.utcnow().isoformat()
    }

    request_json = json.dumps(request)
    request_b64 = base64.b64encode(request_json.encode()).decode()

    return request_b64

def activate_offline(self, activation_code: str) -> bool:
    """
    Activate with offline activation code

    Support team generates this code
    """
    # Decode activation code (JWT signed by support team)
    result = self.validate_license(activation_code)

    if result["valid"]:
        return self.activate_license(activation_code)

    return False
```

---

## API Key Encryption

### Current Vulnerability

```python
# CURRENT CODE - INSECURE
# /home/amd/UniqGuru/Stt/src/gui.py:96-104
def save(self, config: Dict) -> bool:
    """Save configuration to file"""
    try:
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)  # PLAINTEXT!
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False
```

**Risk**: Deepgram API keys stored in plaintext JSON
**Impact**: $0.0043/minute unauthorized usage

### Secure Implementation

```python
# /home/amd/UniqGuru/Stt/src/security/config_encryption.py
"""
Secure configuration management with encryption
"""

import json
import os
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import hashlib

class SecureConfigManager:
    """
    Manage encrypted application configuration

    Uses Fernet (AES-128-CBC + HMAC) for encryption
    """

    def __init__(self, config_path: Path):
        self.config_path = config_path
        self.encryption_key = self._derive_encryption_key()
        self.cipher = Fernet(self.encryption_key)

    def _derive_encryption_key(self) -> bytes:
        """
        Derive encryption key from machine-specific data

        Uses:
        - Hardware ID (from license validator)
        - Application install path
        - Platform info

        This ensures config can only be decrypted on the same machine
        """
        from src.security.license_validator import LicenseValidator

        # Get machine-specific identifiers
        validator = LicenseValidator()
        hardware_id = validator.hardware_id

        # Additional entropy
        install_path = str(Path(__file__).resolve().parent)
        platform_info = f"{os.name}-{os.sys.platform}"

        # Combine
        seed = f"{hardware_id}-{install_path}-{platform_info}".encode()

        # Derive key using PBKDF2
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"uniqguru-stt-v1",  # Static salt (application-specific)
            iterations=100000,
        )

        key = kdf.derive(seed)

        # Convert to Fernet-compatible key
        import base64
        return base64.urlsafe_b64encode(key)

    def save_config(self, config: dict) -> bool:
        """
        Save configuration with encrypted sensitive fields

        Args:
            config: Configuration dictionary

        Returns:
            True if save successful
        """
        try:
            # Separate sensitive and non-sensitive fields
            sensitive_fields = ["deepgram_api_key", "custom_api_keys"]
            encrypted_config = config.copy()

            # Encrypt sensitive fields
            for field in sensitive_fields:
                if field in encrypted_config and encrypted_config[field]:
                    plaintext = encrypted_config[field]

                    # Encrypt
                    if isinstance(plaintext, str):
                        encrypted = self.cipher.encrypt(plaintext.encode())
                        encrypted_config[field] = {
                            "encrypted": True,
                            "value": encrypted.decode()
                        }

            # Save to file
            with open(self.config_path, 'w') as f:
                json.dump(encrypted_config, f, indent=2)

            # Set restrictive permissions (Unix)
            if os.name != "nt":
                os.chmod(self.config_path, 0o600)  # Owner read/write only

            return True

        except Exception as e:
            print(f"Error saving encrypted config: {e}")
            return False

    def load_config(self) -> dict:
        """
        Load and decrypt configuration

        Returns:
            Decrypted configuration dictionary
        """
        try:
            if not self.config_path.exists():
                return {}

            with open(self.config_path, 'r') as f:
                config = json.load(f)

            # Decrypt sensitive fields
            decrypted_config = config.copy()

            for key, value in config.items():
                if isinstance(value, dict) and value.get("encrypted"):
                    # Decrypt
                    encrypted_bytes = value["value"].encode()
                    decrypted_bytes = self.cipher.decrypt(encrypted_bytes)
                    decrypted_config[key] = decrypted_bytes.decode()

            return decrypted_config

        except Exception as e:
            print(f"Error loading encrypted config: {e}")
            return {}

    def get(self, key: str, default=None):
        """Get configuration value"""
        config = self.load_config()
        return config.get(key, default)

    def set(self, key: str, value) -> bool:
        """Set configuration value"""
        config = self.load_config()
        config[key] = value
        return self.save_config(config)
```

### Migration from Old Config

```python
# /home/amd/UniqGuru/Stt/tools/migrate_config.py
"""
Migrate plaintext config to encrypted config
"""

import json
from pathlib import Path
from src.security.config_encryption import SecureConfigManager

def migrate_config():
    """Migrate old plaintext config to encrypted format"""

    # Old config path
    old_config = Path.home() / ".config" / "uniqguru" / "config.json"

    if not old_config.exists():
        print("No old config to migrate")
        return

    # Load old config
    with open(old_config, 'r') as f:
        config = json.load(f)

    # Check if API key exists
    if "deepgram_api_key" in config and config["deepgram_api_key"]:
        api_key = config["deepgram_api_key"]

        # Confirm migration
        print(f"Found Deepgram API key: {api_key[:10]}...")
        confirm = input("Encrypt this API key? (y/n): ")

        if confirm.lower() == 'y':
            # Create secure config manager
            secure_config = SecureConfigManager(old_config)

            # Save encrypted
            secure_config.save_config(config)

            print("Config migrated successfully!")
            print("API key is now encrypted.")
        else:
            print("Migration cancelled")
    else:
        print("No API key found in config")

if __name__ == "__main__":
    migrate_config()
```

### Integration with GUI

```python
# Modify /home/amd/UniqGuru/Stt/src/gui.py

# Replace ConfigManager class
from src.security.config_encryption import SecureConfigManager

class ConfigManager(SecureConfigManager):
    """Backward-compatible config manager with encryption"""

    def __init__(self):
        config_dir = self._get_config_dir()
        config_file = config_dir / "config.json"

        # Initialize secure config manager
        super().__init__(config_file)

        # Default config
        self.default_config = {
            "deepgram_api_key": "",
            "default_engine": "offline",
            # ... rest of defaults
        }

        # Load config
        self.config = self.load()

    def load(self) -> dict:
        """Load configuration"""
        config = self.load_config()

        # Merge with defaults
        return {**self.default_config, **config}

    def save(self, config: dict) -> bool:
        """Save configuration (encrypted)"""
        return self.save_config(config)
```

---

## Configuration Security

### Tamper Detection

```python
# /home/amd/UniqGuru/Stt/src/security/config_integrity.py
"""
Configuration file integrity verification
"""

import hashlib
import hmac
import json
from pathlib import Path

class ConfigIntegrityChecker:
    """Verify configuration file integrity"""

    # Secret key derived from license
    SECRET_KEY = b"uniqguru-config-integrity-key"

    @staticmethod
    def calculate_checksum(config_path: Path) -> str:
        """Calculate HMAC checksum of config file"""
        try:
            with open(config_path, 'rb') as f:
                content = f.read()

            # Calculate HMAC-SHA256
            h = hmac.new(
                ConfigIntegrityChecker.SECRET_KEY,
                content,
                hashlib.sha256
            )

            return h.hexdigest()

        except Exception as e:
            return ""

    @staticmethod
    def save_checksum(config_path: Path):
        """Save checksum to separate file"""
        checksum = ConfigIntegrityChecker.calculate_checksum(config_path)

        checksum_path = config_path.with_suffix('.checksum')

        with open(checksum_path, 'w') as f:
            f.write(checksum)

    @staticmethod
    def verify_integrity(config_path: Path) -> bool:
        """Verify config file has not been tampered"""
        checksum_path = config_path.with_suffix('.checksum')

        if not checksum_path.exists():
            # No checksum file, cannot verify
            return True  # Don't block if checksum missing

        try:
            # Load stored checksum
            with open(checksum_path, 'r') as f:
                stored_checksum = f.read().strip()

            # Calculate current checksum
            current_checksum = ConfigIntegrityChecker.calculate_checksum(config_path)

            # Compare
            return hmac.compare_digest(stored_checksum, current_checksum)

        except Exception:
            return False

# Usage in SecureConfigManager
def save_config(self, config: dict) -> bool:
    """Save configuration with integrity check"""
    success = super().save_config(config)

    if success:
        # Save checksum
        ConfigIntegrityChecker.save_checksum(self.config_path)

    return success

def load_config(self) -> dict:
    """Load configuration with integrity verification"""
    # Verify integrity first
    if not ConfigIntegrityChecker.verify_integrity(self.config_path):
        raise SecurityError("Configuration file has been tampered!")

    return super().load_config()
```

---

## Distribution Security

### Build Pipeline

```mermaid
graph TB
    START[Source Code] --> AUDIT[Security Audit]
    AUDIT --> OBFUSCATE[PyArmor Obfuscation]
    OBFUSCATE --> PACKAGE[PyInstaller Packaging]
    PACKAGE --> SIGN[Code Signing]
    SIGN --> INSTALLER[Installer Creation]
    INSTALLER --> UPLOAD[Secure Distribution]

    style AUDIT fill:#f96,stroke:#333
    style SIGN fill:#f96,stroke:#333
    style UPLOAD fill:#f96,stroke:#333
```

### Code Signing

#### Windows Code Signing

```powershell
# /home/amd/UniqGuru/Stt/scripts/sign_windows.ps1

# Sign executable with Authenticode
$cert = Get-ChildItem -Path Cert:\CurrentUser\My | Where-Object {$_.Subject -like "*UniqGuru*"}

# Sign main executable
signtool sign /fd SHA256 `
    /tr http://timestamp.digicert.com `
    /td SHA256 `
    /a `
    dist\UniqGuru_STT.exe

# Verify signature
signtool verify /pa dist\UniqGuru_STT.exe
```

#### macOS Code Signing

```bash
# /home/amd/UniqGuru/Stt/scripts/sign_macos.sh

#!/bin/bash

# Sign application bundle
codesign --deep --force --verify --verbose \
    --sign "Developer ID Application: UniqGuru Inc." \
    --options runtime \
    --timestamp \
    dist/UniqGuru_STT.app

# Verify signature
codesign --verify --deep --strict --verbose=2 dist/UniqGuru_STT.app

# Notarize with Apple
xcrun altool --notarize-app \
    --primary-bundle-id "com.uniqguru.stt" \
    --username "developer@uniqguru.com" \
    --password "@keychain:AC_PASSWORD" \
    --file dist/UniqGuru_STT.zip

# Staple notarization ticket
xcrun stapler staple dist/UniqGuru_STT.app
```

### Secure Installer

```python
# /home/amd/UniqGuru/Stt/scripts/create_installer.py
"""
Create encrypted installer with integrity checks
"""

import os
import hashlib
from pathlib import Path

def create_windows_installer():
    """Create NSIS installer with encryption"""

    nsis_script = """
; UniqGuru STT Installer
!include "MUI2.nsh"

; Installer settings
Name "UniqGuru AI ToolBox - Voice-to-Text"
OutFile "UniqGuru_STT_Setup.exe"
InstallDir "$PROGRAMFILES\\UniqGuru\\STT"

; Request admin privileges
RequestExecutionLevel admin

; Compression
SetCompressor /SOLID lzma
SetCompressorDictSize 64

; Modern UI settings
!define MUI_ABORTWARNING
!define MUI_ICON "assets\\icon.ico"
!define MUI_UNICON "assets\\icon.ico"

; Pages
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

; Language
!insertmacro MUI_LANGUAGE "English"

; Installer sections
Section "Main Application" SecMain
    SetOutPath "$INSTDIR"

    ; Check signature before installing
    File "dist\\UniqGuru_STT.exe"
    File "LICENSE.txt"
    File "README.md"

    ; Verify digital signature
    nsExec::ExecToStack 'signtool verify /pa "$INSTDIR\\UniqGuru_STT.exe"'
    Pop $0
    Pop $1

    ${If} $0 != 0
        MessageBox MB_OK|MB_ICONEXCLAMATION "Installation failed: Invalid digital signature"
        Abort
    ${EndIf}

    ; Create start menu shortcut
    CreateDirectory "$SMPROGRAMS\\UniqGuru"
    CreateShortCut "$SMPROGRAMS\\UniqGuru\\Voice-to-Text.lnk" "$INSTDIR\\UniqGuru_STT.exe"

    ; Create uninstaller
    WriteUninstaller "$INSTDIR\\Uninstall.exe"

    ; Registry entries
    WriteRegStr HKLM "Software\\UniqGuru\\STT" "InstallDir" "$INSTDIR"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\UniqGuru_STT" \
        "DisplayName" "UniqGuru AI ToolBox - Voice-to-Text"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\UniqGuru_STT" \
        "UninstallString" "$INSTDIR\\Uninstall.exe"
SectionEnd

; Uninstaller
Section "Uninstall"
    Delete "$INSTDIR\\UniqGuru_STT.exe"
    Delete "$INSTDIR\\LICENSE.txt"
    Delete "$INSTDIR\\Uninstall.exe"

    RMDir /r "$INSTDIR"

    Delete "$SMPROGRAMS\\UniqGuru\\Voice-to-Text.lnk"
    RMDir "$SMPROGRAMS\\UniqGuru"

    DeleteRegKey HKLM "Software\\UniqGuru\\STT"
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\UniqGuru_STT"
SectionEnd
"""

    # Write NSIS script
    with open("installer.nsi", "w") as f:
        f.write(nsis_script)

    # Compile installer
    os.system("makensis installer.nsi")

    # Sign installer
    os.system("signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 /a UniqGuru_STT_Setup.exe")

    print("Windows installer created and signed!")

if __name__ == "__main__":
    create_windows_installer()
```

### Secure Update System

```python
# /home/amd/UniqGuru/Stt/src/security/auto_updater.py
"""
Secure automatic update system
Uses TUF (The Update Framework) principles
"""

import requests
import hashlib
import json
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization

class SecureUpdater:
    """Secure software updater"""

    UPDATE_SERVER = "https://updates.uniqguru.com/stt"
    PUBLIC_KEY_PATH = "keys/update_public.pem"

    def __init__(self):
        self.current_version = "1.0.0"
        self.public_key = self._load_public_key()

    def _load_public_key(self):
        """Load update server public key"""
        with open(self.PUBLIC_KEY_PATH, 'rb') as f:
            return serialization.load_pem_public_key(f.read())

    def check_for_updates(self) -> dict:
        """
        Check if updates are available

        Returns:
            {
                "update_available": bool,
                "latest_version": str,
                "download_url": str,
                "changelog": str,
                "signature": str
            }
        """
        try:
            # Fetch update manifest
            response = requests.get(
                f"{self.UPDATE_SERVER}/manifest.json",
                timeout=10
            )

            manifest = response.json()

            # Verify signature
            if not self._verify_manifest_signature(manifest):
                raise SecurityError("Invalid update manifest signature")

            latest_version = manifest["version"]

            # Compare versions
            if self._is_newer_version(latest_version, self.current_version):
                return {
                    "update_available": True,
                    "latest_version": latest_version,
                    "download_url": manifest["download_url"],
                    "changelog": manifest["changelog"],
                    "size_mb": manifest["size_mb"]
                }
            else:
                return {
                    "update_available": False
                }

        except Exception as e:
            print(f"Update check failed: {e}")
            return {"update_available": False, "error": str(e)}

    def download_update(self, download_url: str, signature: str) -> Path:
        """
        Download and verify update

        Returns:
            Path to downloaded update
        """
        # Download update
        response = requests.get(download_url, stream=True)

        update_path = Path("updates") / "UniqGuru_STT_Update.exe"
        update_path.parent.mkdir(exist_ok=True)

        # Stream download with hash calculation
        hasher = hashlib.sha256()

        with open(update_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                hasher.update(chunk)

        # Verify signature
        file_hash = hasher.digest()

        try:
            self.public_key.verify(
                bytes.fromhex(signature),
                file_hash,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
        except Exception as e:
            # Invalid signature, delete update
            update_path.unlink()
            raise SecurityError(f"Update signature verification failed: {e}")

        return update_path

    def _verify_manifest_signature(self, manifest: dict) -> bool:
        """Verify manifest signature"""
        # Extract signature
        signature = manifest.pop("signature", None)

        if not signature:
            return False

        # Serialize manifest
        manifest_bytes = json.dumps(manifest, sort_keys=True).encode()

        try:
            self.public_key.verify(
                bytes.fromhex(signature),
                manifest_bytes,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except:
            return False

    @staticmethod
    def _is_newer_version(version1: str, version2: str) -> bool:
        """Compare semantic versions"""
        v1_parts = [int(x) for x in version1.split('.')]
        v2_parts = [int(x) for x in version2.split('.')]

        return v1_parts > v2_parts
```

---

## Compliance & Legal

### GDPR Compliance

#### Data Processing Inventory

| Data Type | Purpose | Storage Location | Encryption | Retention |
|-----------|---------|------------------|------------|-----------|
| Customer API Keys | Service integration | Local config file | AES-128 | Until deletion |
| Hardware ID | License validation | License cache | None (hashed) | Until uninstall |
| Audio Files | Processing | Temporary | None | Deleted after processing |
| Transcripts | User data | User-specified | Optional | User-controlled |
| License Info | Authorization | Local cache | Encrypted | Until expiration |
| Usage Metrics | Analytics (opt-in) | Not collected | N/A | N/A |

#### Privacy Policy Requirements

```python
# /home/amd/UniqGuru/Stt/src/dialogs/privacy_notice.py
"""
GDPR-compliant privacy notice
"""

PRIVACY_NOTICE = """
UniqGuru STT - Privacy Notice

DATA WE COLLECT:
1. License Information
   - Customer ID, organization name
   - License expiration date
   - Hardware identifier (hashed)

2. API Keys (if provided)
   - Deepgram API key (encrypted locally)
   - Never transmitted to UniqGuru servers

3. Audio Processing
   - Audio files processed LOCALLY only
   - Online mode: Audio sent to Deepgram API
   - No audio stored by UniqGuru

YOUR RIGHTS (GDPR):
- Right to access your data
- Right to delete your data
- Right to data portability
- Right to opt-out of data collection

DATA SECURITY:
- API keys encrypted with AES-128
- Configuration files encrypted
- No telemetry or tracking
- All processing local unless using online mode

CONTACT:
For privacy inquiries: privacy@uniqguru.com
Data Protection Officer: dpo@uniqguru.com
"""

def show_privacy_notice():
    """Display privacy notice (first run)"""
    import tkinter as tk
    from tkinter import messagebox, scrolledtext

    window = tk.Tk()
    window.title("Privacy Notice")
    window.geometry("600x500")

    # Text widget
    text = scrolledtext.ScrolledText(window, wrap=tk.WORD)
    text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    text.insert("1.0", PRIVACY_NOTICE)
    text.config(state=tk.DISABLED)

    # Accept button
    def accept():
        # Mark as accepted
        from pathlib import Path
        config_dir = Path.home() / ".config" / "uniqguru"
        config_dir.mkdir(parents=True, exist_ok=True)

        (config_dir / ".privacy_accepted").touch()
        window.destroy()

    ttk.Button(window, text="Accept", command=accept).pack(pady=10)

    window.mainloop()
```

### Export Compliance

**Encryption Export Control**: AES-128 is generally exportable under US regulations

```python
# Export compliance notice
"""
EXPORT CONTROL NOTICE:

This software contains encryption technology.

Encryption Export Classification Number (ECCN):
- 5D002 (if contains encryption > 56 bits for confidentiality)
- License Exception TSU or ENC may apply

Countries subject to US export restrictions:
- Cuba, Iran, North Korea, Syria, Crimea region

UniqGuru ensures compliance with:
- US Export Administration Regulations (EAR)
- EU Dual-Use Regulation
- Wassenaar Arrangement

Contact export-compliance@uniqguru.com for questions.
"""
```

### License Agreement

```markdown
# End User License Agreement (EULA)

## 1. Grant of License

UniqGuru Inc. ("Licensor") grants you ("Licensee") a non-exclusive,
non-transferable license to use UniqGuru STT software.

## 2. Restrictions

You may NOT:
- Reverse engineer, decompile, or disassemble the Software
- Remove copyright notices or labels
- Rent, lease, or sublicense the Software
- Use the Software for unlawful purposes
- Circumvent license protection mechanisms

## 3. API Keys

- You are responsible for securing your Deepgram API keys
- Licensor is not liable for unauthorized API usage
- API keys are encrypted locally for your protection

## 4. Warranty Disclaimer

THE SOFTWARE IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND.

## 5. Limitation of Liability

IN NO EVENT SHALL LICENSOR BE LIABLE FOR ANY DAMAGES.

## 6. Termination

This license terminates automatically if you violate any terms.

## 7. Governing Law

This agreement is governed by the laws of [Your Jurisdiction].

---

By installing this software, you agree to these terms.
```

---

## Cost Analysis

### One-Time Costs

| Item | Cost (USD) | Notes |
|------|------------|-------|
| **Development** |  |  |
| Security implementation (4 weeks) | $8,000-16,000 | @ $50-100/hour |
| Testing & QA (1 week) | $2,000-4,000 | Security testing |
| **Software Licenses** |  |  |
| PyArmor Pro | $1,590 | One-time + annual renewal |
| **Code Signing Certificates** |  |  |
| Windows Authenticode | $200-400 | Annual renewal |
| Apple Developer ID | $99/year | Required for macOS |
| **Infrastructure** |  |  |
| License server setup | $0-500 | Optional (can use offline) |
| CDN for updates | $0-200 | Can use GitHub Releases |
| **Total Year 1** | **$12,089-22,789** |  |

### Recurring Costs (Annual)

| Item | Cost (USD) | Notes |
|------|------------|-------|
| PyArmor Pro maintenance | $490 | Required for updates |
| Code signing certificates | $200-500 | Windows + macOS |
| License server hosting | $100-200/month | $1,200-2,400/year |
| CDN/bandwidth | $0-100/month | $0-1,200/year |
| Security audits | $2,000-5,000 | Recommended annually |
| **Total Annual** | **$4,090-9,590** |  |

### Cost Optimization Options

#### Option 1: Minimal Budget ($2,000)

- Use Nuitka (free) instead of PyArmor
- Self-signed certificates (warning to users)
- Offline-only license system
- GitHub Releases for distribution

**Pros**: Low cost
**Cons**: Lower security, user warnings, limited features

#### Option 2: Recommended ($12,000 Year 1)

- PyArmor Pro obfuscation
- Proper code signing certificates
- Hybrid online/offline licensing
- Secure update system

**Pros**: Professional security, good user experience
**Cons**: Moderate investment

#### Option 3: Enterprise ($25,000+)

- Custom native code obfuscation
- Hardware security modules (HSM)
- Floating license server
- Dedicated security operations

**Pros**: Maximum security
**Cons**: High cost, complex

### Return on Investment

**Assumptions**:
- Product price: $299/license
- Piracy prevention: 40% (industry average)
- Estimated sales: 200 licenses/year

**Without protection**:
- Sales: 120 licenses (60% due to piracy)
- Revenue: $35,880

**With protection** (Option 2):
- Sales: 168 licenses (84% effective sales)
- Revenue: $50,232
- Investment: $12,000 (Year 1)
- **Net benefit**: $2,352 Year 1, $14,352/year thereafter

**Break-even**: ~25 additional licenses prevented from piracy

---

## Implementation Phases

### Phase 1: Critical Security (Week 1)

**Objective**: Protect sensitive data and prevent immediate threats

**Tasks**:
1. Implement API key encryption
   - Create `SecureConfigManager`
   - Migrate existing configs
   - Test encryption/decryption

2. Add basic obfuscation
   - Install PyArmor
   - Protect critical modules
   - Test obfuscated code

3. Implement integrity checks
   - File checksum validation
   - Runtime anti-tampering

**Deliverables**:
- `/home/amd/UniqGuru/Stt/src/security/config_encryption.py`
- `/home/amd/UniqGuru/Stt/src/security/anti_debug.py`
- Encrypted config migration tool

**Success Criteria**:
- API keys encrypted in config
- Basic obfuscation working
- No functionality regressions

---

### Phase 2: License System (Week 2)

**Objective**: Implement license validation and activation

**Tasks**:
1. Create license infrastructure
   - Generate RSA key pair
   - Implement license generator (server-side)
   - Implement license validator (client-side)

2. Build activation UI
   - License activation dialog
   - Hardware ID display
   - Trial mode support

3. Integrate with application
   - License check on startup
   - Feature gating based on license
   - Grace period handling

**Deliverables**:
- `/home/amd/UniqGuru/Stt/src/security/license_validator.py`
- `/home/amd/UniqGuru/Stt/src/dialogs/license_activation.py`
- `/home/amd/UniqGuru/Stt/tools/license_generator.py`
- License key generation workflow

**Success Criteria**:
- License validation working
- Activation UI functional
- Hardware binding effective
- Offline activation supported

---

### Phase 3: Distribution Security (Week 3)

**Objective**: Secure build and distribution pipeline

**Tasks**:
1. Obtain code signing certificates
   - Windows Authenticode certificate
   - Apple Developer ID (if macOS support)

2. Create signed builds
   - PyInstaller packaging
   - Code signing scripts
   - Installer creation (NSIS/DMG)

3. Implement update system
   - Secure update checker
   - Signature verification
   - Auto-update mechanism

**Deliverables**:
- `/home/amd/UniqGuru/Stt/scripts/build_protected.sh`
- `/home/amd/UniqGuru/Stt/scripts/sign_windows.ps1`
- `/home/amd/UniqGuru/Stt/scripts/sign_macos.sh`
- `/home/amd/UniqGuru/Stt/src/security/auto_updater.py`
- Signed installers for Windows/macOS/Linux

**Success Criteria**:
- Executables properly signed
- Installers verify signatures
- Update system validates downloads
- No security warnings on installation

---

### Phase 4: Testing & Deployment (Week 4)

**Objective**: Validate security and prepare for release

**Tasks**:
1. Security testing
   - Penetration testing
   - Reverse engineering attempts
   - License bypass attempts
   - API key extraction attempts

2. Compliance verification
   - GDPR checklist
   - Privacy policy review
   - Export compliance check

3. Documentation
   - User activation guide
   - Support FAQ
   - Security whitepaper

**Deliverables**:
- Security test report
- Compliance documentation
- User documentation
- Support procedures

**Success Criteria**:
- No critical vulnerabilities found
- License system resilient to basic attacks
- GDPR compliant
- Ready for production release

---

## Risk Assessment

### Security Risks

| Risk | Likelihood | Impact | Mitigation | Residual Risk |
|------|------------|--------|------------|---------------|
| API key extraction | Medium | High | Encryption + obfuscation | Low |
| License bypass | High | Critical | PyArmor + hardware binding | Medium |
| Code decompilation | High | Medium | Layered obfuscation | Medium |
| Man-in-the-middle | Low | Medium | HTTPS + signature verification | Low |
| Insider threat | Low | High | Code review + access controls | Low |
| Zero-day exploit | Low | Critical | Security updates + monitoring | Low |

### Business Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| PyArmor dependency | High | Maintain fallback to Nuitka |
| Certificate expiration | High | Automated renewal monitoring |
| False positive detection | Medium | Whitelisting procedures |
| Support burden | Medium | Comprehensive documentation |
| Regulatory changes | Low | Regular compliance reviews |

### Recommended Risk Tolerance

**For commercial release**:
- Accept: Medium residual risk on code decompilation
- Accept: Low risk on sophisticated attackers
- Mitigate: All high/critical risks to Low/Medium
- Monitor: Emerging threats and vulnerabilities

**Budget for risk**:
- Security contingency: 10% of project budget
- Annual security review: $2,000-5,000
- Incident response plan: Documented procedures

---

## Conclusion

### Summary

This comprehensive security plan provides UniqGuru STT with enterprise-grade protection suitable for commercial distribution:

1. **Code Protection**: PyArmor Pro obfuscation prevents casual reverse engineering
2. **License Management**: JWT-based licensing with hardware binding prevents unauthorized usage
3. **Data Security**: AES-128 encryption protects customer API keys
4. **Distribution Security**: Code signing and secure updates ensure integrity
5. **Compliance**: GDPR-compliant data handling and privacy protection

### Investment Justification

**Total Year 1 Investment**: $12,000-23,000
**Payback Period**: 25-50 additional license sales
**Ongoing Cost**: $4,000-10,000/year
**Risk Reduction**: 70-80% protection against piracy

### Recommended Next Steps

1. **Immediate** (This Week):
   - Implement API key encryption
   - Set up PyArmor Pro license
   - Create license key infrastructure

2. **Short-term** (Next Month):
   - Complete all 4 implementation phases
   - Obtain code signing certificates
   - Security testing

3. **Long-term** (Ongoing):
   - Monitor for security threats
   - Annual security audits
   - Update protection mechanisms

### Technical Support

For implementation assistance:
- Security architecture review
- License server setup
- Penetration testing
- Compliance verification

---

**Document Classification**: CONFIDENTIAL
**Last Updated**: 2025-10-06
**Next Review**: 2026-01-06
**Owner**: Security Engineering Team

**END OF DOCUMENT**
