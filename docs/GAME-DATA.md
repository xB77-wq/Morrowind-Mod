# Controlled game-data backup

The public project stays public. Original game data is retrieved into a temporary GitHub-hosted runner from an access-controlled backup. No game-data artifacts or caches are published.

## One-time configuration

1. Create a separate private GitHub repository (suggested name: Morrowind-Clean-Assets). Keep it private. Use it only for your authorized backup.
2. Create a private release with tag `clean-game-v1` and attach your original `Morrowind_game_files.zip` unchanged. It is about 394 MB, below the per-release-asset 2 GiB limit.
3. Create a fine-grained PAT restricted to that private backup repository with Contents: Read-only. Metadata read is automatic. Give it an expiry and rotate when necessary. Do not paste the token into chat or commit it.
4. In the public Morrowind-Mod repository settings, create environment `render-data`. Restrict deployment branches to main where supported. Set environment secret `GAME_DATA_READ_TOKEN` to the token and environment variable `GAME_DATA_REPO` to the exact owner/repository name of your private backup.
5. Run Actions > Controlled game-data preflight on main. Only trusted collaborators should be able to modify workflows on main. The credential is passed only to the download step. Do not run untrusted pull-request code with this environment.

The workflow checks the backup repository is private, downloads the archive, verifies the exact SHA-256 of the supplied backup, reconstructs the base game archives, checks their headers and sizes, and removes the temporary data. It does not upload any game data. If the backup changes, review it and update the pinned hash intentionally.

## Scope

The supplied backup contains Morrowind.esm and the split Morrowind.bsa plus a Windows executable. Tribunal and Bloodmoon are not included. This workflow verifies base-game data only; the existing full-game inventory gate still requires all three masters and BSAs. Native Linux OpenMW installation and actual rendering are separate qualification gates. Do not publish private assets in logs, ZIPs or caches.

GitHub links:
- https://github.com/new
- https://github.com/settings/personal-access-tokens/new
- https://github.com/xB77-wq/Morrowind-Mod/settings/environments
- https://github.com/xB77-wq/Morrowind-Mod/actions/workflows/game-data-preflight.yml
