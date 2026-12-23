"""Run authored notebooks from the repository root in isolated kernels."""

from pathlib import Path
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def execute(path: Path, save: bool = False) -> None:
    """Validate every cell. Only an explicit refresh may persist new outputs."""
    print(path.name, flush=True)
    original = nbformat.read(path, as_version=4)
    run = nbformat.from_dict(original)
    NotebookClient(
        run,
        kernel_name="python3",
        timeout=300,
        record_timing=False,
        resources={"metadata": {"path": str(ROOT)}},
    ).execute()
    for source, result in zip(original.cells, run.cells, strict=True):
        assert source.source == result.source
        if source.cell_type == "code":
            assert result.execution_count and not any(
                out.output_type == "error" for out in result.outputs
            )
            source.outputs = result.outputs
            source.execution_count = result.execution_count
    nbformat.validate(original)
    if save:
        nbformat.write(original, path)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args()
    for path in args.files or sorted((ROOT / "notebooks").glob("*.ipynb")):
        execute(path, args.refresh)
