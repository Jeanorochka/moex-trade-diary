from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from itertools import count
from pathlib import Path


@contextmanager
def reserve_paths(stem: Path, *extensions: str) -> Iterator[tuple[Path, ...]]:
    """Reserve one common basename for all files, even across concurrent exports."""
    if not extensions or len(set(extensions)) != len(extensions):
        raise ValueError("Expected distinct file extensions")
    for attempt in count(1):
        suffix = "" if attempt == 1 else f"_{attempt}"
        paths = tuple(Path(f"{stem}{suffix}{ext}") for ext in extensions)
        with ExitStack() as cleanup:
            try:
                for path in paths:
                    path.touch(exist_ok=False)
                    cleanup.callback(path.unlink, missing_ok=True)
            except FileExistsError:
                continue
            yield paths
            cleanup.pop_all()
            return
