from pygerber.gerber.api import GerberFile, CompositeView

from pygerber.examples import ExamplesEnum, load_example
from pygerber.gerber.api._file_type import FileTypeEnum

gerber_source_code = load_example(ExamplesEnum.UCAMCO_2_11_2)

project = CompositeView(
    [
        GerberFile.from_str(
            load_example(ExamplesEnum.simple_2layer_F_Cu),
            FileTypeEnum.COPPER,
        ),
        GerberFile.from_str(
            load_example(ExamplesEnum.simple_2layer_F_Mask),
            FileTypeEnum.MASK,
        ),
        GerberFile.from_str(
            load_example(ExamplesEnum.simple_2layer_F_Paste),
            FileTypeEnum.PASTE,
        ),
        GerberFile.from_str(
            load_example(ExamplesEnum.simple_2layer_F_Silkscreen),
            FileTypeEnum.SILK,
        ),
    ],
)
image = project.render_with_pillow(dpmm=40)
image.get_image().save("output.png")
