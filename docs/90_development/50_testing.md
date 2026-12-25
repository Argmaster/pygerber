# Testing

PyGerber uses pytest. The main test groups are:

- `test/unit/`: tests of individual functionality.
- `test/e2e/`: end-to-end tests of complete workflows.
- `test/examples/`: executable examples, including examples used in the documentation.

Run the commands below from the repository root. See
[Environment setup](./10_env_setup.md) for installing Python and uv.

## Install test dependencies

The `dev` dependency group, which contains pytest and the test plugins, is installed by
default by `uv sync`. For the complete test suite, including optional features and SVG
image tests, run:

```bash
uv sync --group=image_analysis --all-extras
```

The `image_analysis` group provides the SVG rasterization dependencies `svglib` and
`reportlab[pycairo]`; `--all-extras` installs optional project features such as Shapely
and the language server. On Ubuntu, CI also installs Cairo's development package with
`sudo apt-get install libcairo2-dev`.

To test without optional project extras, synchronize without `--all-extras`:

```bash
uv sync --group=image_analysis
```

`uv sync` removes packages not included in the selected groups and extras by default.
Re-run the full-suite sync command before returning to tests that need optional extras.
For type checks, add `--group=style` to the full-suite sync command; style checks also
require `--group=docs`.

## Run tests

After installing the appropriate dependencies, run pytest through uv:

```bash
uv run pytest test/           # all tests
uv run pytest test/unit/      # unit tests
uv run pytest test/e2e/       # end-to-end tests
uv run pytest test/examples/  # examples
```

Select one test with its node ID, or use `-k` to select by name:

```bash
uv run pytest test/unit/test_console/test_gerber.py::test_gerber_merge_convert_png
uv run pytest test/unit/ -k merge_convert
```

In the no-extras environment, exclude tests marked as requiring extras:

```bash
uv run pytest test/ --exclude-tags=extras
```

The repository also defines Poe tasks matching CI. For example, `uv run poe test-unit`,
`uv run poe test-e2e`, and `uv run poe test-all` run pytest in parallel with coverage;
`uv run poe test-no-extras` adds the exclusion above. Their corresponding
`prepare-test-*` tasks install dependencies. `uv run poe test-type` runs mypy after
`uv run poe prepare-test-type`; `uv run poe test-style` runs pre-commit after
`uv run poe prepare-test-style`. See `pyproject.toml` for the exact commands.

## Reference images

Reference assets used by the console and e2e tests are declared in
`test/assets/reference/` and `test/assets/gerberx3/`, respectively. These declarations
point to files in the
[pygerber_reference_assets](https://github.com/PyGerber/pygerber_reference_assets)
repository through the shared `REFERENCE_REPOSITORY` object, for example:

```python
CONVERT_PNG_REFERENCE_IMAGE = ImageAsset[GitFile].new(
    REFERENCE_REPOSITORY.file("reference/pygerber/console/convert_png.png"),
    ImageFormat.PNG,
)
```

**Where they come from.** When the reference module is imported, `REFERENCE_REPOSITORY`
shallow-clones the `main` branch into `.pytest_cache/<hash>` in the current working
directory (the hash is derived from the repository URL and branch). On subsequent
initialization, it fetches and **hard-resets** the clone to `origin/main`. Network
access is therefore needed for both cloning and fetching. A reset discards tracked local
edits and can remove unpublished local commits from the checked-out branch.

**How to regenerate them.** References are produced by the tests themselves, from the
output of the current code:

1. Make sure the change which alters the output is intended. Compare old and new images
   first, e.g. with `--show-images` (see [Image comparison](#image-comparison)).
2. Run the affected test (or tests) with `--regenerate`. Tests supporting it take the
   `is_regeneration_enabled` fixture and, instead of comparing, write the fresh output
   over the reference file in the local clone:

   ```bash
   uv run pytest test/unit/test_console/test_gerber.py::test_gerber_merge_convert_png --regenerate
   ```

3. Add `--auto-commit-regenerated` to also commit the changed file and push it to
   `origin/main` of the reference repository (requires push access, so only maintainers
   can do it). Without that flag, inspect, commit and push changes from
   `.pytest_cache/<hash>` before another test run resets the clone. The automatic push
   logs errors if it fails; check that it succeeded before running the test again.
4. Run the tests again without `--regenerate` to confirm they pass against the new
   references.

!!! warning

    Select only the tests you intend to update and run regeneration without parallel
    workers. Review changes before publishing them: regeneration replaces references
    with the current output, including any unintended regressions.

## Image comparison

Generated images are compared with reference images pixel by pixel, using
`ImageAnalyzer.assert_pixels_match` from `test/assets/assetlib.py`. Images have to have
the same size and are converted to RGBA. The helper requires an exact match by default;
image tests pass a `max_mismatch_ratio` of at least 0.01 (1%). Tests can also specify a
`tolerance` (maximum difference of a single channel). `max_mismatch_ratio` is the
maximum fraction of pixels allowed to exceed that tolerance. The failure message reports
the actual mismatch ratio and largest difference. Image output can vary with rendering
and codec versions, so check differences before changing thresholds or regenerating
references.

When an image test fails, it may be hard to tell what changed from the assertion alone.
Following flags open images of **failed** tests in the system image viewer:

| Flag                   | Opens                                     |
| ---------------------- | ----------------------------------------- |
| `--show-images`        | generated, reference and difference image |
| `--img-show-generated` | generated image only                      |
| `--img-show-reference` | reference image only                      |
| `--img-show-diff`      | difference image only                     |

```bash
uv run pytest test/unit/test_console/test_gerber.py::test_gerber_merge_convert_png --img-show-diff
```
