"""Materials shared by every part of the campus."""
import os
import bpy
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures')
# name: (base colour, roughness, metallic, texture)
W = (1, 1, 1)
M = dict(brick=(W, .9, 0, 'brick.jpg'), concrete=(W, .9, 0, 'concrete.jpg'), plaster=(W, .8, 0, 'plaster.jpg'), marble=(W, .4, 0, 'concrete.jpg'), tileroof=((.62, .36, .30), .9, 0, 'concrete.jpg'),
         check=(W, .85, 0, 'check.jpg'), pavers=(W, .9, 0, 'pavers.jpg'), redpavers=(W, .85, 0, 'redpavers.jpg'), asphalt=(W, .95, 0, 'asphalt.jpg'), soil=(W, 1, 0, 'soil.jpg'), slats=(W, .7, 0, 'slats.jpg'),
         grass=(W, 1, 0, 'grass.jpg'), lawn=(W, 1, 0, 'grass.jpg'), scrub=(W, 1, 0, 'scrub.jpg'), farm=(W, 1, 0, 'farm.jpg'), far=(W, 1, 0, 'scrub.jpg'), hedge=((.8, 1, .7), 1, 0, 'canopy.jpg'), canopy=(W, 1, 0, 'canopy.jpg'),
         leaves=(W, .9, 0, 'leaves.png'), bloom=((1, .4, .3), .9, 0, 'leaves.png'), signmesh=((.16, .18, .20), .7, 0), bark=(W, 1, 0), glass=((.10, .13, .15), .08, 0), shaft=((.16, .22, .24), .1, 0), railglass=((.62, .80, .82), .08, 0), canopyglass=((.7, .8, .8), .1, 0), dome=((.62, .62, .52), .2, 0),
         frame=((.10, .11, .12), .5, .3), whiteframe=((.86, .87, .87), .5, 0), bluerail=((.07, .24, .46), .45, 0), steel=((.45, .48, .50), .45, .5), copper=((.50, .23, .13), .55, 0), solar=((.03, .05, .13), .2, .3),
         metalroof=(W, .5, 0), paint=(W, .8, 0), line=((.95, .97, .93), .9, 0), net=((.85, .85, .85), .8, 0), sign=((.92, .94, .97), .5, 0), signred=((.85, .05, .04), .45, 0), signgreen=((.10, .45, .16), .5, 0), signblue=((.04, .16, .50), .5, 0), warmlit=((.88, .80, .62), .5, 0), water=((.05, .10, .08), .06, 0), pool=((.06, .38, .60), .08, 0),
         citywall=(W, .9, 0), lamp=((.95, .93, .85), .5, 0), lampf=((.95, .95, .9), .3, 0), tint=(W, .35, 0), dark=(W, .2, 0))
TWO = {'leaves', 'bloom', 'signmesh', 'railglass', 'net', 'canopyglass', 'warmlit', 'solar', 'sign', 'signred', 'signgreen', 'signblue'}


def material(name, base, rough, metal, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = name not in TWO
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
    nt.links.new(vc.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (*base, 1); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, tex), check_existing=True); nt.links.new(t.outputs['Color'], mix.inputs[7])
        if tex.endswith('.png'): nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if name == 'railglass': b.inputs['Alpha'].default_value = .28
    return m


def materials(): return {k: material(k, *v) for k, v in M.items()}
