import os

from PyInstaller.utils.hooks.gi import get_gi_typelibs

ROOT = os.environ["CHELSEA_ROOT"]
BUILD = os.path.join(ROOT, "build")
EXTRA_BINARIES = [path for path in os.environ.get("CHELSEA_BINARIES", "").split(os.pathsep) if path]
ICON = os.environ.get("CHELSEA_ICON") or None

binaries = [(path, ".") for path in EXTRA_BINARIES]
gi_datas = []
hiddenimports = ["gi", "cairo", "gi._gi_cairo", "mpv", "httpx", "diskcache"]
for namespace, version in [
    ("GLib", "2.0"), ("GObject", "2.0"), ("Gio", "2.0"), ("GModule", "2.0"),
    ("cairo", "1.0"), ("HarfBuzz", "0.0"), ("Graphene", "1.0"),
    ("Pango", "1.0"), ("PangoCairo", "1.0"), ("GdkPixbuf", "2.0"),
    ("Gdk", "4.0"), ("Gsk", "4.0"), ("Gtk", "4.0"), ("Adw", "1"),
]:
    try:
        found_binaries, found_datas, found_imports = get_gi_typelibs(namespace, version)
        binaries += found_binaries
        gi_datas += found_datas
        hiddenimports += found_imports
    except Exception as error:
        print(f"WARN: could not collect GI namespace {namespace}-{version}: {error}")

a = Analysis(
    [os.path.join(ROOT, "build-aux", "entry.py")],
    pathex=[os.path.join(BUILD, "pypkg")],
    binaries=binaries,
    datas=gi_datas + [
        (os.environ["CHELSEA_GRESOURCE"], "share/chelsea"),
        (os.path.join(BUILD, "version"), "share/chelsea"),
        (os.path.join(BUILD, "schemas"), "share/glib-2.0/schemas"),
        (os.path.join(BUILD, "locale"), "share/locale"),
        (os.path.join(ROOT, "data", "icons", "hicolor"), "share/icons/hicolor"),
    ],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={
        "gi": {
            "icons": ["Adwaita"],
            "themes": ["Adwaita"],
            "module-versions": {"Gtk": "4.0", "Adw": "1"},
        }
    },
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Chelsea",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=ICON,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="Chelsea",
)
