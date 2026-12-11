# Morrowind-Mod

Independent Morrowind / OpenMW development workspace.

Start in `docs/TOOLCHAIN.md`. In GitHub Actions, manually run **Native modding toolchain**. The runner installs upstream binaries and checks tool startup; it does not install anything on your PC. No original game assets or credentials belong in this public repository. Use your legally obtained local Data Files folder. Each mod is developed separately under `mods/`.

Primary test engine: the supplied RedSun OpenMW 0.52.0 Windows build. See `docs/REDSUN-ENGINE.md` and the manual **RedSun Windows render smoke test** workflow. Upstream Linux OpenMW is a secondary compatibility target, not a substitute for RedSun visuals.

Status: toolchain qualification pending. Do not treat a Blender smoke test as NIF or gameplay qualification.
