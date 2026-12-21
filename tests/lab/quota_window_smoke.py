"""Only exercise windows created by this test. No real desktop scan or SCM operations."""
import hashlib
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import win32con
import win32gui

from agent.policy.desktop_apps import parent_rule
from agent.service.ipc import caller
from agent.service.quota_ipc import quota_request, QuotaPipeClient
from agent.tray import app_windows, game_guard

LIMIT = dict(mode="restricted", restricted=True, reason="quota_exhausted")
FIXTURE = """
using System;
using System.Windows.Forms;
using System.Drawing;

class Sample : Form {
    protected override bool ShowWithoutActivation { get { return true; } }
    static void Main() {
        using (var f = new Sample()) {
            f.ShowInTaskbar = false;
            f.StartPosition = FormStartPosition.Manual;
            f.Location = new Point(-10000, -10000);
            f.Shown += (s, e) => Console.WriteLine(f.Handle.ToInt64());
            var timeout = new Timer { Interval = 20000 };
            timeout.Tick += (s, e) => f.Close();
            timeout.Start();
            Application.Run(f);
        }
    }
}
"""


def wait_for(condition):
    deadline = time.monotonic() + 3
    while not condition():
        if time.monotonic() > deadline:
            raise AssertionError("fixture state not reached")
        time.sleep(0.025)


def exercise(hwnd, pid, path):
    expected = caller()
    rules = []
    pipe = QuotaPipeClient.__new__(QuotaPipeClient)
    def decide(app):
        return parent_rule(app, {"app_rules": rules}, LIMIT)
    pipe.exchange = lambda req: quota_request(req, expected, expected, None, decide)
    cache = game_guard.ForegroundIdentity()
    def inspect():
        assert app_windows.window_pid(hwnd) == pid
        return game_guard.foreground_game(LIMIT, lambda: True, pipe.app_status, cache)
    with patch.object(win32gui, "GetForegroundWindow", return_value=hwnd), \
            patch.object(win32gui, "EnumWindows", lambda cb, arg: cb(hwnd, arg)):
        wait_for(lambda: app_windows.visible(hwnd))
        assert app_windows.behind(0, lambda: True, None) == [hwnd]
        assert inspect() == ("limit", path.name)
        wait_for(lambda: win32gui.IsIconic(hwnd))
        assert not app_windows.behind(0, lambda: True, None)
        win32gui.ShowWindow(hwnd, win32con.SW_SHOWNOACTIVATE)
        wait_for(lambda: app_windows.visible(hwnd))
        rules.append(dict(name=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), action="allow"))
        assert inspect() is False and not win32gui.IsIconic(hwnd)
        rules[0]["action"] = "block"
        assert inspect() == path.name
        wait_for(lambda: win32gui.IsIconic(hwnd))


def run(compiler):
    with tempfile.TemporaryDirectory(prefix="ogk-fixture-") as folder:
        source = Path(folder)/"Sample.cs"
        source.write_text(FIXTURE, encoding="utf-8")
        path = source.with_name("New Portable Game.exe")
        subprocess.run([compiler, "/nologo", "/target:exe", "/platform:x64",
                        "/reference:System.Windows.Forms.dll", "/reference:System.Drawing.dll",
                        "/out:"+str(path), str(source)], check=True)
        for _ in range(2):
            with subprocess.Popen([path], stdout=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW) as child:
                hwnd = int(child.stdout.readline())
                try:
                    exercise(hwnd, child.pid, path)
                finally:
                    if win32gui.IsWindow(hwnd) and app_windows.window_pid(hwnd) == child.pid:
                        win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                    child.wait(timeout=25)
                assert child.returncode == 0
        print("Two fixture processes minimized, restored, allowed and explicitly blocked")


if __name__ == "__main__":
    run(sys.argv[1])
