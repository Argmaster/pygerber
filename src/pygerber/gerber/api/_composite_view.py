from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, BinaryIO, Iterable, Sequence

from PIL import Image

from pygerber.gerber.api._file_type import COLOR_MAP_T
from pygerber.gerber.api._gerber_file import (
    GerberFile,
    PillowImage,
    ShapelyImage,
    _PillowSaveMixin,
)

if TYPE_CHECKING:
    from typing_extensions import Self


class CompositeImage:
    """Image composed of multiple sub-images."""


class CompositeShapelyImage(CompositeImage):
    """Vector image composed of multiple sub-images, rendered with Shapely."""

    def __init__(self, sub_images: list[ShapelyImage]) -> None:
        self._sub_images = sub_images

    def get_sub_images(self) -> Sequence[ShapelyImage]:
        """Get sequence containing sub-images."""
        return self._sub_images

    def save(self, destination: str | Path | BinaryIO) -> None:
        """Write composed image as SVG to location or buffer.

        Parameters
        ----------
        destination : str | Path | BinaryIO
            `str` and `Path` objects are interpreted as file paths and opened with
            truncation. `BinaryIO`-like (files, BytesIO) objects are written to
            directly.

        """
        self.save_svg(destination)

    def save_svg(self, destination: str | Path | BinaryIO) -> None:
        """Write composed image as SVG to location or buffer.

        Sub-images are drawn from first to last, each with style of its own, in
        millimeters regardless of units used by source files.

        Parameters
        ----------
        destination : str | Path | BinaryIO
            `str` and `Path` objects are interpreted as file paths and opened with
            truncation. `BinaryIO`-like (files, BytesIO) objects are written to
            directly.

        """
        data = self._to_svg().encode("utf-8")

        if isinstance(destination, (str, Path)):
            Path(destination).write_bytes(data)
        else:
            destination.write(data)

    def _to_svg(self) -> str:
        layers = [
            (image.get_shape_mm(), image.get_style()) for image in self._sub_images
        ]
        layers = [(shape, style) for shape, style in layers if not shape.is_empty]

        header = (
            '<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:xlink="http://www.w3.org/1999/xlink" '
        )
        if not layers:
            return f"{header}/>"

        bounds = [shape.bounds for shape, _ in layers]
        xmin = min(b[0] for b in bounds)
        ymin = min(b[1] for b in bounds)
        xmax = max(b[2] for b in bounds)
        ymax = max(b[3] for b in bounds)
        dx = xmax - xmin
        dy = ymax - ymin

        groups = "".join(
            shape.svg(scale_factor=0.0, fill_color=style.foreground.to_hex())
            for shape, style in layers
        ).replace('stroke="#555555"', 'stroke="#00000000"')

        return (
            f'{header}width="{dx}" height="{dy}" viewBox="{xmin} {ymin} {dx} {dy}" '
            'preserveAspectRatio="xMidYMid meet" >'
            f'<g transform="matrix(1,0,0,-1,0,{ymax + ymin})">{groups}</g></svg>'
        )


class CompositePillowImage(CompositeImage, _PillowSaveMixin):
    """Image composed of multiple sub-images."""

    def __init__(self, sub_images: list[PillowImage], image: Image.Image) -> None:
        self._sub_images = sub_images
        self._image = image

    def get_sub_images(self) -> Sequence[PillowImage]:
        """Get sequence containing sub-images."""
        return self._sub_images

    def get_image(self) -> Image.Image:
        """Get image composed out of sub-images."""
        return self._image


class CompositeView:
    """View composed of multiple Gerber files.

    Composite view is a generalized concept of a top / bottom / inner layer view
    extracted from a Gerber project. Usually it does not make sense to render all
    layers at once, as bottom layers will be simply covered by top layers.

    This object can be used to render selected Gerber files to single image.
    It automatically performs alignment and merging of files.
    Files should be ordered bottom up, topmost layer last, like if adding one layer on
    top of previous.
    """

    def __init__(self, files: Iterable[GerberFile]) -> None:
        self._files = tuple(files)

    def set_color_map(self, color_map: COLOR_MAP_T) -> Self:
        """Set color map for all files.

        Color map can be changed at any time before calling one of `render_*` functions.
        Color map will not take effect for any files that have dedicated
        `default_style` set (applies to Pillow rendering only).
        """
        for file in self._files:
            file.set_color_map(color_map)
        return self

    @property
    def files(self) -> tuple[GerberFile, ...]:
        """Get sequence of Gerber files."""
        return self._files

    def render_with_pillow(
        self,
        dpmm: int = 20,
    ) -> CompositePillowImage:
        """Render project to raster image using Pillow."""
        sub_images: list[PillowImage] = [
            file.render_with_pillow(dpmm=dpmm) for file in self.files
        ]

        max_x_image = max(sub_images, key=lambda x: x.get_image_space().max_x)
        max_y_image = max(sub_images, key=lambda x: x.get_image_space().max_y)
        min_x_image = min(sub_images, key=lambda x: x.get_image_space().min_x)
        min_y_image = min(sub_images, key=lambda x: x.get_image_space().min_y)

        width_pixels = (
            max_x_image.get_image_space().max_x_pixels
            - min_x_image.get_image_space().min_x_pixels
        )
        height_pixels = (
            max_y_image.get_image_space().max_y_pixels
            - min_y_image.get_image_space().min_y_pixels
        )

        image = Image.new("RGBA", (width_pixels, height_pixels))

        for sub_image in sub_images:
            image.paste(
                sub_image.get_image(),
                (
                    abs(
                        min_x_image.get_image_space().min_x_pixels
                        - sub_image.get_image_space().min_x_pixels
                    ),
                    abs(
                        max_y_image.get_image_space().max_y_pixels
                        - sub_image.get_image_space().max_y_pixels
                    ),
                ),
                mask=sub_image.get_image().getchannel("A"),
            )

        return CompositePillowImage(sub_images, image)

    def render_with_shapely(self) -> CompositeShapelyImage:
        """Render project to vector image using Shapely.

        Resulting image can be saved as SVG. Files are drawn from first to last, each
        with color selected by its file type or color map, like in
        `render_with_pillow`. Requires `shapely` extras to be installed.
        """
        return CompositeShapelyImage(
            [file.render_with_shapely() for file in self.files]
        )

    def __str__(self) -> str:
        return f"{self.__class__.__qualname__}({self.files})"

    def __len__(self) -> int:
        return len(self.files)
