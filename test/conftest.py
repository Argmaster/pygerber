"""Global test configuration."""

from __future__ import annotations

import datetime
import json
import logging
import logging.handlers
import os
from contextlib import contextmanager, suppress
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Generator

import pytest
import tzlocal

from test.assets import assetlib
from test.tags import Tag

THIS_FILE = Path(__file__)
THIS_FILE_DIRECTORY = THIS_FILE.parent
TEST_DIRECTORY = THIS_FILE_DIRECTORY
ASSETS_DIRECTORY = TEST_DIRECTORY / "assets"


@contextmanager
def cd_to_tempdir() -> Generator[Path, None, None]:
    original_cwd = Path.cwd().as_posix()
    tempdir = TemporaryDirectory()
    os.chdir(tempdir.name)
    try:
        yield Path(tempdir.name)
    finally:
        os.chdir(original_cwd)
        with suppress(
            FileNotFoundError, NotADirectoryError, FileExistsError, PermissionError
        ):
            tempdir.cleanup()


class AssetLoader:
    """Loader class for simplified asset loading from files."""

    asset_cache: dict[str, bytes]

    def __init__(self, assets_directory: Path) -> None:
        """Initialize asset loader."""
        self.assets_directory = assets_directory
        self.asset_cache = {}

    def load_asset(self, src: str) -> bytes:
        """Load asset from location in assets directory."""
        asset = self.asset_cache.get(src)
        if asset is None:
            asset = self._load_asset(src)

        return asset

    def load_asset_overrides(self, src: str) -> dict[str, Any]:
        src = f"{src}.overrides"
        asset = self.asset_cache.get(src)
        if asset is None:
            try:
                asset = self._load_asset(src)
            except FileNotFoundError:
                asset = b"{}"

        config = json.loads(asset)
        assert isinstance(config, dict)
        return config

    def _load_asset(self, src: str) -> bytes:
        return (self.assets_directory / src).read_bytes()


GLOBAL_ASSET_LOADER = AssetLoader(ASSETS_DIRECTORY)


@pytest.fixture
def asset_loader() -> AssetLoader:
    """Acquire global asset loader."""
    return GLOBAL_ASSET_LOADER


def pytest_configure(config: pytest.Config) -> None:
    # register your new marker to avoid warnings
    config.addinivalue_line("markers", "tag: Add content tags to test.")


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--exclude-tags", action="append", help="Excelude tests with these tags."
    )
    parser.addoption(
        "--regenerate",
        action="store_true",
        default=False,
        help="Regenerate test assets.",
    )
    parser.addoption(
        "--auto-commit-regenerated",
        action="store_true",
        default=False,
        help="Automatically commit regenerated assets to upstream repositories.",
    )
    parser.addoption(
        "--show-images",
        action="store_true",
        default=False,
        help="Open generated, reference and difference images of failed image tests.",
    )
    parser.addoption(
        "--img-show-generated",
        action="store_true",
        default=False,
        help="Open generated images of failed image tests.",
    )
    parser.addoption(
        "--img-show-reference",
        action="store_true",
        default=False,
        help="Open reference images of failed image tests.",
    )
    parser.addoption(
        "--img-show-diff",
        action="store_true",
        default=False,
        help="Open difference images of failed image tests.",
    )


@pytest.fixture(autouse=True)
def _clear_image_comparisons() -> None:
    assetlib.IMAGE_COMPARISONS.clear()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> Any:
    outcome = yield
    report = outcome.get_result()
    if call.when != "call" or report.passed or not assetlib.IMAGE_COMPARISONS:
        return

    config = item.config
    show_all = bool(config.getoption("--show-images"))
    show_generated = show_all or bool(config.getoption("--img-show-generated"))
    show_reference = show_all or bool(config.getoption("--img-show-reference"))
    show_diff = show_all or bool(config.getoption("--img-show-diff"))
    if not (show_generated or show_reference or show_diff):
        return

    seen: set[tuple[int, int]] = set()
    for reference, generated in assetlib.IMAGE_COMPARISONS:
        if (id(reference), id(generated)) in seen:
            continue
        seen.add((id(reference), id(generated)))
        index = len(seen) - 1

        if show_generated:
            generated.show(title=f"{item.name} [{index}] generated")
        if show_reference:
            reference.show(title=f"{item.name} [{index}] reference")
        if show_diff:
            diff = assetlib.make_difference_image(reference, generated)
            diff.show(title=f"{item.name} [{index}] difference")


@pytest.fixture
def is_regeneration_enabled(pytestconfig: pytest.Config) -> bool:
    return bool(pytestconfig.getoption("--regenerate"))


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    assetlib.AUTO_COMMIT_CHANGES = bool(config.getoption("--auto-commit-regenerated"))

    exclude_tags = config.getoption("--exclude-tags")
    assert exclude_tags is None or isinstance(exclude_tags, list), type(exclude_tags)

    if not exclude_tags:
        logger.debug("No tags excluded")
        return

    exclude_tags = [Tag(t) for t in exclude_tags]
    logger.debug("Excluded tags: %s", exclude_tags)

    new_items = []
    for item in items:
        mark = item.get_closest_marker("tag")
        if mark and any(a in exclude_tags for a in mark.args):
            logger.debug("Excluding test %s", item.name)
            continue

        logger.debug("Keeping test %s", item.name)
        new_items.append(item)

    items[:] = new_items


logger = logging.getLogger()
logger.setLevel(logging.DEBUG)

start_time = datetime.datetime.now(tz=tzlocal.get_localzone())
log_file_path = Path.cwd() / "log" / "test" / "pygerber_pytest.log"
log_file_path.parent.mkdir(0o777, parents=True, exist_ok=True)
file_handler = logging.handlers.RotatingFileHandler(
    log_file_path.as_posix(),
    encoding="utf-8",
    backupCount=16,
    maxBytes=16 * 1024**2,  # Max 16 MB
)
file_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter(
    fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


logging.debug("Configured logger at %s", start_time.isoformat())
