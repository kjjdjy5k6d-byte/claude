"""Camda görünen yansıma: aydınlık banyo kapısı ve önündeki figür."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ortak import *
temizle(); ayar(400, 800, 64, "000000", 0)
duzlem(.8, 2.0, (0, 1.2, 1.0), mat("isik", "000000", isik="a8e4ea", guc=.9)); insan((.03, .5, 0), .1, "080a10")
lamba("AREA", (-.8, .3, 1.8), 4, "8fd0e0", .4, (0, .5, 1.4)); kamera((0, -5, 1.0), (0, 1, 1.0), 23.5)
bpy.context.scene.render.filepath = os.path.join(GECICI, "yansima.hdr"); bpy.ops.render.render(write_still=True)
