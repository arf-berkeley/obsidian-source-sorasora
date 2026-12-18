# Sora Sora Obsidian Source Geochemistry

[![Launch Voilà](https://img.shields.io/badge/launch-Voila-blue.svg)](https://mybinder.org/v2/gh/arf-berkeley/obsidian-source-sorasora/HEAD?urlpath=voila%2Frender%2Fnotebooks%2Fobsidian-geochem.ipynb)
[![Launch Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/arf-berkeley/obsidian-source-sorasora/HEAD?urlpath=%2Fdoc%2Ftree%2Fnotebooks%2Fobsidian-geochem.ipynb)

The [Sora Sora repository](https://github.com/arf-berkeley/obsidian-source-sorasora) contains an interactive notebook for comparing artifact XRF chemistry with known obsidian source chemistry and locations in the region of the Sora Sora obsidian source.

**No coding experience or installation is required.** Launch the app in your browser to explore the pre-loaded data, or upload your own replacement files.

This notebook is released with the publication of *"Geochemical Characterization of the Sora Sora Obsidian Source and Evidence of its Pre-Hispanic Circulation in the South-Central Andes"* by José M. Capriles, Nicholas Tripcevich, Ruben Mamani-Roque, Karina Aranda, Javier Méncias Bedoya, Mirtha Gómez-Saavedra, Martin Giesso, Richard L. Burger, Michael D. Glascock, and Calogero M. Santoro

## Quick start

Choose how to launch the notebook in your browser:

- [Launch the Voilà app](https://mybinder.org/v2/gh/arf-berkeley/obsidian-source-sorasora/HEAD?urlpath=voila%2Frender%2Fnotebooks%2Fobsidian-geochem.ipynb) — Use the app-like interface without working with code.
- [Open the notebook in JupyterLab](https://mybinder.org/v2/gh/arf-berkeley/obsidian-source-sorasora/HEAD?urlpath=%2Fdoc%2Ftree%2Fnotebooks%2Fobsidian-geochem.ipynb) — View or modify the notebook and run its cells.

Binder may take a few minutes to start. Alternatively, open `notebooks/obsidian-geochem.ipynb` in a local JupyterLab installation and run the cells in order.

## Data workflow

The notebook loads these bundled defaults from `data/`:

- `sora-sora_region_source_XRF.csv` — known source chemistry.
- `sora-sora_region_locations.csv` — source names and coordinates. Its `Group` values must match the source chemistry `Group` values.
- `sora-sora_region_artifact_XRF.csv` — artifact chemistry.

The source map opens over southern Peru and northern Chile with all bundled locations selected. Click **Continue** to see the analysis, or use the lasso to change the selection first. Open **Replace data files (optional)** to upload a replacement for any of the three tables. Loading a different locations table clears the selection and fits the map to the uploaded locations; select sources on the new map before continuing.

Open **Show Tables** to inspect all rows of the current source chemistry, source locations, and artifact chemistry tables. Each table is sortable and has its own scrollable window.

Source ellipses use 90% Confidence Interval. 

Artifact source labels are matched to source names and converted to the corresponding group key when possible; unmatched labels are reported in **Data validation details** and left unchanged. The source and artifact tables must include `Rb`, `Sr`, and `Zr`; additional element columns can be used in the plots.

Artifacts are colored by their normalized `Group`, using the corresponding source color when available. Plot legends and hover labels show the group; individual artifact names remain available on hover.

## Run locally

With Miniconda:

```bash
conda env create -f environment.yml
conda activate obsidian-geochem
jupyter lab
```

Then open `notebooks/obsidian-geochem.ipynb`. With pip, install dependencies using `python -m pip install -r requirements.txt`.

## Archival use

Archive the full repository, including the notebook, data, and environment files, and cite the specific release or commit used. Update `CITATION.cff` with the release DOI if depositing it in Zenodo.

The dependency files specify minimum versions rather than an exact environment. Record the resolved package versions and Python version alongside published results; rebuilding later may produce different versions. The Binder links above follow `HEAD`, so they are not fixed archival links. The map background also depends on an external tile service.

The analysis and visualization code in the Sora Sora repository (https://github.com/arf-berkeley/obsidian-source-sorasora) is adapted from the [Andean Obsidian Geochemical Sourcing Notebook](https://github.com/arf-berkeley/obsidian-andes).
