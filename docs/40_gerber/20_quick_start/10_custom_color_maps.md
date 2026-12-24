# 🧁 Custom color maps

## Introduction

In PyGerber Gerber API (`pygerber.gerber.api` module) term color maps refers to
dictionaries used to convert type of layer (specified manually or determined
automatically) to style determining colors which should be used for rendering of that
layer.

Layer (file) type is expressed as `FileTypeEnum` value while style is expressed as
`Style` instance. Both classes are defined in `pygerber.gerber.api` module.

There are two predefined color maps in `pygerber.gerber.api`: `DEFAULT_COLOR_MAP` and
`DEFAULT_ALPHA_COLOR_MAP`. By default second one is used in `GerberFile` class during
style selection.

To create custom color map you need to create dictionary with keys being `FileTypeEnum`
values and values being `Style` instances. Then to change color map used by `GerberFile`
you can pass it as the `color_map` keyword argument to `from_str()`, `from_file()` or
`from_buffer()`, or call `set_color_map()` on an existing instance.

Style selection differs by rendering backend. Shapely rendering uses the color map when
no `style` is passed to `render_with_shapely()`. Pillow rendering uses the instance's
`default_style` first; it defaults to `Style.presets.DEBUG_1_ALPHA` and takes precedence
over `render_with_pillow(style=...)`. To use the map or the per-render `style` with
Pillow, create the `GerberFile` with `default_style=None`. The `pygerber gerber` command
line tools do that, so they select colors by file type unless `-s/--style` is given.
`CompositeView.render_with_shapely()` uses the color map of each file, the same way.

## Single file example

{{ include_code("test/examples/gerberx3/api/_90_custom_color_map.example.py", "docspygerberlexer", title="custom_color_map.py", linenums="1") }}

## Multi file example

The reason for using dictionaries instead of just a parameter for render function is
that color map approach scales well for rendering multiple files from a project at once.
In such case colors will be automatically determined based on file types which can be
easily inferred from either file extension or file attributes.

See an example below:

{{ include_code("test/examples/gerberx3/api/_91_custom_color_map_project.example.py", "docspygerberlexer", title="custom_color_map_multi_file.py", linenums="1") }}

## Partial override

It might be tricky to guess all file types when rendering multiple files, especially if
we want to change colors only for single file type. In such case we can just copy
default color map which covers all file types and then override only colors for specific
file type.

{{ include_code("test/examples/gerberx3/api/_92_custom_color_map_partial_override.example.py", "docspygerberlexer", title="custom_color_map_multi_file.py", linenums="1") }}
