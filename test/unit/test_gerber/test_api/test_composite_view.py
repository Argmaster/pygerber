from __future__ import annotations

import xml.etree.ElementTree as ET
from io import BytesIO

from pygerber.examples import ExamplesEnum, get_example_path
from pygerber.gerber.api import CompositeView, GerberFile
from test.tags import Tag, tag

SVG_NS = "{http://www.w3.org/2000/svg}"
INCH_TO_MM = 25.4


@tag(Tag.SHAPELY, Tag.EXTRAS)
def test_render_with_shapely_layers_and_colors() -> None:
    view = CompositeView(
        GerberFile.from_file(get_example_path(example))
        for example in (
            ExamplesEnum.carte_test_B_Cu,
            ExamplesEnum.carte_test_B_Mask,
            ExamplesEnum.carte_test_B_Silkscreen,
        )
    )

    image = view.render_with_shapely()
    expected_sub_image_count = 3
    assert len(image.get_sub_images()) == expected_sub_image_count

    buffer = BytesIO()
    image.save_svg(buffer)
    root = ET.fromstring(buffer.getvalue())  # noqa: S314

    assert root.tag == f"{SVG_NS}svg"
    fills = [
        path.get("fill") for path in root.iter(f"{SVG_NS}path") if path.get("fill")
    ]
    # Layers are colored according to their file types, so there is more than one.
    assert len(set(fills)) == 3  # noqa: PLR2004


@tag(Tag.SHAPELY, Tag.EXTRAS)
def test_render_with_shapely_converts_inches_to_millimeters() -> None:
    view = CompositeView(
        [GerberFile.from_file(get_example_path(ExamplesEnum.fc_poly_b_cu))]
    )

    buffer = BytesIO()
    view.render_with_shapely().save_svg(buffer)
    root = ET.fromstring(buffer.getvalue())  # noqa: S314

    width = float(root.get("width", "0"))
    assert abs(width - 2.33 * INCH_TO_MM) < 0.1  # noqa: PLR2004
