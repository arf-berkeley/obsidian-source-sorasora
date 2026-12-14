## Bundled default tables

### `sora-sora_region_source_XRF.csv`
- `ANID`: source sample identifier (renamed to `Sample` by the notebook)
- `Group`: source group key; must match `Group` in the locations table
- `Rb`, `Sr`, `Zr`: required numeric chemistry columns
- Other XRF element columns are optional and available for plotting

### `sora-sora_region_locations.csv`
- `Source`: source display name
- `Group`: source group key, matching the source chemistry table
- `Latitude`, `Longitude`: source coordinates

### `sora-sora_region_artifact_XRF.csv`
- `ANID`: artifact identifier (renamed to `Sample` by the notebook)
- `Group`: artifact's assigned source group key
- `Name`: artifact display name
- `Rb`, `Sr`, `Zr`: required numeric chemistry columns

Artifact group labels that do not match a known source name or group key are kept unchanged and reported in the notebook.

## Uploaded replacements

Replacement tables can use common aliases for `Sample`, `Group`, `Name`, `Latitude`, and `Longitude`. For artifact tables, `Source` is accepted as an alias for `Group`, and `Site_Name` for `Name`. Chemistry tables must include numeric `Rb`, `Sr`, and `Zr` columns; additional numeric element columns are optional.
