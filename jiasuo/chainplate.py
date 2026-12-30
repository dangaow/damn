"""把那根旧铁链单独渲成透明底的平面素材，给排版用。python chainplate.py"""
from forge import *
def go(name, pts, w, h, scale, look, spp, cz=0):
    reset(); studio((0, 0, 0), (0, 0, 0), 'docklands_02', 60, .9, .0); s = bpy.context.scene; s.render.film_transparent = True; iron_chain(pts); area((-3, -4, 4.5), (0, 0, 0), .4, .4, 900); area((4, 2, 3), (0, 0, 0), .3, 2, 500); area((0, -5, -4), (0, 0, 0), 2, .3, 120)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = scale; o = link(bpy.data.objects.new('c', c)); o.location = (0, -8, cz); o.rotation_euler = (math.pi / 2, 0, 0); s.camera = o; render(W + '/' + name, w, h, spp, exposure=.2, look=look)
if __name__ == '__main__':
    t = time.time(); go('chainA.png', [(-7 + .1 * i, 0, 0) for i in range(141)], 3600, 330, 12., 'STD', 20); go('chainB.png', [(-3 + .1 * i, 0, 0) for i in range(61)], 2400, 1350, 2.0, 'STD', 16); print('TIME', round(time.time() - t, 1))
