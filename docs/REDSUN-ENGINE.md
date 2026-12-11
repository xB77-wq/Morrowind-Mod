# RedSun OpenMW reference engine

Received 2026-12-11. Windows custom engine archive supplied by the project owner, not a fresh upstream release.

| Item | Observed value |
|---|---|
| Archive | RedSun.OpenMW.7z |
| Archive bytes | 196620108 |
| Archive SHA-256 | 9faba5d0b55c930742f0992183a9ae501fadccca2ff6eeb8f75a07ba8f214213 |
| Entries | 339 |
| Total uncompressed bytes | 584461489 |
| openmw.exe bytes | 31531008 |
| Actual openmw.exe SHA-256 | 0fa10baba3d8d8b34462f701654b77475a8df3612ba1c6889f01406ce441a52c |
| Engine version in included historical log | 0.52.0 |

The bundled SHA256.txt lists a different executable digest (d690a6519b4fe95cac25d6cfb0871145806b25ab0a3352b4c82567dc0c092001). Do not treat the embedded digest as a successful integrity check. The new hashes identify the supplied bytes, not their provenance or runtime safety.

Archive includes Windows executables, runtime DLLs, engine resources in resources.7z, documentation, prior mod content/configuration, personal saves, screenshots, logs, console history and a navigation database. Original Morrowind master and BSA archives are absent. Included instructions identify the executable as a private QA build with companion dependencies and incomplete tests. Do not publish the raw archive or assume standalone compatibility. The custom engine may require corresponding source and notices before public redistribution.

## Clean testing procedure

1. Preserve the supplied archive unchanged in controlled backup storage.
2. Verify its SHA-256 before unpacking to a disposable Windows test directory. Do not copy old saves, logs, settings, navigation caches or mod content into the new project's clean profile.
3. Review source/provenance and scan the custom executable before execution. Unpack engine resources if needed; preserve runtime DLLs and plugin directory layout. Check actual startup version and compare with the historical log.
4. Configure an isolated profile with locally authorized game data. Start with vanilla Morrowind, then add the expansions and each intended mod separately. Some custom QA features may require companion mods; only add them in separate compatibility tests.
5. Capture genuine engine screenshots and logs. Record engine hash, content load order, resolution, camera position and test outcome. Never label an upstream Linux screenshot as a custom Windows render.

RedSun is the primary runtime target. Upstream native Linux OpenMW is secondary and cannot satisfy RedSun visual acceptance. This report is static archive inspection only. Neither the supplied executable nor its companion mod scripts were run. No uploaded binary or personal data is committed.

## Primary Windows test workflow

Attach the unchanged RedSun.OpenMW.7z to the same controlled private release `clean-game-v1` described in GAME-DATA.md. Then run https://github.com/xB77-wq/Morrowind-Mod/actions/workflows/redsun-render.yml. It uses a disposable Windows runner and the existing render-data credentials only for the download. The test verifies both archives, reconstructs the original base-game data, stages a fresh engine with only the executable, runtime DLLs, plugin directories and nested engine resources, creates a clean profile and attempts a native F12 screenshot of Seyda Neen. No old mod list or saved game is used. Only a result JSON and, if captured, an engine-generated candidate screenshot are published. Visually inspect the screenshot before calling the cell render successful. Hosted Windows graphics and interactive desktop support are unqualified; a failed screenshot is a failed or inconclusive test, not a render.

For local Windows with Python 3.11+ and 7-Zip on PATH (use a new output directory):

```powershell
python scripts/redsun-test.py "C:\Backups\RedSun.OpenMW.7z" "C:\Games\Morrowind\Data Files" "C:\Tests\RedSun-Clean" --launch
````

F12 captures screenshots locally. The existing installation and saves are not modified. Without --launch or --smoke, the script only prepares the isolated profile. The exact custom executable is pinned; update the hashes intentionally when a different build is supplied. Actual runtime, graphics, and required companion compatibility have not yet been verified.

## Existing Windows installation: local test without Python

Download scripts/RedSun-Local-Test.ps1 from this repository. Open it with Windows PowerShell (5.1 or later) after reviewing the script and permitting it under your normal local execution policy. Select the installed RedSun directory and original Morrowind Data Files directory. The launcher requires the supplied executable hash, copies only base-game masters/archive and required engine files to a new LocalAppData test directory, and records the actual game-data hashes. It uses a fresh base-game-only profile, no inherited saves or plugins. Press F12 in-game and exit normally. Return only the result JSON and screenshot(s). The screenshot requires visual review. The script can also stage without launching via -PrepareOnly. No Python is required. If resources are still compressed, 7-Zip must be installed. The local script has been reviewed against the supplied package layout but has not executed on Windows. Cloud workflow still requires the private release and environment setup.
