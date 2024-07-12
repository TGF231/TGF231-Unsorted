# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:\\Users\\thiag\\Documents\\GitHub\\pessoal\\XML\\MyApp\\main.py'],
    pathex=[],
    binaries=[],
    datas=[('C:\\Users\\thiag\\Documents\\GitHub\\pessoal\\XML\\MyApp\\icons\\arrow-down.svg', 'img'), ('C:\\Users\\thiag\\Documents\\GitHub\\pessoal\\XML\\MyApp\\icons\\arrow-down-on.svg', 'omg'), ('C:\\Users\\thiag\\Documents\\GitHub\\pessoal\\XML\\MyApp\\icons\\icon.ico', 'img')],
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
    name='XML Scrapper',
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
    icon=['C:\\Users\\thiag\\Documents\\GitHub\\pessoal\\XML\\MyApp\\icons\\icon.ico'],
)
