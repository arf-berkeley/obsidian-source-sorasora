# Sora Sora Region Obsidian Geochemical Sourcing

This repository contains an interactive notebook for comparing artifact XRF chemistry with known obsidian source chemistry and locations in the Sora Sora region of Bolivia.

## Launch the notebook

Launch the app in Voilà or open the notebook in JupyterLab through Binder:

- [Launch the Voilà app](https://mybinder.org/v2/gh/arf-berkeley/obsidian-source-sorasora/HEAD?urlpath=voila%2Frender%2Fnotebooks%2Fobsidian-geochem.ipynb)
- [Open the notebook in JupyterLab](https://mybinder.org/v2/gh/arf-berkeley/obsidian-source-sorasora/HEAD?urlpath=%2Fdoc%2Ftree%2Fnotebooks%2Fobsidian-geochem.ipynb)

Alternatively, open `notebooks/obsidian-geochem.ipynb` in JupyterLab and run the cells in order.

## Data workflow

The notebook loads these bundled defaults from `data/`:

- `sora-sora_region_source_XRF.csv` — known source chemistry.
- `sora-sora_region_locations.csv` — source names and coordinates. Its `Group` values must match the source chemistry `Group` values.
- `sora-sora_region_artifact_XRF.csv` — artifact chemistry.

In the **Data Upload** tab, upload a replacement CSV (or provide a URL) for any table. The bundled defaults remain available unless successfully replaced. With the bundled locations, the map opens with all sources selected; loading a different locations table clears the old selection and analysis, and the new map starts with no sources selected. Artifact source labels are matched to source names and converted to the corresponding group key when possible; unmatched labels are reported and left unchanged. The source and artifact tables must include `Rb`, `Sr`, and `Zr`; additional element columns can be used in the plots.

## Run locally

With Miniconda:

```bash
conda env create -f environment.yml
conda activate obsidian-geochem
jupyter lab
```

Then open `notebooks/obsidian-geochem.ipynb`. With pip, install dependencies using `python -m pip install -r requirements.txt`.

The analysis and visualization code is adapted from the [Andean Obsidian Geochemical Sourcing Notebook](https://github.com/arf-berkeley/obsidian-andes).
