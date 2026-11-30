import gettext
import locale
import os
import signal
import sys

ENGINE_NAMES = {"darwin": "libnuvio_engine.dylib", "win32": "nuvio_engine.dll"}
EXECUTABLE_SUFFIX = ".exe" if sys.platform == "win32" else ""


def bundle_folder() -> str:
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def prepend_env(name: str, value: str):
    existing = os.environ.get(name, "")
    os.environ[name] = value + (os.pathsep + existing if existing else "")


def set_up_environment(base: str):
    typelib_folder = os.path.join(base, "girepository-1.0")
    if os.path.isdir(typelib_folder):
        prepend_env("GI_TYPELIB_PATH", typelib_folder)
    schema_folder = os.path.join(base, "share", "glib-2.0", "schemas")
    if os.path.isdir(schema_folder):
        prepend_env("GSETTINGS_SCHEMA_DIR", schema_folder)
    prepend_env("PATH", base)
    if sys.platform == "darwin":
        prepend_env("DYLD_FALLBACK_LIBRARY_PATH", base)
    os.environ.setdefault("NUVIO_ENGINE_LIBRARY", os.path.join(base, ENGINE_NAMES.get(sys.platform, "")))
    os.environ.setdefault("CHELSEA_JELLYFIN", os.path.join(base, "jellyfin", "jellyfin" + EXECUTABLE_SUFFIX))
    os.environ.setdefault("CHELSEA_FFMPEG", os.path.join(base, "ffmpeg" + EXECUTABLE_SUFFIX))


def send_output_to_log():
    if sys.stdout is not None:
        return
    log_folder = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "Chelsea")
    os.makedirs(log_folder, exist_ok=True)
    log = open(os.path.join(log_folder, "chelsea.log"), "w", encoding="utf-8", errors="replace", buffering=1)
    sys.stdout = sys.stderr = log


def set_up_translations(localedir: str):
    if hasattr(locale, "bindtextdomain"):
        locale.bindtextdomain("chelsea", localedir)
        locale.textdomain("chelsea")
    gettext.bindtextdomain("chelsea", localedir)
    gettext.textdomain("chelsea")
    translation = gettext.translation("chelsea", localedir, fallback=True)
    gettext.gettext = translation.gettext


def read_version(pkgdatadir: str) -> str:
    try:
        with open(os.path.join(pkgdatadir, "version"), encoding="utf-8") as version_file:
            return version_file.read().strip()
    except OSError:
        return ""


def main() -> int:
    base = bundle_folder()
    pkgdatadir = os.path.join(base, "share", "chelsea")
    set_up_environment(base)
    send_output_to_log()
    set_up_translations(os.path.join(base, "share", "locale"))
    sys.path.insert(1, pkgdatadir)
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    import gi

    gi.require_version("Gtk", "4.0")
    gi.require_version("Adw", "1")
    from gi.repository import Gio

    Gio.resources_register(Gio.Resource.load(os.path.join(pkgdatadir, "chelsea.gresource")))

    from chelsea import main as chelsea_main

    return chelsea_main.main(read_version(pkgdatadir))


if __name__ == "__main__":
    sys.exit(main())
