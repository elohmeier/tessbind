from __future__ import annotations

from pathlib import Path

import pytest

import tessbind._core as m
from tessbind.manager import TessbindManager, TessbindManagerClosedError
from tessbind.utils import get_tessdata_prefix


def test_api_version():
    assert m.api_version().startswith("5.")


def test_lowlevel_ocr():
    sample_file = Path(__file__).parent / "hello.png"

    tessdata = get_tessdata_prefix()

    tb = m.TessBaseAPI(tessdata, "eng")

    tb.set_image_from_bytes(sample_file.read_bytes())

    res = tb.recognize()
    assert res == 0

    s = tb.utf8_text
    assert s == "Hello, World!\n"

    confidences = tb.all_word_confidences
    assert confidences
    assert all(80 <= c <= 100 for c in confidences)

    tb.end()


@pytest.mark.parametrize("filename", ["hello.png", "hello.jpg", "hello.tif"])
def test_manager_roundtrip(filename: str):
    sample_file = Path(__file__).parent / filename

    with TessbindManager() as tm:
        text, confidences = tm.ocr_image_bytes(sample_file.read_bytes())

    assert text == "Hello, World!\n"
    assert confidences
    assert all(80 <= c <= 100 for c in confidences)


def test_manager_page_seg_mode():
    sample_file = Path(__file__).parent / "hello.png"

    with TessbindManager(page_seg_mode=m.PageSegMode.SINGLE_LINE) as tm:
        assert tm.page_seg_mode == m.PageSegMode.SINGLE_LINE
        tm.page_seg_mode = m.PageSegMode.SINGLE_BLOCK
        assert tm.page_seg_mode == m.PageSegMode.SINGLE_BLOCK
        text, confidences = tm.ocr_image_bytes(sample_file.read_bytes())

    assert text == "Hello, World!\n"
    assert confidences


def test_manager_after_close():
    tm = TessbindManager()
    tm.close()

    with pytest.raises(TessbindManagerClosedError):
        tm.ocr_image_bytes(b"invalid")

    with pytest.raises(TessbindManagerClosedError):
        _ = tm.page_seg_mode

    with pytest.raises(TessbindManagerClosedError):
        tm.page_seg_mode = m.PageSegMode.AUTO

    with pytest.raises(TessbindManagerClosedError), tm:
        pass


def test_get_tessdata_prefix_env(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("TESSDATA_PREFIX", "/custom/tessdata")
    assert get_tessdata_prefix() == "/custom/tessdata"


@pytest.mark.slow
def test_many_calls():
    sample_file = Path(__file__).parent / "hello.png"

    tessdata = get_tessdata_prefix()

    tb = m.TessBaseAPI(tessdata, "eng")

    for _ in range(1000):
        tb.set_image_from_bytes(sample_file.read_bytes())

        res = tb.recognize()
        assert res == 0

        s = tb.utf8_text
        assert s == "Hello, World!\n"

        confidences = tb.all_word_confidences
        assert confidences
        assert all(0 <= c <= 100 for c in confidences)

    tb.end()
