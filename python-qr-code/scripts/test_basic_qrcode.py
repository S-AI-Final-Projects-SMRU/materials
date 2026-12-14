"""Independent tests for python-qr-code/scripts/basic_qrcode.py.

Source-line preconditions (python-qr-code/scripts/basic_qrcode.py):
- Line 1 (post-docstring line 19): ``import segno``
- Line 3 (post-docstring line 21): ``qrcode = segno.make_qr("Hello, World")``
- Line 4 (post-docstring line 22): ``qrcode.save("basic_qrcode.png")``
"""

from __future__ import annotations

import ast
import doctest
import io
import os
import runpy
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import segno

SCRIPT_PATH = Path(__file__).resolve().with_name("basic_qrcode.py")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _read_png_dimensions(data: bytes) -> tuple[int, int]:
    """Parse PNG signature and IHDR width/height using stdlib struct."""
    if not data.startswith(PNG_SIGNATURE):
        raise AssertionError("Invalid PNG signature")
    if data[12:16] != b"IHDR":
        raise AssertionError("Missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


class TestBasicQRCode(unittest.TestCase):
    """Verify basic_qrcode.py execution, QR properties, PNG output, and doctests."""

    def test_script_execution_and_call_order(self) -> None:
        """Execute basic_qrcode.py via runpy and verify make_qr -> save order and PNG."""
        calls: list[tuple[str, object]] = []
        orig_make_qr = segno.make_qr
        orig_save = segno.QRCode.save

        def spy_make_qr(
            content: str, *args: object, **kwargs: object
        ) -> segno.QRCode:
            calls.append(("make_qr", content))
            return orig_make_qr(content, *args, **kwargs)

        def spy_save(
            self_qr: segno.QRCode, out: object, *args: object, **kwargs: object
        ) -> None:
            calls.append(("save", out))
            return orig_save(self_qr, out, *args, **kwargs)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            orig_cwd = os.getcwd()
            try:
                os.chdir(tmp_path)
                with (
                    patch.object(segno, "make_qr", side_effect=spy_make_qr),
                    patch.object(segno.QRCode, "save", spy_save),
                ):
                    ns = runpy.run_path(str(SCRIPT_PATH), run_name="__main__")
            finally:
                os.chdir(orig_cwd)

            self.assertEqual(
                calls,
                [("make_qr", "Hello, World"), ("save", "basic_qrcode.png")],
            )
            self.assertIn("qrcode", ns)
            out_file = tmp_path / "basic_qrcode.png"
            self.assertTrue(out_file.is_file())
            self.assertEqual(
                [p.name for p in tmp_path.iterdir()], ["basic_qrcode.png"]
            )
            self.assertEqual(
                _read_png_dimensions(out_file.read_bytes()), (29, 29)
            )

    def test_smallest_and_ordinary_qr_properties(self) -> None:
        """Verify Version 1 (21x21 matrix, 29x29 PNG at scale 1) for '' and 'Hello, World'."""
        for content in ("", "Hello, World"):
            with self.subTest(content=content):
                qr = segno.make_qr(content)
                self.assertEqual(qr.version, 1)
                self.assertEqual(qr.symbol_size(scale=1), (29, 29))
                self.assertEqual(len(qr.matrix), 21)
                self.assertEqual(len(qr.matrix[0]), 21)

                buf = io.BytesIO()
                qr.save(buf, kind="png", scale=1)
                self.assertEqual(
                    _read_png_dimensions(buf.getvalue()), (29, 29)
                )

    def test_docstring_doctests(self) -> None:
        """Execute actual module docstring doctests from basic_qrcode.py."""
        source = SCRIPT_PATH.read_text(encoding="utf-8")
        module_ast = ast.parse(source)
        docstring = ast.get_docstring(module_ast, clean=False)
        self.assertIsNotNone(
            docstring, "basic_qrcode.py must have a module docstring"
        )

        finder = doctest.DocTestFinder()
        tests = finder.find(docstring, name="basic_qrcode")
        runner = doctest.DocTestRunner(verbose=False)
        buf = io.StringIO()
        attempted = 0
        failed = 0

        with tempfile.TemporaryDirectory() as tmp:
            orig_cwd = os.getcwd()
            try:
                os.chdir(tmp)
                for dt in tests:
                    res = runner.run(dt, out=buf.write)
                    attempted += res.attempted
                    failed += res.failed
            finally:
                os.chdir(orig_cwd)

        self.assertGreater(
            attempted, 0, "Expected at least one doctest example"
        )
        self.assertEqual(failed, 0, f"Doctest failures:\n{buf.getvalue()}")


if __name__ == "__main__":
    unittest.main()
