# Development toolchain

Selected candidates: OpenMW 0.52.0 RC2, Blender 4.5.3 LTS, NifSkope 2.0 dev11 (2025-12-30). Versions are targets, not qualification results. Ubuntu 24.04 system dependencies may vary.

Upstream downloads:
- https://openmw.org/downloads/
- https://github.com/OpenMW/openmw/releases/tag/openmw-52-rc2
- https://download.blender.org/release/Blender4.5/
- https://github.com/fo76utils/nifskope/releases/tag/v2.0.dev11-20251230
- Morrowind Blender NIF addon: https://github.com/Greatness7/io_scene_mw/releases (pending installation and round-trip qualification)

Run Actions > Native modding toolchain > Run workflow. Local Linux: bash scripts/bootstrap-linux.sh then bash scripts/validate-linux.sh. Windows users can use upstream Windows installers or WSL2 for Linux tooling.

Qualification gates:
- [ ] Native tool startup, shared libraries, software GL, Blender mesh save.
- [ ] Local original game-data inventory and archive extraction.
- [ ] NIF addon qualification with actual locally owned meshes: import/export, texture paths, skeletons, animation and collision.
- [ ] NifSkope inspection and OpenMW-CS launch.
- [ ] Isolated vanilla OpenMW profile with all three masters and archives, genuine gameplay screenshots and logs.
- [ ] Independent mod gameplay tests, performance, collision, navigation, quest behavior.
- [ ] Versioned portable release ZIP with dependencies and rollback instructions.

Keep original game assets local. Download hashes are recorded, not yet checked against publisher-provided digests. No tool is qualified until tested. No artificial gameplay screenshots.
