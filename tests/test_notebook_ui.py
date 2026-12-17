import contextlib
import datetime
import io
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import ipywidgets as widgets
import nbformat
from IPython.core.interactiveshell import InteractiveShell


ROOT = Path(__file__).resolve().parents[1]


class NotebookUploadTests(unittest.TestCase):
    def test_voila_uses_interactive_map_widget(self):
        notebook = nbformat.read(ROOT / "notebooks/obsidian-geochem.ipynb", as_version=4)
        shell = InteractiveShell.instance()
        namespace = {}
        seen = []
        with patch.dict(os.environ, {"SERVER_SOFTWARE": "voila"}), contextlib.redirect_stdout(io.StringIO()):
            for cell in notebook.cells:
                if cell.cell_type == "code":
                    code = shell.input_transformer_manager.transform_cell(cell.source)
                    exec(compile(code, "<notebook>", "exec"), namespace)
                    namespace["display"] = lambda *objects, **kwargs: seen.extend(objects)

        self.assertIs(namespace["FigureWidget"], namespace["go"].FigureWidget)
        fig = namespace["state"].map_fig
        fig._js2py_pointsCallback = {
            "event_type": "plotly_selected",
            "points": {
                "trace_indexes": [0],
                "point_indexes": [0],
                "xs": [None],
                "ys": [None],
            },
            "selector": {
                "type": "lasso",
                "selector_state": {"map": [[-70, -18], [-69, -18], [-69, -19]]},
            },
        }
        rendered = []
        namespace["render_analysis"] = lambda output: rendered.append(list(namespace["state"].selected_groups))
        button = next(
            child
            for obj in seen if isinstance(obj, widgets.VBox)
            for child in obj.children
            if isinstance(child, widgets.Button) and child.description == "Continue"
        )
        with contextlib.redirect_stdout(io.StringIO()):
            button.click()
        self.assertEqual(rendered, [[str(fig.data[0].customdata[0])]])
        self.assertEqual(namespace["tabs"].selected_index, 1)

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
        self.assertTrue(all(trace.type == "scattermap" for trace in fig.data))
        self.assertEqual(fig.layout.map.center.lat, -19)
        self.assertEqual(fig.layout.map.center.lon, -71.5)
        self.assertEqual(fig.layout.map.zoom, 4.2)
        layer = fig.layout.map.layers[0]
        self.assertEqual(layer.sourcetype, "raster")
        self.assertEqual(list(layer.source), ["https://a.tile.opentopomap.org/{z}/{x}/{y}.png"])
        self.assertEqual(layer.opacity, 0.5)
        self.assertIn("OpenTopoMap", layer.sourceattribution)
        with_chemistry = fig.data[0]
        self.assertIn("Sources with chemistry data", with_chemistry.name)
        self.assertEqual(with_chemistry.marker.color, "red")
        without_chemistry = fig.data[1]
        crosses = fig.data[2]
        self.assertIn("× Sources without chemistry data", without_chemistry.name)
        self.assertEqual(without_chemistry.marker.opacity, 0)
        self.assertEqual(list(crosses.text), ["×"] * len(without_chemistry.lat))
        self.assertEqual(list(crosses.lat), list(without_chemistry.lat))
        self.assertEqual(list(crosses.lon), list(without_chemistry.lon))
        self.assertEqual(crosses.legendgroup, without_chemistry.legendgroup)
        self.assertFalse(crosses.showlegend)
        locations = ns["_raw"].srcs_locs
        valid_locations = sum(
            ns["pd"].to_numeric(locations[column], errors="coerce").notna()
            for column in ("Lat", "Long")
        ).eq(2).sum()
        self.assertEqual(
            sum(len(trace.selectedpoints or ()) for trace in fig.data),
            valid_locations,
        )

        def select_on_map(fig, selections):
            fig._js2py_pointsCallback = {
                "event_type": "plotly_selected",
                "points": {
                    "trace_indexes": [trace for trace, _ in selections],
                    "point_indexes": [point for _, point in selections],
                    "xs": [None] * len(selections),
                    "ys": [None] * len(selections),
                },
                "selector": {
                    "type": "lasso",
                    "selector_state": {"map": [[-70, -18], [-69, -18], [-69, -19]]},
                },
            }

        options = next(obj for obj in seen if isinstance(obj, widgets.Accordion))
        self.assertIsNone(options.selected_index)
        self.assertEqual(options.get_title(1), "Show Tables")
        loaders = options.children[0].children
        table_views = [item.children[1] for item in options.children[1].children]
        for view, attribute in zip(table_views, ("srcs", "srcs_locs", "study")):
            table_data = json.loads(view.data)
            self.assertEqual(len(table_data["data"]), len(getattr(ns["_raw"], attribute)))
            self.assertIn("header.addEventListener('click', sort)", view._esm)
            self.assertIn("max-height: 308px", view._esm)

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

        select_on_map(fig, [(0, 0), (1, 0), (2, 0)])
        selected = ns["_selected_map_groups"]()
        self.assertIn(str(fig.data[1].customdata[0]), selected)
        source = (ROOT / "data/sora-sora_region_source_XRF.csv").read_bytes()
        upload_table(0, source.replace(b"ARF-1053", b"TEST-1053"), "source.csv")
        self.assertEqual(ns["_selected_map_groups"](), selected)
        self.assertIn("TEST-1053", ns["_raw"].srcs["Sample"].values)
        self.assertIn("TEST-1053", table_views[0].data)

        artifact = (ROOT / "data/sora-sora_region_artifact_XRF.csv").read_bytes()
        upload_table(2, artifact.replace(b"ARF-13", b"TEST-13"), "artifact.csv")
        self.assertIn("TEST-13", ns["state"].study["Sample"].values)
        self.assertIn("TEST-13", table_views[2].data)

        locations = b"Source,Group,Latitude,Longitude\nSora Sora,SS-BOL,-18.1942,-68.2459\n"
        upload_table(1, locations, "locations.csv")
        fig = ns["state"].map_fig
        self.assertEqual(fig.layout.map.center.lat, -18.1942)
        self.assertEqual(fig.layout.map.center.lon, -68.2459)
        self.assertEqual(list(fig.data[0].text), ["Sora Sora"])
        self.assertIn("Sora Sora", table_views[1].data)
        self.assertNotIn("Cerro Kaskio", table_views[1].data)
        self.assertEqual(sum(len(trace.selectedpoints or ()) for trace in fig.data), 0)
        self.assertEqual(ns["state"].selected_groups, [])

        select_on_map(fig, [(0, 0)])
        rendered = []
        messages = []
        real_render_analysis = ns["render_analysis"]
        ns["_show_status_popup"] = lambda output, title, message, kind="info": messages.append((title, message))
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

        select_on_map(fig, [])
        with contextlib.redirect_stdout(io.StringIO()):
            buttons[-1].click()
        self.assertEqual(rendered, [["SS-BOL"]])

        select_on_map(fig, [(0, 0)])
        with contextlib.redirect_stdout(io.StringIO()):
            buttons[-1].click()
        self.assertEqual(rendered, [["SS-BOL"], ["SS-BOL"]])

        def fail_render(output):
            raise RuntimeError("Plot rendering failed")

        ns["render_analysis"] = fail_render
        ns["tabs"].selected_index = 0
        with contextlib.redirect_stdout(io.StringIO()):
            buttons[-1].click()
        self.assertEqual(messages[-1], ("Selection error", "Plot rendering failed"))
        self.assertEqual(ns["tabs"].selected_index, 0)

        ns["state"].selected_groups = ["SOPO"]
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            real_render_analysis(ns["tab3_out"])
        self.assertIn("No source chemistry", output.getvalue())
        self.assertTrue(ns["state"].srcs_subset.empty)
        self.assertIn("Group", ns["state"].srcs_subset.columns)

        ns["state"].selected_groups = ["SS-BOL"]
        ns["state"].srcs["Name"] = "Chemistry source name"
        first_source = ns["state"].srcs.index[ns["state"].srcs["Group"] == "SS-BOL"][0]
        ns["state"].srcs.loc[first_source, "Name"] = ""
        ns["state"].study["Name"] = "Artifact name"
        with contextlib.redirect_stdout(io.StringIO()):
            real_render_analysis(ns["tab3_out"])
        self.assertFalse(ns["state"].srcs_subset.empty)
        self.assertEqual(set(ns["state"].srcs_subset["Name"]), {"Chemistry source name"})

        biplot = ns["build_biplot"]("Sr", "Rb", show_source_points=False)
        self.assertIn("Chemistry source name Source Ellipse", [trace.name for trace in biplot.data])
        self.assertIn(["Chemistry source name"], [list(trace.text) for trace in biplot.data if trace.mode == "text"])

        ternary = ns["build_ternary_plot"]("Rb", "Sr", "Zr", show_source_points=False)
        self.assertIn("Chemistry source name Source", [trace.name for trace in ternary.data])
        self.assertIn(["Chemistry source name"], [list(trace.text) for trace in ternary.data if trace.mode == "text"])

        with patch.object(ns["plt"], "close"):
            ns["_build_biplot_pdf"]("Sr", "Rb", show_source_points=False)
            self.assertIn("Chemistry source name", [text.get_text() for text in ns["plt"].gcf().axes[0].texts])
            ns["_build_ternary_pdf"]("Rb", "Sr", "Zr", show_source_points=False)
            self.assertIn("Chemistry source name", [text.get_text() for text in ns["plt"].gcf().axes[0].texts])
        ns["plt"].close("all")

        ns["state"].srcs = ns["state"].srcs.drop(columns=["Name"])
        with contextlib.redirect_stdout(io.StringIO()):
            ns["apply_selection"]()
        self.assertEqual(set(ns["state"].srcs_subset["Name"]), {"Sora Sora"})


if __name__ == "__main__":
    unittest.main()
