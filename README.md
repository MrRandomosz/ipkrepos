# HomeOSBrew IPK Repository

A self-hosted package feed for **webOS Homebrew Channel**.

## Add this repository to Homebrew Channel

Open **Homebrew Channel → Settings → Repositories → Add repository** and enter this feed URL:

```text
https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/repo.json
```

Alternative feed URLs (same contents):

- `https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/api/apps.json`
- `https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/packages.json`

## Publish an app

1. Put the finished `.ipk` file in the `ipks/` folder.
2. Commit and push it to the `main` branch.
3. GitHub Actions validates the IPK, reads its `control` and `appinfo.json`, calculates its SHA-256, and regenerates all repository feeds.
4. Wait for **Build Homebrew repository index** to finish successfully in the Actions tab. Then refresh the repository in Homebrew Channel.

The workflow needs no personal access token: it uses the repository's built-in `GITHUB_TOKEN` with `contents: write` permission.

## Repository layout

- `ipks/` — downloadable `.ipk` packages
- `icons/` — optional app-specific SVG icons; otherwise the default icon is used
- `scripts/build_index.py` — IPK reader and Homebrew feed generator
- `repo.json` — canonical Homebrew Channel repository feed
- `api/apps.json` — alternate feed path
- `packages.json` — backwards-compatible feed alias

## Current packages

<!-- PACKAGES:START -->
| App | Version | Package ID | Download |
|---|---:|---|---|
| **CineNova** | 1.0.0 | com.cinenova.webos | [Download IPK](https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/ipks/CineNova_1.0.0_all.ipk) |
| **KAIRO Anime** | 1.4.0 | com.kairo.anime.webos | [Download IPK](https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/ipks/com.kairo.anime.webos_1.4.0_all.ipk) |
| **Anilife TV** | 0.1.4 | com.personal.anilife.webos20261212 | [Download IPK](https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/ipks/com.personal.anilife.webos20261212_0.1.4_all.ipk) |
<!-- PACKAGES:END -->

## Troubleshooting

- **Repository loads but shows no apps:** verify the feed URL above and make sure `repo.json` contains a non-empty `packages` array.
- **App appears but install fails:** verify that the raw `ipkUrl` is reachable and that `ipkHash.sha256` matches the IPK bytes.
- **Index did not update:** open the repository's Actions tab and inspect the latest **Build Homebrew repository index** run.
