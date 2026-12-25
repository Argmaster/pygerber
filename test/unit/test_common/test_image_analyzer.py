from __future__ import annotations

import inspect

import pytest
from PIL import Image

from test.assets.assetlib import ImageAnalyzer


def test_pixel_mismatch_ratio() -> None:
    reference = Image.new("RGB", (10, 10), "black")
    generated = reference.copy()
    generated.putpixel((0, 0), (255, 0, 0))

    analyzer = ImageAnalyzer(reference)
    assert (
        inspect.signature(analyzer.assert_pixels_match)
        .parameters["max_mismatch_ratio"]
        .default
        == 0.0
    )
    analyzer.assert_pixels_match(generated, max_mismatch_ratio=0.01)

    generated.putpixel((1, 0), (255, 0, 0))
    with pytest.raises(AssertionError, match=r"2\.000000%"):
        analyzer.assert_pixels_match(generated, max_mismatch_ratio=0.01)

    analyzer.assert_pixels_match(generated, max_mismatch_ratio=0.02)
