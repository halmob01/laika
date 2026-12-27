"""Calcolo delle immagini: colore, maschera dei dettagli (persone, luci, rosso) e profondità."""
import bpy, numpy as np
def prepara(w, h, campioni, trasparente=False):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = campioni; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 4; c.transparent_max_bounces = 24; s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = trasparente; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if trasparente else 'RGB'; s.render.use_persistent_data = False
def scatta(f): bpy.context.scene.render.filepath = str(f); bpy.ops.render.render(write_still=True)
def piatto(nome, v):
    m = bpy.data.materials.new(nome); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (v, v, v, 1); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); return m
def maschera(f):
    """Bianco: persone, scritte e bandiere; grigio: libero; nero: resto. Va chiamata per ultima: cambia i materiali."""
    s = bpy.context.scene; B, G, K = piatto('b', 1), piatto('g', .5), piatto('k', 0); fatti = set()
    for o in list(s.objects):
        if o.type in ('LIGHT', 'CAMERA'): continue
        if o.name.startswith('fumo'): o.hide_render = True; continue
        if o.data in fatti: continue
        fatti.add(o.data); m = B if o.get('persona') or o.get('asset') in ('figura', 'cavallo') else B if o.type == 'FONT' or o.get('asset') == 'striscione' else K; nomi = [x.name for x in o.data.materials] or ['']; o.data.materials.clear(); [o.data.materials.append(G if m is K and any(f'.{q}' in x for q in ('luce', 'vetro', 'insegna', 'carrozza', 'scialle')) else m) for x in nomi]
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0; s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; s.cycles.samples = 4; s.cycles.use_denoising = False; scatta(f)
