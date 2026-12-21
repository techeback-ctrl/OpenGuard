"""Resolve Start menu package entries locally, without executing an app or a shortcut."""
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

from agent.policy.desktop_apps import selectable
from agent.tray.app_files import MAX_ENTRIES, MAX_EXE_BYTES, executable_identity, local_file
from shared.app_picker import MAX_CHOICES, valid_label


@dataclass(frozen=True)
class StoreApp:
    label: str
    root: Path
    app_id: str
    target: Path


def package_entry(label, root, app_id):
    if not valid_label(label) or not app_id or root.parent.name.casefold() != "windowsapps":
        return None
    manifest = root/"AppxManifest.xml"
    local_file(manifest, 2*1024*1024)
    with manifest.open("rb") as stream:
        data = stream.read(2*1024*1024 + 1)
    if len(data) > 2*1024*1024 or b"<!doctype" in data.lower() or b"\x00" in data:
        return None
    apps = ElementTree.fromstring(data).findall("./{*}Applications/{*}Application")
    paths = [app.get("Executable") for app in apps if app.get("Id") == app_id]
    if len(paths) != 1 or not paths[0]:
        return None
    relative = Path(paths[0].replace("\\", "/"))
    if relative.anchor or ".." in relative.parts or not selectable(relative.name):
        return None
    target = root/relative
    local_file(target, MAX_EXE_BYTES)
    return StoreApp(label, root, app_id, target)


def package_choices(current):
    import pythoncom
    from win32com.client.dynamic import Dispatch

    folder = Dispatch("Shell.Application").NameSpace("shell:AppsFolder")
    if not folder:
        return
    for i, item in enumerate(folder.Items()):
        if i >= MAX_ENTRIES or not current():
            break
        try:
            app_id = item.Path.partition("!")[2]
            if not app_id:
                continue
            location = item.ExtendedProperty("System.AppUserModel.PackageInstallPath")
            if location:
                entry = package_entry(item.Name, Path(location), app_id)
                if entry:
                    yield entry
        except (AttributeError, TypeError, ValueError, OSError, ElementTree.ParseError, pythoncom.com_error):
            continue


def merge_choices(shortcuts, current):
    import pythoncom

    entries = {entry.target: entry for entry in shortcuts}
    try:
        for entry in package_choices(current):
            entries.setdefault(entry.target, entry)
    except (AttributeError, ImportError, OSError, pythoncom.com_error):
        # A missing package provider must not disable the existing desktop picker.
        pass
    labels = {}
    for entry in entries.values():
        key = entry.label.casefold()
        labels[key] = None if key in labels else entry
    return [labels[k] for k in sorted(labels) if labels[k] is not None][:MAX_CHOICES]


def identify_package(entry, current):
    try:
        refreshed = package_entry(entry.label, entry.root, entry.app_id)
        if refreshed == entry and current():
            return executable_identity(entry.target, current)
    except (ValueError, OSError, ElementTree.ParseError):
        pass
    return None
