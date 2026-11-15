from pathlib import Path
import tempfile
import unittest

from PIL import Image

from scripts.validate_poster import validate


class PosterValidatorTests(unittest.TestCase):
    def test_accepts_expected_png(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "poster.png"
            Image.new("RGB", (1080, 1920), "white").save(path)
            self.assertEqual(validate(path, 1080, 1920, 5 * 1024 * 1024), (1080, 1920))

    def test_rejects_filename_format_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "poster.png"
            Image.new("RGB", (1080, 1920), "white").save(path, format="JPEG")
            with self.assertRaisesRegex(ValueError, "match the filename"):
                validate(path, 1080, 1920, 5 * 1024 * 1024)

    def test_rejects_wrong_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "poster.png"
            Image.new("RGB", (800, 1200), "white").save(path)
            with self.assertRaisesRegex(ValueError, "exactly"):
                validate(path, 1080, 1920, 5 * 1024 * 1024)

    def test_rejects_unsupported_format(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "poster.gif"
            Image.new("RGB", (1080, 1920), "white").save(path)
            with self.assertRaisesRegex(ValueError, "PNG, JPEG, or WebP"):
                validate(path, 1080, 1920, 5 * 1024 * 1024)

    def test_rejects_oversized_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "poster.png"
            Image.new("RGB", (1080, 1920), "white").save(path)
            with self.assertRaisesRegex(ValueError, "smaller than"):
                validate(path, 1080, 1920, 1)


if __name__ == "__main__":
    unittest.main()
