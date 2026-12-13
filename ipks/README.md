Put new .ipk files in this folder and commit them to main.
GitHub Actions reads the package ID and version from each IPK and publishes only the newest version for each app ID.
Older versions can stay here as rollback copies; they will not be listed in the active Homebrew feed.
