# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for UniqGuru STT

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Include source files
        ('src/*.py', 'src/'),

        # Include assets if any
        ('assets/*', 'assets/'),

        # Include Whisper model (for full bundle option)
        # Comment out for on-demand download version
        ('models/whisper-large-v3/*', 'models/whisper-large-v3/'),

        # Include any config files
        ('.env.example', '.'),
    ],
    hiddenimports=[
        'faster_whisper',
        'torch',
        'torch._C',
        'torch.nn',
        'sounddevice',
        'tkinter',
        'numpy',
        'python-dotenv',
        # Skip Deepgram if not using
        # 'deepgram',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'pandas',
        'pytest',
        'sphinx',
        'notebook',
        'jupyter',
        'deepgram',  # Exclude Deepgram for now
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='UniqGuruSTT',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Compress executable
    console=False,  # No console window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',  # Add icon file
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[
        'Qt5Core.dll',
        'Qt5Gui.dll',
        'Qt5Widgets.dll',
    ],
    name='UniqGuruSTT',
)