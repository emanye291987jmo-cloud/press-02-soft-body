import bpy,os,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from mechanics import *
from fixture import build
sc=reset()
rigs=[mechanics('A',-span,100),mechanics('B',span,90)]
build(sc,rigs)
sc.frame_set(1)
bpy.context.view_layer.update()
note=bpy.data.texts.new('00   /   PRESS')
note.write("""PRESS 02    /    Twin membrane comparison
两套原生 Soft Body 修改器。按空格或拖动时间线，33–42 帧为保压，57 帧看回弹。
A 和 B 的弹簧静止长度为原长的 100% 与 90%。球头的 Z 位移由相同动画规定。
接触几何在 Collision 处求值，之后是显示用的偏移和细分。膜片无关键帧。
缓存随文件嵌入。改物理参数前在副本中回到第 1 帧，删除所有物理烘焙后重新烘焙。
Use Compare, Profile and Detail cameras. No plugins, scripts or external assets needed.
""")
print('BAKING',flush=True)
bpy.ops.ptcache.bake_all(bake=True)
for m,b in rigs:
    assert m.modifiers[0].point_cache.is_baked
sc.frame_set(1)
name=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv and sys.argv.index('--')+1<len(sys.argv) else 'PRESS_rebuilt.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(here/name),compress=True)
print('SAVED',name,flush=True)
