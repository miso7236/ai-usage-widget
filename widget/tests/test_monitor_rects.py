import ctypes
import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class _FakeRoot:
    def winfo_screenwidth(self) -> int:
        return 1920

    def winfo_screenheight(self) -> int:
        return 1080


@unittest.skipUnless(sys.platform == "win32", "Windows 전용")
class MonitorRectsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.widget = importlib.import_module("widget")

    def test_returns_monitors_and_primary(self):
        monitors, primary = self.widget.get_monitor_rects(_FakeRoot())
        self.assertTrue(monitors)
        self.assertEqual(len(primary), 4)
        for left, top, right, bottom in monitors:
            self.assertGreater(right, left)
            self.assertGreater(bottom, top)

    def test_repeated_calls_do_not_create_new_ctypes_types(self):
        """호출마다 콜백 타입을 새로 만들면 ctypes 캐시에 쌓여 메모리가 샌다 (#78)."""
        widget = self.widget
        root = _FakeRoot()
        widget.get_monitor_rects(root)
        info_type, proc_type = widget._monitor_types()
        cache = ctypes._win_functype_cache
        size_before = len(cache)
        for _ in range(50):
            widget.get_monitor_rects(root)
        self.assertEqual(len(cache), size_before)
        self.assertIs(widget._monitor_types()[0], info_type)
        self.assertIs(widget._monitor_types()[1], proc_type)


if __name__ == "__main__":
    unittest.main()
