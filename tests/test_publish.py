import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("publisher", "publish.py")
publisher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publisher)


class PublicationFilesTest(unittest.TestCase):
    def test_only_runtime_files_are_selected_and_cache_is_last(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in publisher.APP_FILES:
                (root / name).write_text("app")
            for name in [".env", "publish.py", "README.md", "image.png", "report.txt"]:
                (root / name).write_text("excluded")
            (root / "tests").mkdir()
            (root / "tests" / "test.js").write_text("excluded")
            selected = [path.name for path in publisher.publication_files(root)]
            self.assertEqual(set(selected), {
                "favicon.svg", "icon-192.png", "icon-512.png", "manifest.webmanifest",
                "sudoku.css", "sudoku.js", "index.html", "service-worker.js",
            })
            self.assertEqual(selected[-2:], ["index.html", "service-worker.js"])

    def test_missing_app_file_stops_publication(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                publisher.publication_files(Path(directory))


if __name__ == "__main__":
    unittest.main()
