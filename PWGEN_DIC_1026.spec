# -*- mode: python ; coding: utf-8 -*-
# PWGEN DIC 10.26 - un solo .exe con la lista EFF empaquetada.

a = Analysis(
    ['PWGEN_DIC_1026.py'],
    pathex=[],
    binaries=[],
    datas=[('eff_large_words.txt', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='PWGEN_DIC_1026',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info_pwgen.txt',
)
