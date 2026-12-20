# -*- mode: python ; encoding: utf-8 -*-
"""PyInstaller spec za lokalni Windows build Cirrus Redact (brez licenciranja)."""
from PyInstaller.utils.hooks import collect_all

datas = [
    ('static', 'static'),
    ('hf_cache', 'hf_cache'),
    ('tesseract-bin', 'tesseract-bin'),
]
binaries = []
hiddenimports = []

for pkg in [
    'gliner2',
    'presidio_analyzer',
    'presidio_anonymizer',
    'sl_core_news_sm',
    'thinc',
    'spacy',
    'peft',
    'sentencepiece',
    'transformers',
    'uvicorn',
]:
    try:
        d, b, h = collect_all(pkg)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception as e:
        print('collect_all failed for', pkg, ':', e)

a = Analysis(
    ['launcher_local.py'],
    pathex=['.'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['licensing', 'webview', 'stripe'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CirrusRedact',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='CirrusRedact',
)
