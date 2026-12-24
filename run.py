"""Rebuild the notebook and its figures without starting a Jupyter server."""
import base64
import os
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path

import nbformat as nb


def main():
    os.chdir(Path(__file__).resolve().parent)
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[name] = "1"

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path = Path("euro_area_core_periphery.ipynb")
    book = nb.read(path, as_version=4)
    scope = {"__name__": "__main__"}
    code = [cell for cell in book.cells if cell.cell_type == "code"]

    def show():
        for number in plt.get_fignums():
            buf = BytesIO()
            plt.figure(number).savefig(buf, format="png", dpi=90, bbox_inches="tight")
            image = base64.b64encode(buf.getvalue()).decode("ascii")
            images.append(nb.v4.new_output("display_data", data={"image/png": image}))
        plt.close("all")

    plt.show = show
    for i, cell in enumerate(code, 1):
        print(f"Running cell {i}/{len(code)}", flush=True)
        images = []
        with redirect_stdout(StringIO()) as output:
            exec(compile(cell.source, f"cell {i}", "exec"), scope)
        cell.execution_count = i
        cell.outputs = []
        if output.getvalue():
            cell.outputs.append(nb.v4.new_output("stream", name="stdout", text=output.getvalue()))
        cell.outputs.extend(images)

    nb.validate(book)
    nb.write(book, path)
    print(f"Finished {path.name}")


if __name__ == "__main__":
    main()
