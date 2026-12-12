# homeosbrew

My collection of `.ipk` packages.

## Adding a package

1. Drop your `.ipk` file(s) into the [`ipks/`](ipks/) folder (subfolders are fine).
2. Commit and push (or upload through the GitHub web UI: **Add file → Upload files**).
3. The **Update package index** GitHub Action runs automatically and refreshes
   `packages.json` and the table below. No manual editing needed.

## Packages

<!-- PACKAGES:START -->
| Package | Version | Size | Download |
|---|---|---|---|
| _none yet_ | | | |
<!-- PACKAGES:END -->

## Index format

`packages.json` lists every package with `id`, `title`, `version`, `description`,
`architecture`, `size`, `sha256` and the repo-relative `file` path. Raw URL once
pushed:

```
https://raw.githubusercontent.com/<you>/<repo>/main/packages.json
```

## Run locally

```
python3 scripts/build_index.py
```
