"""Guard visible copy separately from protocol names, CLI messages and paths."""
import ast
from pathlib import Path
import re

from agent.tray.setup import StartupNotice

ROOT = Path(__file__).resolve().parents[2]
MARKERS = re.compile(r"\blab\b|thử nghiệm|người lớn|giả lập|dữ liệu mẫu|phòng thực hành|\bdemo\b", re.I)


def test_web_copy():
    files = [*ROOT.glob("server/templates/*.html"), *ROOT.glob("server/static/*.js")]
    assert files
    assert not [p.name for p in files if MARKERS.search(p.read_text("utf8"))]


def test_python_copy():
    files = [*ROOT.glob("agent/tray/*.py"), *ROOT.glob("server/*.py"), ROOT/"tools/lab_setup_ui.py"]
    matches = []
    for path in files:
        for node in ast.walk(ast.parse(path.read_text("utf-8-sig"))):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if re.search("[ạ-ỹđ]", node.value) and MARKERS.search(node.value):
                    matches.append((path.name, node.lineno))
    assert not matches


def test_pairing_disclosure():
    for term in ("ghép nối", "được phép", "tên ứng dụng", "thời gian sử dụng", "tên miền"):
        assert term in StartupNotice.DETAILS
    profile = (ROOT/"server/templates/profile_form.html").read_text("utf8")
    assert '<label for="profile-alias">Biệt danh</label>' in profile
    assert 'placeholder="Ví dụ Mây Xanh"' in profile


def test_offline_installer_copy():
    code = (ROOT/"tools/release/Setup.cs").read_text("utf-8-sig")
    assert "OpenGuard Kids Lab" not in code and "Lab administrator" not in code
