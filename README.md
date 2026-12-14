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

## Publish or update an app

1. Put the new `.ipk` file in the `ipks/` folder. Keep the package ID the same when publishing an in-place app update.
2. Commit and push the new file to the `main` branch.
3. GitHub Actions validates the IPKs, reads each package's ID and version from inside the package, calculates its SHA-256, and regenerates all repository feeds.
4. The feed automatically publishes the highest version found for each package ID. You can leave older IPK files in `ipks/`; they remain available as backups but are not listed as the active version.
5. Wait for **Build Homebrew repository index** to finish successfully in the Actions tab. Then refresh the repository in Homebrew Channel.

The workflow also has a **Run workflow** button in the Actions tab for a manual index rebuild. It uses the built-in `GITHUB_TOKEN`; no personal access token or repository secret is needed.

The updater indexes new IPKs that you commit to this repository. It does not guess external download locations; each new build must first be uploaded to `ipks/`.

## Repository layout

- `ipks/` — downloadable `.ipk` packages; older versions may be kept here
- `icons/` — optional app-specific SVG icons; otherwise the default icon is used
- `scripts/build_index.py` — IPK reader, newest-version selector, and Homebrew feed generator
- `tests/` — version-selection tests
- `repo.json` — canonical Homebrew Channel repository feed
- `api/apps.json` — alternate feed path
- `packages.json` — backwards-compatible feed alias

## Current packages

<!-- PACKAGES:START -->
| App | Version | Package ID | Download |
|---|---:|---|---|
| **CineNova** | 1.2.0 | com.cinenova.webos | [Download IPK](https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/ipks/CineNova_1.2.0_all.ipk) |
| **KAIRO Anime** | 1.4.0 | com.kairo.anime.webos | [Download IPK](https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/ipks/com.kairo.anime.webos_1.4.0_all.ipk) |
| **Anilife TV** | 0.1.4 | com.personal.anilife.webos20261212 | [Download IPK](https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/ipks/com.personal.anilife.webos20261212_0.1.4_all.ipk) |
| **Flick** | 2.1.5 | com.sheeshcake.flicktv | [Download IPK](https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/ipks/Flick-2.1.5-webos.ipk) |
| **Simple launcher** | 2.4.0 | tld.my.simplelauncher | [Download IPK](https://raw.githubusercontent.com/MrRandomosz/ipkrepos/main/ipks/tld.my.simplelauncher_2.4.0_arm.ipk) |
<!-- PACKAGES:END -->

## Troubleshooting

- **Repository loads but shows no apps:** verify the feed URL above and make sure `repo.json` contains a non-empty `packages` array.
- **App appears but install fails:** verify that the raw `ipkUrl` is reachable and that `ipkHash.sha256` matches the IPK bytes.
- **Index did not update:** open the repository's Actions tab and inspect the latest **Build Homebrew repository index** run. A conflicting pair of different IPKs with the same app ID and version is intentionally rejected so the feed never publishes an ambiguous file.
