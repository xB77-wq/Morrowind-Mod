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

Native Linux OpenMW remains the cloud renderer until the custom Windows build is qualified separately using a suitable Windows runner or Wine environment. This report is static archive inspection only. Neither the supplied executable nor its companion mod scripts were run. No uploaded binary or personal data is committed.
