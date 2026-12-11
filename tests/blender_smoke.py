import bpy
from pathlib import Path
assert bpy.app.version[:3] == (4, 5, 3), bpy.app.version_string
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add()
assert len(bpy.context.object.data.vertices) == 8
out = Path('reports/blender-smoke.blend').resolve()
bpy.ops.wm.save_as_mainfile(filepath=str(out))
assert out.stat().st_size > 0
print('BLENDER_MESH_SAVE_PASS (not an in-game render or NIF test)')
