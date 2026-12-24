from __future__ import annotations

import re
from enum import Enum, unique
from typing import Any, Dict, Optional, Union

from pygerber.vm.types.style import Style


@unique
class FileTypeEnum(Enum):
    """Enumeration of possible Gerber file types."""

    COPPER = "COPPER"
    """Copper layer."""

    MASK = "MASK"
    """Mask layer."""

    PASTE = "PASTE"
    """Paste layer."""

    SILK = "SILK"
    """Silk layer."""

    EDGE = "EDGE"
    """Edge layer."""

    PLATED = "PLATED"
    """Plated layer."""

    NON_PLATED = "NONPLATED"
    """Non-plated layer."""

    PROFILE = "PROFILE"
    """Profile layer."""

    SOLDERMASK = "SOLDERMASK"
    """Solder mask layer."""

    LEGEND = "LEGEND"
    """Legend layer."""

    COMPONENT = "COMPONENT"
    """Component layer."""

    GLUE = "GLUE"
    """Glue layer."""

    CARBONMASK = "CARBONMASK"
    """Carbon mask layer."""

    GOLDMASK = "GOLDMASK"
    """Gold mask layer."""

    HEATSINKMASK = "HEATSINKMASK"
    """Heat sink mask layer."""

    PEELABLEMASK = "PEELABLEMASK"
    """Peelable mask layer."""

    SILVERMASK = "SILVERMASK"
    """Silver mask layer."""

    TINMASK = "TINMASK"
    """Tin mask layer."""

    DEPTHROUT = "DEPTHROUT"
    """Depth out layer."""

    VCUT = "VCUT"
    """V cut layer."""

    VIAFILL = "VIAFILL"
    """Via fill layer."""

    PADS = "PADS"
    """Pads layer."""

    DRILLMAP = "DRILLMAP"
    """Drillmap layer"""

    FABRICATIONDRAWING = "FABRICATIONDRAWING"
    """FabricationDrawing layer"""

    VCUTMAP = "VCUTMAP"
    """Vcutmap layer"""

    ASSEMBLYDRAWING = "ASSEMBLYDRAWING"
    """AssemblyDrawing layer"""

    ARRAYDRAWING = "ARRAYDRAWING"
    """ArrayDrawing layer"""

    OTHERDRAWING = "OTHERDRAWING"
    """OtherDrawing layer"""

    OTHER = "OTHER"
    """Other layer."""

    UNDEFINED = "UNDEFINED"
    """Unrecognized layer sentinel."""

    INFER_FROM_EXTENSION = "INFER_FROM_EXTENSION"
    """Represents request to identify layer type from file extension."""

    INFER_FROM_ATTRIBUTES = "INFER_FROM_ATTRIBUTES"
    """Represents request to identify layer type from file attributes."""

    INFER = "INFER"
    """Represents request to identify layer type from file extension or attributes."""

    @classmethod
    def _missing_(cls, value: object) -> Any:
        if value == "SOLDERPASTE":
            return cls.PASTE

        return cls.UNDEFINED

    @classmethod
    def infer_from_attributes(cls, file_function: Optional[str] = None) -> FileTypeEnum:
        """Infer file type from file extension."""
        if file_function is None:
            return cls.UNDEFINED

        function, *_ = file_function.split(",")
        function = function.upper()

        try:
            return FileTypeEnum(function)
        except (ValueError, TypeError, KeyError):
            return cls.UNDEFINED

    @classmethod
    def infer_from_extension(cls, extension: str) -> FileTypeEnum:
        if re.match(r"\.g[0-9]+", extension):
            return FileTypeEnum.COPPER

        if re.match(r"\.gp[0-9]+", extension):
            return FileTypeEnum.COPPER

        if re.match(r"\.gm[0-9]+", extension):
            return FileTypeEnum.COPPER

        return GERBER_EXTENSION_TO_FILE_TYPE_MAPPING.get(
            extension.lower(), FileTypeEnum.UNDEFINED
        )


class CustomFileType:
    def __init__(self, name: str) -> None:
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    @property
    def value(self) -> str:
        return self._name

    def __eq__(self, value: object) -> bool:
        return isinstance(value, self.__class__) and self._name == value._name

    def __hash__(self) -> int:
        return hash((type(self), self._name))


GERBER_EXTENSION_TO_FILE_TYPE_MAPPING: Dict[str, FileTypeEnum] = {
    ".grb": FileTypeEnum.INFER_FROM_ATTRIBUTES,
    ".gbr": FileTypeEnum.INFER_FROM_ATTRIBUTES,
    ".gto": FileTypeEnum.SILK,
    ".gbo": FileTypeEnum.SILK,
    ".gpt": FileTypeEnum.PADS,
    ".gpb": FileTypeEnum.PADS,
    ".gts": FileTypeEnum.SOLDERMASK,
    ".gbs": FileTypeEnum.SOLDERMASK,
    ".gtl": FileTypeEnum.COPPER,
    ".gbl": FileTypeEnum.COPPER,
    ".gtp": FileTypeEnum.PASTE,
    ".gbp": FileTypeEnum.PASTE,
}

COLOR_MAP_T = Dict[Union[FileTypeEnum, CustomFileType], Style]
