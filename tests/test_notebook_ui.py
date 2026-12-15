import contextlib
import datetime
import io
import unittest
from pathlib import Path

import ipywidgets as widgets
import nbformat
from IPython.core.interactiveshell import InteractiveShell


ROOT = Path(__file__).resolve().parents[1]


class NotebookUploadTests(unittest.TestCase):
    def test_map_defaults_uploads_and_continue(self):
        notebook = nbformat.read(ROOT / "notebooks/obsidian-geochem.ipynb", as_version=4)
        shell = InteractiveShell.instance()
        seen = []

        with contextlib.redirect_stdout(io.StringIO()):
            for cell in notebook.cells:
                if cell.cell_type == "code":
                    code = shell.input_transformer_manager.transform_cell(cell.source)
                    exec(compile(code, "<notebook>", "exec"), shell.user_ns)
                    shell.user_ns["display"] = lambda *objects, **kwargs: seen.extend(objects)

        ns = shell.user_ns
        fig = ns["state"].map_fig
        self.assertEqual(ns["tabs"].get_title(0), "1. Source data and map")
        self.assertTrue(all(trace.type == "scattergeo" for trace in fig.data))
        self.assertEqual(list(fig.layout.geo.lonaxis.range), [-78, -65])
        self.assertEqual(list(fig.layout.geo.lataxis.range), [-26, -12])
        self.assertEqual(
            sum(len(trace.selectedpoints or ()) for trace in fig.data),
            len(ns["_raw"].srcs_locs),
        )

        options = next(obj for obj in seen if isinstance(obj, widgets.Accordion))
        self.assertIsNone(options.selected_index)
        loaders = options.children[0].children

        def upload_table(index, content, filename):
            upload, button = loaders[index].children[1].children
            upload.value = ({
                "name": filename,
                "type": "text/csv",
                "size": len(content),
                "last_modified": datetime.datetime.now(datetime.timezone.utc),
                "content": memoryview(content),
            },)
            with contextlib.redirect_stdout(io.StringIO()):
                button.click()

        fig.data[0].selectedpoints = [0]
        fig.data[1].selectedpoints = []
        selected = ns["_selected_map_groups"]()
        source = (ROOT / "data/sora-sora_region_source_XRF.csv").read_bytes()
        upload_table(0, source.replace(b"ARF-1053", b"TEST-1053"), "source.csv")
        self.assertEqual(ns["_selected_map_groups"](), selected)
        self.assertIn("TEST-1053", ns["_raw"].srcs["Sample"].values)

        artifact = (ROOT / "data/sora-sora_region_artifact_XRF.csv").read_bytes()
        upload_table(2, artifact.replace(b"ARF-13", b"TEST-13"), "artifact.csv")
        self.assertIn("TEST-13", ns["state"].study["Sample"].values)

        locations = b"Source,Group,Latitude,Longitude\nSora Sora,SS-BOL,-18.1942,-68.2459\n"
        upload_table(1, locations, "locations.csv")
        fig = ns["state"].map_fig
        self.assertEqual(fig.layout.geo.fitbounds, "locations")
        self.assertEqual(list(fig.data[0].text), ["Sora Sora"])
        self.assertEqual(sum(len(trace.selectedpoints or ()) for trace in fig.data), 0)
        self.assertEqual(ns["state"].selected_groups, [])

        fig.data[0].selectedpoints = [0]
        rendered = []
        ns["render_analysis"] = lambda output: rendered.append(list(ns["state"].selected_groups))
        buttons = [
            child
            for obj in seen if isinstance(obj, widgets.VBox)
            for child in obj.children
            if isinstance(child, widgets.Button) and child.description == "Continue"
        ]
        with contextlib.redirect_stdout(io.StringIO()):
            buttons[-1].click()
        self.assertEqual(rendered, [["SS-BOL"]])
        self.assertEqual(ns["tabs"].selected_index, 1)


if __name__ == "__main__":
    unittest.main()
