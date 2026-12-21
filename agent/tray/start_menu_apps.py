"""Read ordinary desktop shortcuts from the Standard User's Start menu."""
import ntpath
import os
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from agent.policy.desktop_apps import selectable
from agent.tray.app_windows import ordinary_path
from agent.sync.lab_config import existing_directory, local_path
from agent.tray.app_files import MAX_ENTRIES, MAX_EXE_BYTES, executable_identity, local_file
from shared.app_picker import MAX_CHOICES, valid_label

MAX_DEPTH = 6
MAX_SHORTCUT_BYTES = 512 * 1024
SLGP_RAWPATH = 0x4
CSIDL_FLAG_DONT_VERIFY = 0x4000


@dataclass(frozen=True)
class StartMenuApp:
    label: str
    shortcut: Path
    target: Path


def shortcuts(root, current):
    try:
        root = local_path(root)
        if not all(existing_directory(path) for path in (*reversed(root.parents), root)):
            return
    except (OSError, ValueError):
        return
    pending, remaining = [(root, 0)], MAX_ENTRIES
    while pending and remaining and current():
        folder, depth = pending.pop()
        try:
            if not existing_directory(folder):
                continue
            with os.scandir(folder) as entries:
                for entry in entries:
                    if not remaining or not current():
                        return
                    remaining -= 1
                    path = Path(entry.path)
                    if path.suffix.lower() == ".lnk" and entry.is_file(follow_symlinks=False):
                        yield path
                    elif depth < MAX_DEPTH and entry.is_dir(follow_symlinks=False) and entry.name.casefold() != "startup":
                        pending.append((path, depth + 1))
        except (OSError, ValueError):
            continue


def shortcut_target(shortcut, windows, read_target):
    try:
        local_file(shortcut, MAX_SHORTCUT_BYTES)
        value = read_target(shortcut)
        if not value:
            return None
        target = local_path(ntpath.expandvars(value))
        if not selectable(target.name) or not ordinary_path(target, windows):
            return None
        local_file(target, MAX_EXE_BYTES)
    except (OSError, ValueError):
        return None
    return target


def menu_choices(roots, windows, read_target, current):
    targets, labels = set(), {}
    for root in roots:
        for shortcut in shortcuts(root, current):
            label = shortcut.stem.strip()
            if not valid_label(label):
                continue
            target = shortcut_target(shortcut, windows, read_target)
            if target is None or target in targets:
                continue
            targets.add(target)
            key = label.casefold()
            labels[key] = None if key in labels else StartMenuApp(label, shortcut, target)
    return [labels[key] for key in sorted(labels) if labels[key] is not None][:MAX_CHOICES]


@contextmanager
def shell_apartment():
    import pythoncom

    pythoncom.CoInitializeEx(pythoncom.COINIT_APARTMENTTHREADED)
    try:
        yield
    finally:
        pythoncom.CoUninitialize()


def read_shortcut_target(path):
    import pythoncom
    from win32com.shell import shell

    try:
        shortcut = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None, pythoncom.CLSCTX_INPROC_SERVER,
                                             shell.IID_IShellLink)
        shortcut.QueryInterface(pythoncom.IID_IPersistFile).Load(str(path), 0)
        return shortcut.GetPath(SLGP_RAWPATH)[0]
    except pythoncom.com_error:
        return None


def program_folders():
    import pywintypes
    from win32com.shell import shell, shellcon

    for kind in (shellcon.CSIDL_PROGRAMS, shellcon.CSIDL_COMMON_PROGRAMS):
        try:
            path = shell.SHGetFolderPath(0, kind | CSIDL_FLAG_DONT_VERIFY, None, 0)
        except (pywintypes.error, pywintypes.com_error):
            continue
        if path:
            yield Path(path)


class WindowsStartMenu:
    def scan(self, current):
        import win32api
        from agent.tray.store_apps import merge_choices

        with shell_apartment():
            entries = menu_choices(program_folders(), Path(win32api.GetWindowsDirectory()), read_shortcut_target, current)
            return merge_choices(entries, current)

    def identify(self, entry, current):
        import win32api
        from agent.tray.store_apps import StoreApp, identify_package

        if not current():
            return None
        if isinstance(entry, StoreApp):
            return identify_package(entry, current)
        with shell_apartment():
            target = shortcut_target(entry.shortcut, Path(win32api.GetWindowsDirectory()), read_shortcut_target)
        return executable_identity(target, current) if target == entry.target else None
