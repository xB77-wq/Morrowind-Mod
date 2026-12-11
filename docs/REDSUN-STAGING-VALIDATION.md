# RedSun clean staging validation

December 11, 2026. Independently reconstructed and staged the supplied archives on Linux using libarchive. This is not execution of the Windows workflow or engine.

- Both archive hashes and reconstructed Morrowind ESM/BSA hashes match the pinned references.
- Staged 662 engine files, 176 root DLLs, engine vfs and vfs-mw resources, and 492 fallback configuration entries.
- Existing saves, old mod plugins, logs and user data were excluded. Fresh configuration and user-data directories were created.
- Static direct PE imports: 43, with 24 bundled and 19 external Windows runtime imports. The dynamic loader and transitive dependencies are not qualified.
- RedSun test script now requires pinned base game hashes, essential packaged DLLs and the MSVC x64 runtime before Windows launch.

Staging PASS. Native Windows startup, 7-Zip runner execution, graphics and gameplay remain unverified. The public repository does not contain the original binaries. The private backup repository and credentials still need to be configured; no cloud test can retrieve the inputs until then.
