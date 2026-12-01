"""Reference-led plush friends for the garden.

Execute after geometry.py in the scene authoring namespace. Public factories:
    make_dog(name='Dog', loc=(0, 0, 0), scale=1, parent=None)
    make_plush_dog(name='PlushDog', loc=(0, 0, 0), scale=1, parent=None)
    make_rabbit(name='Rabbit', loc=(0, 0, 0), scale=1, parent=None)
Both return a root Empty, with soles at local Z=0 and front towards -Y.
The Body, Head, Ear_L/R, Arm_L/R, Leg_L/R and Tail Empties remain separate
through export; animated eyes also have Eye_L/R pivots. L/R are viewer left/right.
All cloth detail uses packed, glTF-compatible base-color/normal images. No hair
systems, Blender-only procedural shaders, external textures or runtime fur.
"""
import numpy as _fnp
from mathutils import Matrix as _FMatrix, Vector as _FVector


def _f_image(name, pixels, non_color=False):
    image = bpy.data.images.get(name)
    if image:
        return image
    h, w = pixels.shape[:2]
    image = bpy.data.images.new(name, width=w, height=h, alpha=True)
    image.colorspace_settings.name = 'Non-Color' if non_color else 'sRGB'
    image.pixels.foreach_set(pixels.astype(_fnp.float32).ravel())
    image.pack()
    return image


def _f_cloth_normal(kind):
    name = 'Friend_' + kind + '_normal'
    if bpy.data.images.get(name):
        return bpy.data.images[name]
    size = 256
    yy, xx = _fnp.mgrid[:size, :size] / size
    rng = _fnp.random.default_rng(431 if kind == 'Terry' else 57)
    if kind == 'Plush':
        height = .22 * _fnp.sin(xx * math.tau * 85 + .6 * _fnp.sin(yy * math.tau * 9))
        height += .08 * rng.random((size, size))
        strength = .65
    elif kind == 'Terry':
        # Irregular, closed thread loops: readable fabric without noisy silhouettes.
        wx = xx * 24 + .32 * _fnp.sin(yy * math.tau * 8) + .21 * _fnp.sin(xx * math.tau * 5 + yy * math.tau * 11)
        wy = yy * 24 + .28 * _fnp.sin(xx * math.tau * 7) + .18 * _fnp.sin(xx * math.tau * 9 - yy * math.tau * 6)
        d = _fnp.sqrt((_fnp.mod(wx, 1) - .5) ** 2 +
                      ((_fnp.mod(wy, 1) - .5) * 1.2) ** 2)
        height = _fnp.exp(-((d - .27) / .065) ** 2) * .65
        height += rng.random((size, size)) * .18
        strength = 1.8
    elif kind == 'Cord':
        height = .6 * _fnp.cos(xx * math.tau * 58)
        height += .06 * _fnp.sin(yy * math.tau * 80)
        strength = 1.2
    else:
        height = .20 * _fnp.sin(xx * math.tau * 70) + .20 * _fnp.sin(yy * math.tau * 70)
        height += .035 * rng.random((size, size))
        strength = .9
    dx = (_fnp.roll(height, -1, 1) - _fnp.roll(height, 1, 1)) * strength
    dy = (_fnp.roll(height, -1, 0) - _fnp.roll(height, 1, 0)) * strength
    normals = _fnp.stack((-dx, -dy, _fnp.ones_like(dx)), -1)
    normals /= _fnp.linalg.norm(normals, axis=-1, keepdims=True)
    rgba = _fnp.ones((size, size, 4), dtype=_fnp.float32)
    rgba[:, :, :3] = normals * .5 + .5
    return _f_image(name, rgba, True)


def _f_cloth_color(kind, color):
    name = 'Friend_' + kind + '_' + color.lstrip('#') + '_color'
    if bpy.data.images.get(name):
        return bpy.data.images[name]
    size = 256
    yy, xx = _fnp.mgrid[:size, :size] / size
    rng = _fnp.random.default_rng(731 if kind == 'Terry' else 157)
    if kind == 'Plush':
        value = .93 + .035 * _fnp.sin(xx * math.tau * 85 + .6 * _fnp.sin(yy * math.tau * 9))
        value += rng.random((size, size)) * .035
    elif kind == 'Terry':
        wx = xx * 24 + .32 * _fnp.sin(yy * math.tau * 8) + .21 * _fnp.sin(xx * math.tau * 5 + yy * math.tau * 11)
        wy = yy * 24 + .28 * _fnp.sin(xx * math.tau * 7) + .18 * _fnp.sin(xx * math.tau * 9 - yy * math.tau * 6)
        d = _fnp.sqrt((_fnp.mod(wx, 1) - .5) ** 2 + ((_fnp.mod(wy, 1) - .5) * 1.2) ** 2)
        loops = _fnp.exp(-((d - .27) / .065) ** 2)
        value = .66 + .42 * loops + rng.random((size, size)) * .12
    elif kind == 'Cord':
        value = .86 + .14 * (.5 + .5 * _fnp.cos(xx * math.tau * 58)) + rng.random((size, size)) * .025
    else:
        value = .90 + .05 * _fnp.sin(xx * math.tau * 70) * _fnp.sin(yy * math.tau * 70)
        value += rng.random((size, size)) * .04
    base = _fnp.array([int(color[i:i+2], 16) / 255 for i in (1, 3, 5)])
    rgba = _fnp.ones((size, size, 4), dtype=_fnp.float32)
    rgba[:, :, :3] = base[None, None, :] * _fnp.clip(value, 0, 1)[:, :, None]
    return _f_image(name, rgba)


def _f_dress_image():
    name = 'Friend_Rabbit_floral_weave'
    if bpy.data.images.get(name):
        return bpy.data.images[name]
    n = 512
    yy, xx = _fnp.mgrid[:n, :n] / n
    rgba = _fnp.ones((n, n, 4), dtype=_fnp.float32)
    cloth = _fnp.array([.91, .875, .79])
    weave = .014 * _fnp.sin(xx * math.tau * 180) + .012 * _fnp.sin(yy * math.tau * 180)
    # A quiet open lace grid sits below the larger embroidered flowers.
    lace = .032 * (_fnp.cos(xx * math.tau * 22) ** 12 + _fnp.cos(yy * math.tau * 22) ** 12)
    rgba[:, :, :3] = cloth[None, None, :] + (weave + lace)[:, :, None]
    for row in range(6):
        for col in range(7):
            cx = (col + .35 + .33 * (row % 2)) / 7
            cy = (row + .5) / 6
            x, y = xx - cx, yy - cy
            # Tiny sprig with two leaves and an embroidered five-petal rose.
            stem = (abs(x + y * .27) < .0018) & (y < -.005) & (y > -.040)
            leaf1 = ((x + .010) / .012) ** 2 + ((y + .024) / .005) ** 2 < 1
            leaf2 = ((x - .009) / .010) ** 2 + ((y + .033) / .005) ** 2 < 1
            rgba[stem | leaf1 | leaf2, :3] = [.48, .54, .40]
            for k in range(5):
                a = math.tau * k / 5
                petal = ((x - .009 * math.cos(a)) / .009) ** 2 + ((y - .009 * math.sin(a)) / .011) ** 2 < 1
                rgba[petal, :3] = [.76, .53 + .018 * (row % 2), .49]
            centre = (x / .006) ** 2 + (y / .006) ** 2 < 1
            rgba[centre, :3] = [.65, .44, .31]
    return _f_image(name, _fnp.clip(rgba, 0, 1))


def _f_mat(key, color, roughness=.88, normal=None, strength=.3, gloss=False, floral=False):
    key = 'Friend_' + key
    if key in MATS:
        return key
    material = bpy.data.materials.new(key)
    material.use_nodes = True
    material.diffuse_color = (*rgb(color), 1)
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb(color), 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Specular IOR Level'].default_value = .45 if gloss else .22
    shader.inputs['Coat Weight'].default_value = .48 if gloss else 0
    shader.inputs['Coat Roughness'].default_value = .12
    if normal:
        texture = material.node_tree.nodes.new('ShaderNodeTexImage')
        texture.name = 'Exportable woven normal'
        texture.image = _f_cloth_normal(normal)
        bump = material.node_tree.nodes.new('ShaderNodeNormalMap')
        bump.inputs['Strength'].default_value = strength
        material.node_tree.links.new(texture.outputs['Color'], bump.inputs['Color'])
        material.node_tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
        if not floral:
            color_texture = material.node_tree.nodes.new('ShaderNodeTexImage')
            color_texture.name = 'Exportable woven base color'
            color_texture.image = _f_cloth_color(normal, color)
            material.node_tree.links.new(color_texture.outputs['Color'], shader.inputs['Base Color'])
    if floral:
        texture = material.node_tree.nodes.new('ShaderNodeTexImage')
        texture.image = _f_dress_image()
        material.node_tree.links.new(texture.outputs['Color'], shader.inputs['Base Color'])
    MATS[key] = material
    return key


def _f_palette():
    return {
        'fur': _f_mat('Dog_charcoal_terry', '#25272B', normal='Terry', strength=.40),
        'nose': _f_mat('Dog_woven_nose', '#34363B', normal='Weave', strength=.27),
        'seam': _f_mat('Dog_sewn_thread', '#24262A'),
        'brown': _f_mat('Warm_glass_iris', '#493629', .18, gloss=True),
        'black': _f_mat('Black_glass_pupil', '#13151A', .10, gloss=True),
        'shine': _f_mat('Glass_catchlight', '#FFF5DE', .20),
        'cream': _f_mat('Rabbit_ivory_plush', '#F2E8D2', normal='Plush', strength=.22),
        'inner': _f_mat('Rabbit_inner_ear', '#E8DBC2', normal='Plush', strength=.18),
        'pink': _f_mat('Rabbit_pink_nose', '#C58C82', normal='Cord', strength=.16),
        'stitch': _f_mat('Rabbit_face_stitches', '#907866'),
        'cord': _f_mat('Rabbit_brown_corduroy', '#805549', normal='Cord', strength=.34),
        'ribbon': _f_mat('Rabbit_brown_ribbon', '#966D59', normal='Weave', strength=.24),
        'dress': _f_mat('Rabbit_flower_dress', '#F0E4CE', normal='Weave', strength=.24, floral=True),
        'hem': _f_mat('Rabbit_hem_thread', '#DACCAF'),
        'button': _f_mat('Rabbit_ivory_button', '#DDD0A2', .48),
        'hole': _f_mat('Rabbit_button_hole', '#806E4A'),
    }


def _f_mesh(name, verts, faces, uv, mat, parent):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    uvs = data.uv_layers.new(name='UVMap')
    for polygon in data.polygons:
        polygon.use_smooth = True
        for loop in polygon.loop_indices:
            uvs.data[loop].uv = uv[data.loops[loop].vertex_index]
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    finish(obj, name, mat, parent, True)
    obj['original_geometry'] = 'Reference-led sewn plush surface'
    return obj


def _f_sphere(name, centre, radii, mat, parent, shape=None, segments=36, rings=22, fuzz=0):
    verts, faces, uv = [], [], []
    for j in range(rings + 1):
        t = math.pi * j / rings
        for i in range(segments + 1):
            p = math.tau * i / segments
            nx, ny, nz = math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)
            w = 1 + fuzz * math.sin(t) * math.sin(p * 13 + t * 17) * math.sin(p * 7 - t * 11)
            point = (radii[0] * nx * w, radii[1] * ny * w, radii[2] * nz * w)
            if shape:
                point = shape(*point)
            verts.append(tuple(centre[k] + point[k] for k in range(3)))
            uv.append((3 * i / segments, 2 * j / rings))
    for j in range(rings):
        for i in range(segments):
            a = j * (segments + 1) + i
            faces.append((a, a + segments + 1, a + segments + 2, a + 1))
    return _f_mesh(name, verts, faces, uv, mat, parent)


def _f_sweep(name, stations, mat, parent, sides=18, steps=4):
    """Soft tapered sewn volumes, stations=(x,y,z,halfwidth,halfdepth).

    A Catmull-Rom centreline creates drooping ears and narrow organic limbs.
    Cross section side axis follows the path while its front stays towards -Y.
    """
    points = []
    for k in range(len(stations) - 1):
        a = _fnp.array(stations[max(0, k - 1)])
        b = _fnp.array(stations[k])
        c = _fnp.array(stations[k + 1])
        d = _fnp.array(stations[min(len(stations) - 1, k + 2)])
        for n in range(steps):
            t = n / steps
            points.append(.5 * ((2 * b) + (-a + c) * t + (2*a - 5*b + 4*c - d)*t*t + (-a + 3*b - 3*c + d)*t*t*t))
    points.append(_fnp.array(stations[-1]))
    verts, faces, uv = [], [], []
    for j, row in enumerate(points):
        centre = _FVector(row[:3])
        tangent = _FVector(points[min(j+1, len(points)-1)][:3] - points[max(0, j-1)][:3]).normalized()
        front = _FVector((0, -1, 0))
        side = tangent.cross(front).normalized()
        front = side.cross(tangent).normalized()
        for i in range(sides + 1):
            angle = math.tau * i / sides
            v = centre + side * math.cos(angle) * max(.001, row[3]) + front * math.sin(angle) * max(.001, row[4])
            verts.append(tuple(v)); uv.append((3 * i / sides, 2 * j / (len(points) - 1)))
    for j in range(len(points)-1):
        for i in range(sides):
            a = j * (sides + 1) + i
            faces.append((a, a + sides + 1, a + sides + 2, a + 1))
    faces.append(tuple(range(sides-1, -1, -1)))
    faces.append(tuple((len(points)-1)*(sides+1)+i for i in range(sides)))
    return _f_mesh(name, verts, faces, uv, mat, parent)


def _f_line(name, points, radius, mat, parent):
    # Low bevel resolution keeps stitching affordable in the delivered mesh.
    # Dense sampled hems already describe a smooth curve; do not subdivide every
    # sample eight more times. This retains their exact silhouette with 1/8 faces.
    if len(points) > 16:
        data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D'
        data.bevel_depth=radius;data.bevel_resolution=1;data.use_fill_caps=True
        closed=points[0]==points[-1] or (_FVector(points[0])-_FVector(points[-1])).length < .00001
        samples=points[:-1] if closed else points
        path=data.splines.new('POLY');path.points.add(len(samples)-1)
        for point,xyz in zip(path.points,samples):
            point.co=(*xyz,1)
        path.use_cyclic_u=closed
        obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True)
        bpy.context.view_layer.objects.active=obj;bpy.ops.object.convert(target='MESH')
        obj.select_set(False)
        return finish(obj,name,mat,parent,True)
    return tube(name, points, radius, mat, parent, res=1)


def _f_eye(name, side, centre, size, palette, parent):
    pivot = group(name + '_Eye_' + side, centre, parent)
    x, y, z = centre
    ellipsoid(name + '_Iris_' + side, (x, y, z), (size, size*.42, size*1.09), palette['brown'], pivot, seg=24, rings=14)
    ellipsoid(name + '_Pupil_' + side, (x, y-size*.27, z+size*.015), (size*.89, size*.33, size*.98), palette['black'], pivot, seg=24, rings=14)
    ellipsoid(name + '_Catchlight_' + side, (x-size*.25, y-size*.60, z+size*.42), (size*.13, size*.035, size*.16), palette['shine'], pivot, seg=12, rings=8)
    ellipsoid(name + '_Pinlight_' + side, (x+size*.29, y-size*.60, z-size*.19), (size*.045, size*.025, size*.055), palette['shine'], pivot, seg=10, rings=6)
    return pivot


def _f_finish_root(root, loc, scale, parent, species, height):
    if parent:
        root.parent = parent
    root.location = loc
    root.scale = (scale, scale, scale)
    root['friend'] = species
    root['front_axis'] = '-Y'
    root['reference_style'] = 'Warm matte sewn plush, original user reference'
    root['unit_height'] = height
    return root


def _f_dog_finish_cloth(obj, texture_scale=1.55):
    """Close UV-split seams without changing the authored silhouette or pivots."""
    import bmesh
    data = bmesh.new()
    data.from_mesh(obj.data)
    bmesh.ops.remove_doubles(data, verts=list(data.verts), dist=.000001)
    bmesh.ops.recalc_face_normals(data, faces=list(data.faces))
    data.to_mesh(obj.data)
    data.free()
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
        if polygon.material_index == 0:
            for index in polygon.loop_indices:
                obj.data.uv_layers.active.data[index].uv *= texture_scale
    obj.data.update()
    obj['cloth_construction'] = 'Welded closed plush shell; finer terry loops'
    return obj


def _f_dog_sweep(name, stations, mat, parent, sides=28):
    return _f_dog_finish_cloth(_f_sweep(name, stations, mat, parent, sides=sides, steps=5))


def _f_dog_surface_stitch(name, surface, points, mat, parent):
    """Seat the thread in the ear surface instead of floating a line in front."""
    samples = []
    for start, end in zip(points, points[1:]):
        for step in range(7):
            point = _FVector(start).lerp(_FVector(end), step / 7)
            hit, location, normal, _ = surface.ray_cast((point.x, -2, point.z), (0, 1, 0))
            if hit:
                samples.append(tuple(location + normal * .0003))
    hit, location, normal, _ = surface.ray_cast((points[-1][0], -2, points[-1][2]), (0, 1, 0))
    if hit:
        samples.append(tuple(location + normal * .0003))
    assert len(samples) >= 2, 'The ear seam must follow its cloth surface'
    return _f_line(name, samples, .0013, mat, parent)


def _f_dog_eye_material():
    """A small shared lens texture keeps the iris round at every LOD.

    The little soft catchlights are in the lens itself, so the WebGL scene's
    directional lights do not need an environment map to give the toy life.
    """
    key = 'Friend_Dog_glass_button'
    if key in MATS:
        return key
    size = 256
    yy, xx = _fnp.mgrid[:size, :size] / (size - 1) * 2 - 1
    radius = _fnp.sqrt(xx * xx + yy * yy)
    angle = _fnp.arctan2(yy, xx)
    iris = _fnp.array([73, 54, 41]) / 255
    pupil = _fnp.array([19, 21, 26]) / 255
    blend = .5 + .5 * _fnp.tanh((radius - .86) / .018)
    fibre = .96 + .04 * _fnp.sin(angle * 51 + radius * 18)
    rgba = _fnp.ones((size, size, 4), dtype=_fnp.float32)
    rgba[:, :, :3] = pupil[None, None, :] * (1 - blend[:, :, None])
    rgba[:, :, :3] += iris[None, None, :] * blend[:, :, None] * fibre[:, :, None]
    for x, y, rx, ry, opacity in [(-.26, .39, .085, .11, .58), (.27, -.20, .026, .034, .28)]:
        distance = _fnp.sqrt(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)
        mask = (.5 - .5 * _fnp.tanh((distance - .88) / .10)) * opacity
        rgba[:, :, :3] = rgba[:, :, :3] * (1 - mask[:, :, None]) + _fnp.array([1, .96, .87]) * mask[:, :, None]
    image = _f_image('Friend_Dog_glass_button_color', rgba)
    material_key = _f_mat('Dog_glass_button', '#FFFFFF', .34, gloss=True)
    material = MATS[material_key]
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Coat Weight'].default_value = .12
    shader.inputs['Specular IOR Level'].default_value = .22
    texture = material.node_tree.nodes.new('ShaderNodeTexImage')
    texture.image = image
    material.node_tree.links.new(texture.outputs['Color'], material.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return material_key


def _f_dog_eye(name, side, centre, size, palette, parent, surface):
    """One glass button seated against the actual curved cheek.

    Keep the original eye pivot and vertical blink axis. The shell's rim follows
    the cheek instead of leaving a flat disc hanging in front of the face.
    """
    pivot = group(name + '_Eye_' + side, centre, parent)
    hit, contact, normal, _ = surface.ray_cast((centre[0], -2, centre[2]), (0, 1, 0))
    assert hit, 'The glass eye must attach to the head surface'
    normal.normalize()
    across = _FVector((0, 0, 1)).cross(normal).normalized()
    up = normal.cross(across).normalized()
    segments, rings = 40, 24
    verts, uv, faces = [], [], []
    for row in range(rings + 1):
        theta = math.pi * row / rings
        radial = math.sin(theta)
        for index in range(segments + 1):
            angle = math.tau * index / segments
            x, z = radial * math.cos(angle), radial * math.sin(angle)
            plane = contact + across * (x * size) + up * (z * size * 1.09)
            found, skin, _, _ = surface.ray_cast(plane + normal, -normal)
            assert found, 'Every lens edge must be seated on cloth'
            point = skin + normal * (.001 + math.cos(theta) * size * .45)
            verts.append(tuple(point))
            uv.append(((x + 1) / 2, (z + 1) / 2))
    for row in range(rings):
        for index in range(segments):
            a = row * (segments + 1) + index
            faces.append((a, a + segments + 1, a + segments + 2, a + 1))
    eye = _f_mesh(name + '_GlassEye_' + side, verts, faces, uv, _f_dog_eye_material(), pivot)
    _f_dog_finish_cloth(eye, texture_scale=1)
    eye['eye_construction'] = 'Closed cheek-fitted glass lens; smooth iris and inset catchlights'
    return pivot


def _f_dog_face(name, p, parent):
    """One continuous sewn volume from the back of the skull to the nose tip.

    The fabric nose is a material region on the same welded surface, not a
    second oval laid over a snout sphere. Its join has continuous normals and
    profile tangents, including in the overhead view.
    """
    # y, centre-z, half-width, half-height. Last stations close the soft nose.
    control=[(.49,1.91,.002,.002),(.44,1.91,.25,.27),(.31,1.92,.45,.42),
        (.10,1.92,.565,.48),(-.10,1.89,.555,.47),(-.28,1.85,.505,.415),
        (-.44,1.81,.445,.36),(-.58,1.79,.387,.27),(-.69,1.79,.355,.245),
        (-.77,1.79,.33,.22),(-.85,1.79,.27,.18),(-.905,1.79,.17,.115),
        (-.935,1.79,.002,.002)]
    rows=[]
    for k in range(len(control)-1):
        a=_fnp.array(control[max(0,k-1)]);b=_fnp.array(control[k])
        c=_fnp.array(control[k+1]);d=_fnp.array(control[min(len(control)-1,k+2)])
        for j in range(5):
            t=j/5
            rows.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    rows.append(_fnp.array(control[-1]))
    seg=56;verts=[];uv=[];faces=[]
    for j,(y,z,rx,rz) in enumerate(rows):
        for i in range(seg+1):
            a=math.tau*i/seg
            # A little cheek padding and gathered cloth at the nose join keep
            # the original head envelope while avoiding a perfect lathed oval.
            cheek=.010*math.exp(-((y+.45)/.20)**2)*math.exp(-((math.sin(a)+.20)/.65)**2)
            gather=.0028*math.cos(a*12)*math.exp(-((y+.69)/.032)**2)
            verts.append(((max(.001,rx)+cheek+gather)*math.cos(a), y,
                z+(max(.001,rz)+gather)*math.sin(a)))
            uv.append((i/seg*3,j/(len(rows)-1)*2))
    for j in range(len(rows)-1):
        for i in range(seg):
            a=j*(seg+1)+i
            faces.append((a,a+1,a+seg+2,a+seg+1))
    faces.extend([tuple(range(seg-1,-1,-1)),tuple((len(rows)-1)*(seg+1)+i for i in range(seg))])
    obj=_f_mesh(name+'_HeadCloth',verts,faces,uv,p['fur'],parent)
    obj.data.materials.append(MATS[p['nose']])
    for polygon in obj.data.polygons:
        if polygon.center.y < -.69:
            polygon.material_index=1
            # The nose is cut from ordinary woven cloth, not concentric rings.
            # Give that material its own planar UVs while retaining shared
            # geometric positions and smooth normals at the sewn join.
            for loop in polygon.loop_indices:
                vertex=obj.data.vertices[obj.data.loops[loop].vertex_index].co
                obj.data.uv_layers.active.data[loop].uv=(vertex.x/.75+.5,(vertex.z-1.5)/.60)
    obj['nose_construction']='Single continuous head/snout surface; inset cloth material zone, no stacked plates'
    _f_dog_finish_cloth(obj, texture_scale=1.8)
    # A faint sewn join follows the exact shared ring, with no raised rim.
    seam=[]
    for i in range(97):
        a=math.tau*i/96
        cheek=.010*math.exp(-((-.69+.45)/.20)**2)*math.exp(-((math.sin(a)+.20)/.65)**2)
        gather=.0028*math.cos(a*12)
        seam.append(((.355+cheek+gather)*math.cos(a),-.6903,1.79+(.245+gather)*math.sin(a)))
    _f_line(name+'_NoseStitch',seam,.0013,p['seam'],parent)
    return obj


def make_dog(name='Dog', loc=(0, 0, 0), scale=1, parent=None):
    p = _f_palette()
    p['fur'] = _f_mat('Dog_fine_charcoal_terry', '#24262A', .91, normal='Terry', strength=.40)
    p['nose'] = _f_mat('Dog_soft_woven_nose', '#303239', .88, normal='Weave', strength=.20)
    root = group(name)
    body = group(name + '_Body', (0, 0, .90), root)
    _f_dog_sweep(name + '_Torso', [(0,.035,.35,.035,.035), (0,.035,.40,.16,.13),
        (0,.035,.53,.235,.17), (0,.03,.82,.26,.19), (0,.025,1.10,.265,.19),
        (0,.01,1.36,.235,.17), (0,0,1.52,.13,.11)], p['fur'], body)
    for side, sign in [('L', -1), ('R', 1)]:
        arm = group(name + '_Arm_' + side, (sign*.29, .015, 1.29), body)
        _f_dog_sweep(name + '_ArmCloth_' + side, [(sign*.14,.015,1.37,.045,.038),
            (sign*.23,.015,1.30,.095,.079), (sign*.29,-.005,1.23,.11,.086),
            (sign*.315,-.035,1.15,.108,.084), (sign*.33,-.065,1.08,.105,.083),
            (sign*.35,-.095,1.00,.112,.088), (sign*.36,-.115,.93,.115,.09),
            (sign*.36,-.125,.88,.094,.075), (sign*.36,-.125,.86,.06,.048),
            (sign*.36,-.125,.84,.002,.002)], p['fur'], arm)
        leg = group(name + '_Leg_' + side, (sign*.13,.015,.43), body)
        _f_dog_sweep(name + '_LegCloth_' + side, [(sign*.10,.02,.51,.05,.04),
            (sign*.135,.015,.44,.11,.10), (sign*.17,-.005,.33,.115,.11),
            (sign*.21,-.03,.225,.13,.14), (sign*.25,-.065,.15,.145,.16),
            (sign*.27,-.09,.105,.145,.155), (sign*.27,-.10,.055,.12,.14),
            (sign*.27,-.10,.02,.08,.10), (sign*.27,-.10,.012,.025,.035),
            (sign*.27,-.10,.005,.001,.001)], p['fur'], leg)
    tail = group(name + '_Tail', (0,.15,.78), body)
    _f_dog_sweep(name + '_TailCloth', [(0,.14,.78,.045,.045), (.025,.29,.72,.075,.07),
        (.03,.43,.76,.07,.07), (.025,.50,.85,.055,.055), (0,.48,.91,.002,.002)], p['fur'], tail)
    head = group(name + '_Head', (0,0,1.48), body)
    face = _f_dog_face(name,p,head)
    _f_dog_eye(name, 'L', (-.368,-.417,2.02), .125, p, head, face)
    _f_dog_eye(name, 'R', (.368,-.417,2.02), .125, p, head, face)
    for side, sign in [('L', -1), ('R', 1)]:
        ear = group(name + '_Ear_' + side, (sign*.46,.005,2.12), head)
        ear_cloth=_f_dog_sweep(name+'_EarCloth_'+side, [(sign*.44,.01,2.16,.055,.052),
            (sign*.53,-.02,2.07,.15,.08), (sign*.58,-.04,1.94,.17,.085),
            (sign*.60,-.07,1.78,.155,.08), (sign*.59,-.11,1.64,.12,.07),
            (sign*.57,-.14,1.56,.05,.035),(sign*.56,-.14,1.54,.003,.003)], p['fur'], ear, sides=28)
        _f_dog_surface_stitch(name+'_EarSeam_'+side, ear_cloth,
            [(sign*.58,-.12,2.02),(sign*.64,-.15,1.88),
             (sign*.63,-.17,1.70),(sign*.58,-.19,1.56)], p['seam'], ear)
    def shorten_muzzle(y):
        return y if y >= -.28 else -.28 + (y + .28) * .84
    for child in head.children_recursive:
        if child.type == 'EMPTY':
            child.location.y = shorten_muzzle(child.location.y)
        elif child.type == 'MESH':
            for vertex in child.data.vertices:
                vertex.co.y = shorten_muzzle(vertex.co.y)
    return _f_finish_root(root, loc, scale, parent, 'dog', 2.41)


def _f_dress(name, p, parent):
    # A sewn bodice and gathered skirt: elliptical silhouette, actual pleats.
    profile = [(.48,.40,.34),(.50,.49,.405),(.56,.52,.43),(.69,.50,.42),
        (.84,.445,.375),(.95,.355,.30),(1.01,.31,.285),(1.15,.335,.305),
        (1.31,.34,.30),(1.39,.265,.245)]
    verts, faces, uv = [], [], []
    seg = 96
    for row, (source_z, rx, ry) in enumerate(profile):
        z = 1.39 + (source_z - 1.39) * 1.10
        for i in range(seg+1):
            a = math.tau*i/seg
            gathered = (.022 if source_z<.95 else .007)*math.cos(a*16) + .006*math.cos(a*8+.4)
            verts.append(((rx+gathered)*math.cos(a), (ry+gathered*.7)*math.sin(a), z+.004*math.cos(a*16)))
            uv.append((i/seg, (source_z-.48)/.91))
    for row in range(len(profile)-1):
        for i in range(seg):
            a = row*(seg+1)+i
            faces.append((a,a+1,a+seg+2,a+seg+1))
    obj = _f_mesh(name+'_FloralDress', verts, faces, uv, p['dress'], parent)
    solid = obj.modifiers.new('Sewn cloth thickness', 'SOLIDIFY'); solid.thickness=.012
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=solid.name)
    for z, rx, ry in [(1.39+(.515-1.39)*1.10,.498,.412),(1.39+(.977-1.39)*1.10,.323,.292)]:
        pts=[]
        for i in range(65):
            a=math.tau*i/64; ripple=.014*math.cos(a*16) if z<.6 else .004*math.cos(a*16)
            pts.append(((rx+ripple)*math.cos(a),(ry+ripple*.7)*math.sin(a),z))
        _f_line(name+'_SewnHem',pts,.004,p['hem'],parent)
    return obj


def _f_collar_point(a,t):
    co,si=math.cos(a),math.sin(a)
    xi,yi=.26*co,.26*si
    if si<0:
        xo=.43*math.copysign(abs(co)**.5,co)
        yo=-.38*abs(si)**.5
    else:
        # The rear yoke follows the padded shoulders rather than forming stiff
        # square wings. Only the reference's front retains square lower corners.
        xo=(.43-.045*si)*math.copysign(abs(co)**(.5+.5*min(1,si*3)),co)
        yo=.35*si
    zi=1.447+.009*si
    zo=(1.205 if si<0 else 1.25)+.115*(1-abs(si)**.25)
    ease=.022*math.sin(math.pi*t)
    return (xi*(1-t)+xo*t+co*ease,yi*(1-t)+yo*t+si*ease,
        zi*(1-t)+zo*t+.009*math.sin(math.pi*t)*math.sin(a*4))


def _f_rabbit_collar(name,p,parent):
    """An open-neck cloth yoke: curved square front, shoulders and back joined.

    It drapes from the neck opening to the bodice and has 7mm cloth thickness.
    The two buttons are sewn onto the lower front corners of this same surface.
    """
    seg=80;rows=10;verts=[];uv=[];faces=[]
    for j in range(rows+1):
        for i in range(seg+1):
            point=_f_collar_point(math.tau*i/seg,j/rows)
            verts.append(point);uv.append((point[0]/.8+.5,(point[2]-1.2)/.25))
    for j in range(rows):
        for i in range(seg):
            a=j*(seg+1)+i;faces.append((a,a+seg+1,a+seg+2,a+1))
    collar=_f_mesh(name+'_ClothCollar',verts,faces,uv,p['cord'],parent)
    solid=collar.modifiers.new('Thin sewn collar cloth','SOLIDIFY');solid.thickness=.007
    bpy.context.view_layer.objects.active=collar;bpy.ops.object.modifier_apply(modifier=solid.name)
    for t in (.035,.965):
        _f_line(name+'_CollarStitch',[_f_collar_point(math.tau*i/80,t) for i in range(81)],.0022,p['ribbon'],parent)
    for sign in [-1,1]:
        a=-math.pi/2+sign*.65
        centre=_FVector(_f_collar_point(a,.90))
        across=(_FVector(_f_collar_point(a+.001,.90))-_FVector(_f_collar_point(a-.001,.90))).normalized()
        down=(_FVector(_f_collar_point(a,.91))-_FVector(_f_collar_point(a,.89))).normalized()
        normal=down.cross(across).normalized()
        if normal.y>0:normal=-normal
        centre+=normal*.011
        right=_FVector((1,0,0));right=(right-normal*right.dot(normal)).normalized()
        up=normal.cross(right).normalized()
        rotation=normal.to_track_quat('Z','Y').to_euler()
        cylinder(name+'_Button',tuple(centre),.058,.012,p['button'],parent,vertices=24,rot=rotation)
        face=centre+normal*.008
        torus(name+'_ButtonRim',tuple(face),.045,.003,p['hem'],parent,major=20,rot=rotation)
        for dx,dz in [(-.013,-.013),(.013,-.013),(-.013,.013),(.013,.013)]:
            point=face+right*dx+up*dz+normal*.002
            ellipsoid(name+'_ButtonHole',tuple(point),(.0055,.0055,.002),p['hole'],parent,seg=8,rings=6,rot=rotation)
        for diagonal in [-1,1]:
            points=[tuple(face+normal*.004+right*(k*.013)+up*(diagonal*k*.013)) for k in [-1,1]]
            _f_line(name+'_ButtonThread',points,.0018,p['hem'],parent)
    return collar


def _f_ribbon(name, points, widths, mat, parent):
    # Real open ribbon strips, with thickness and curved edges instead of ellipsoids.
    verts, faces, uv = [], [], []
    for j, point in enumerate(points):
        v = _FVector(point)
        tangent = _FVector(points[min(j+1,len(points)-1)])-_FVector(points[max(j-1,0)])
        side = tangent.cross(_FVector((0,-1,0))).normalized()
        for k in range(5):
            f = (k/4-.5)*2
            co = v + side*widths[j]*f + _FVector((0,-.018*(1-f*f),0))
            verts.append(tuple(co)); uv.append((k/4,j/(len(points)-1)))
    for j in range(len(points)-1):
        for k in range(4):
            a=j*5+k; faces.append((a,a+1,a+6,a+5))
    obj = _f_mesh(name,verts,faces,uv,mat,parent)
    mod=obj.modifiers.new('Ribbon cloth thickness','SOLIDIFY');mod.thickness=.009
    bpy.context.view_layer.objects.active=obj;bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def make_rabbit(name='Rabbit', loc=(0, 0, 0), scale=1, parent=None):
    p = _f_palette()
    root=group(name)
    body=group(name+'_Body',(0,0,.93),root)
    def padded(stations):
        return [(x,y,z,w*1.15,d*1.12) for x,y,z,w,d in stations]
    _f_sphere(name+'_Torso',(0,0,1.01),(.29,.255,.45),p['cream'],body,segments=28,rings=18)
    _f_sphere(name+'_SoftNeck',(0,0,1.43),(.235,.235,.20),p['cream'],body,segments=24,rings=16)
    _f_dress(name,p,body)
    for side,sign in [('L',-1),('R',1)]:
        leg=group(name+'_Leg_'+side,(sign*.19,.02,.55),body)
        _f_sweep(name+'_LegCloth_'+side,[(sign*.18,.025,.54,.13,.13),(sign*.20,.01,.35,.13,.14),
            (sign*.22,-.035,.17,.155,.18),(sign*.235,-.11,.11,.18,.24),
            (sign*.24,-.14,.06,.17,.21),(sign*.24,-.14,.025,.13,.16),
            (sign*.24,-.14,.005,.02,.02)],p['cream'],leg,sides=20)
        arm=group(name+'_Arm_'+side,(sign*.30,.01,1.28),body)
        if side=='R':
            _f_sweep(name+'_ArmCloth_'+side,padded([(.29,.015,1.30,.11,.12),(.39,-.09,1.23,.14,.14),
                (.49,-.19,1.14,.135,.14),(.56,-.27,1.09,.14,.15),
                (.57,-.30,1.04,.11,.115),(.56,-.30,1.00,.003,.003)]),p['cream'],arm,sides=20)
            _f_sweep(name+'_Sleeve_'+side,padded([(.18,.015,1.37,.08,.09),(.30,.0,1.30,.12,.13),
                (.38,-.075,1.23,.155,.155),(.44,-.13,1.14,.152,.15)]),p['dress'],arm,sides=20)
            grip=group(name+'_WateringCanGrip',(.57,-.42,1.10),arm)
            grip['attachment']='Align watering-can handle centre here; child prop may tilt independently'
            grip['local_axes']='Identity rest rotation: Three X right, Y up, Z front'
        else:
            _f_sweep(name+'_ArmCloth_'+side,padded([(sign*.29,.015,1.30,.11,.12),(sign*.39,-.02,1.23,.14,.14),
                (sign*.49,-.045,1.14,.135,.14),(sign*.56,-.065,1.02,.14,.15),
                (sign*.57,-.08,.93,.11,.115),(sign*.56,-.08,.90,.003,.003)]),p['cream'],arm,sides=20)
            _f_sweep(name+'_Sleeve_'+side,padded([(sign*.18,.015,1.37,.08,.09),(sign*.30,.01,1.30,.12,.13),(sign*.38,-.02,1.23,.155,.155),
                (sign*.44,-.035,1.14,.152,.15)]),p['dress'],arm,sides=20)
    _f_rabbit_collar(name,p,body)
    tail=group(name+'_Tail',(0,.30,.68),body)
    _f_sphere(name+'_CottonTail',(0,.43,.69),(.18,.17,.17),p['cream'],tail,segments=24,rings=16,fuzz=.02)
    head=group(name+'_Head',(0,0,1.43),body)
    _f_sphere(name+'_HeadCloth',(0,-.012,1.83),(.465,.43,.44),p['cream'],head,
        shape=lambda x,y,z:(x*(1-.06*z)*(1+.04*max(0,-z/.44)**2),y-.035*max(0,-z/.44),z),fuzz=.006)
    _f_eye(name,'L',(-.259,-.363,1.88),.052,p,head)
    _f_eye(name,'R',(.259,-.363,1.88),.052,p,head)
    nose=mesh(name+'_PinkNose',[(-.068,-.446,1.804),(.068,-.446,1.804),(0,-.460,1.727),
        (-.058,-.421,1.800),(.058,-.421,1.800),(0,-.434,1.738)],
        [(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],p['pink'],head,edge=.018)
    for i in range(-3,4):
        x=i*.013
        _f_line(name+'_NoseEmbroidery',[(x,-.462,1.792),(x*.72,-.470,1.756+abs(i)*.006)],.0018,p['pink'],head)
    _f_line(name+'_MouthLeft',[(0,-.450,1.668),(-.024,-.444,1.662),(-.052,-.436,1.686)],.0032,p['stitch'],head)
    _f_line(name+'_MouthRight',[(0,-.450,1.668),(.024,-.444,1.662),(.052,-.436,1.686)],.0032,p['stitch'],head)
    for side,sign in [('L',-1),('R',1)]:
        ear=group(name+'_Ear_'+side,(sign*.36,.015,2.08),head)
        stations=[(sign*.34,.02,2.095,.055,.04),(sign*.47,.045,2.045,.115,.065),
            (sign*.55,.055,1.82,.135,.07),(sign*.58,.045,1.52,.14,.07),
            (sign*.60,.015,1.20,.13,.065),(sign*.60,-.01,.90,.11,.055),
            (sign*.58,-.02,.72,.07,.04),(sign*.56,-.02,.68,.003,.003)]
        _f_sweep(name+'_EarCloth_'+side,stations,p['cream'],ear,sides=20)
        _f_sweep(name+'_EarLining_'+side,[(sign*.46,-.017,2.025,.035,.006),
            (sign*.54,-.016,1.82,.075,.009),(sign*.58,-.02,1.52,.073,.009),
            (sign*.60,-.035,1.22,.06,.009),(sign*.60,-.045,.95,.05,.008),
            (sign*.585,-.055,.76,.016,.005)],p['inner'],ear,sides=12)
    bow=group(name+'_Bow',(-.365,-.10,2.145),head)
    _f_ribbon(name+'_BowLoopLeft',[(-.365,-.12,2.145),(-.48,-.14,2.22),(-.57,-.12,2.275),
        (-.59,-.075,2.22),(-.51,-.06,2.18),(-.365,-.11,2.145)],[.03,.065,.07,.065,.055,.03],p['ribbon'],bow)
    _f_ribbon(name+'_BowLoopRight',[(-.365,-.12,2.145),(-.29,-.13,2.235),(-.24,-.11,2.31),
        (-.25,-.06,2.32),(-.32,-.055,2.22),(-.365,-.11,2.145)],[.025,.05,.06,.04,.035,.025],p['ribbon'],bow)
    _f_ribbon(name+'_BowTailLong',[(-.37,-.14,2.14),(-.43,-.15,2.02),(-.47,-.14,1.94),(-.49,-.12,1.91)],
        [.03,.05,.05,.048],p['ribbon'],bow)
    _f_ribbon(name+'_BowTailShort',[(-.36,-.14,2.14),(-.30,-.15,2.07),(-.27,-.13,2.025)],
        [.03,.046,.043],p['ribbon'],bow)
    box(name+'_BowKnot',(-.365,-.145,2.145),(.07,.07,.09),p['cord'],bow,w=.025,rot=(0,.25,-.25))
    leg_meshes=[obj for obj in root.children_recursive if obj.type=='MESH' and obj.name.startswith(name+'_LegCloth_')]
    lowest = min(vertex.co.z for obj in leg_meshes for vertex in obj.data.vertices)
    if lowest < .002:
        for obj in leg_meshes:
            for vertex in obj.data.vertices:
                vertex.co.z += .002 - lowest
    return _f_finish_root(root,loc,scale,parent,'rabbit',2.33)


def _pd_srgb(hex_color):
    return _fnp.array([int(hex_color[i:i+2], 16) / 255.0 for i in (1, 3, 5)], dtype=_fnp.float32)


def _pd_band_noise(size, seed, period):
    """Tileable smooth noise: white noise low-passed in frequency space, normalised to [0, 1]."""
    rng = _fnp.random.default_rng(seed)
    white = rng.standard_normal((size, size))
    fy = _fnp.fft.fftfreq(size)[:, None]
    fx = _fnp.fft.fftfreq(size)[None, :]
    sigma = 1.0 / max(1.0, period)
    field = _fnp.real(_fnp.fft.ifft2(_fnp.fft.fft2(white) * _fnp.exp(-(fx * fx + fy * fy) / (2 * sigma * sigma))))
    return (field - field.min()) / (field.max() - field.min() + 1e-9)


def _pd_normal_image(name, height, strength):
    dx = (_fnp.roll(height, -1, 1) - _fnp.roll(height, 1, 1)) * strength
    dy = (_fnp.roll(height, -1, 0) - _fnp.roll(height, 1, 0)) * strength
    normals = _fnp.stack((-dx, -dy, _fnp.ones_like(dx)), -1)
    normals /= _fnp.linalg.norm(normals, axis=-1, keepdims=True)
    rgba = _fnp.ones(height.shape + (4,), dtype=_fnp.float32)
    rgba[:, :, :3] = normals * .5 + .5
    return _f_image(name, rgba, True)


def _pd_textured_material(key, swatch, color_image, normal_image, normal_strength, roughness, specular,
                          sheen=None, coat=0.0):
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb(swatch), 1)
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Specular IOR Level'].default_value = specular
    if sheen:
        weight, tint, sheen_roughness = sheen
        bsdf.inputs['Sheen Weight'].default_value = weight
        bsdf.inputs['Sheen Tint'].default_value = (*rgb(tint), 1)
        bsdf.inputs['Sheen Roughness'].default_value = sheen_roughness
    if coat:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = .08
    color = mat.node_tree.nodes.new('ShaderNodeTexImage')
    color.image = color_image
    mat.node_tree.links.new(color.outputs['Color'], bsdf.inputs['Base Color'])
    if normal_image is not None:
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = normal_image
        nmap = mat.node_tree.nodes.new('ShaderNodeNormalMap')
        nmap.inputs['Strength'].default_value = normal_strength
        mat.node_tree.links.new(tex.outputs['Color'], nmap.inputs['Color'])
        mat.node_tree.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    MATS[key] = mat
    return key


def _pd_fur_material():
    """Short black velour pile with stray grey lint, as on the well-loved toy.

    A grey sheen lobe (KHR_materials_sheen) gives the soft velvet rim light the
    real fabric shows at grazing angles, without fur cards or hair systems.
    """
    key = 'Friend_PlushDog_sherpa_fur'
    if key in MATS:
        return key
    size = 256
    rng = _fnp.random.default_rng(20261201)
    pile = .55 * _pd_band_noise(size, 11, 2.2) + .30 * _pd_band_noise(size, 12, 6) + .15 * rng.random((size, size))
    pile = (pile - pile.min()) / (pile.max() - pile.min())
    lint = (rng.random((size, size)) > .9965).astype(_fnp.float64)
    lint = .6 * lint + .1 * (_fnp.roll(lint, 1, 0) + _fnp.roll(lint, -1, 0) + _fnp.roll(lint, 1, 1) + _fnp.roll(lint, -1, 1))
    normal = _pd_normal_image('Friend_PlushDog_velour_normal', pile + .6 * lint, 2.0)
    crevice, tip, fluff = _pd_srgb('#141519'), _pd_srgb('#2D2F35'), _pd_srgb('#6A6B70')
    t = (pile ** 1.15)[:, :, None]
    rgba = _fnp.ones((size, size, 4), dtype=_fnp.float32)
    col = crevice[None, None, :] * (1 - t) + tip[None, None, :] * t
    m = _fnp.clip(lint, 0, 1)[:, :, None] * .55
    rgba[:, :, :3] = _fnp.clip(col * (1 - m) + fluff[None, None, :] * m, 0, 1)
    color = _f_image('Friend_PlushDog_velour_color', rgba)
    return _pd_textured_material(key, '#24262B', color, normal, .55, .9, .2, sheen=(.7, '#6E7078', .45))


def _pd_nose_material():
    """Glossy black nylon cap with soft stuffing puckers and a fine twill."""
    key = 'Friend_PlushDog_taffeta_nose'
    if key in MATS:
        return key
    size = 256
    yy, xx = _fnp.mgrid[:size, :size] / size
    folds = _pd_band_noise(size, 41, 22)
    folds = 1 - _fnp.abs(folds * 2 - 1)
    twill = .5 + .5 * _fnp.sin((xx + yy) * math.tau * 96)
    normal = _pd_normal_image('Friend_PlushDog_nylon_normal', 1.1 * folds + .05 * twill, 1.0)
    rgba = _fnp.ones((size, size, 4), dtype=_fnp.float32)
    base = _pd_srgb('#1A1C21')
    rgba[:, :, :3] = _fnp.clip(base[None, None, :] * (.9 + .12 * folds + .05 * twill)[:, :, None], 0, 1)
    color = _f_image('Friend_PlushDog_nylon_color', rgba)
    return _pd_textured_material(key, '#1A1C21', color, normal, .2, .62, .3)


def _pd_weld_and_scale_uv(obj, uv_scale=1.0, merge_dist=1e-6):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=merge_dist)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    for poly in obj.data.polygons:
        poly.use_smooth = True
        if uv_scale != 1.0 and poly.material_index == 0:
            for li in poly.loop_indices:
                obj.data.uv_layers.active.data[li].uv *= uv_scale
    obj.data.update()
    obj['cloth_construction'] = 'Welded closed plush shell; short velour pile'
    return obj


def _pd_ellipsoid(P, centre, radii):
    """Quilez's bound for an ellipsoid distance; exact on the surface."""
    q = (P - _fnp.array(centre)) / _fnp.array(radii)
    k0 = _fnp.linalg.norm(q, axis=-1)
    k1 = _fnp.linalg.norm(q / _fnp.array(radii), axis=-1)
    return k0 * (k0 - 1.0) / _fnp.maximum(k1, 1e-9)


def _pd_smin(a, b, k):
    h = _fnp.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def _pd_sdf_loft(name, sdf, bbox, axis, down, rings, seg, mat, parent, seam=None, groove=None,
                 nose_mat=None, uv_density=2.6, nose_uv=None):
    """Mesh a smooth implicit volume as rings sliced perpendicular to `axis`.

    Each ring is found by bisection from that slice's interior centroid, so
    blended skull/snout/cheek volumes keep one welded, UV-mapped surface. When
    `seam` is given, a ring lies exactly on that plane and every face beyond it
    uses `nose_mat`, so the sewn cap ends on a real edge loop.
    """
    n = _fnp.array(axis, dtype=float); n /= _fnp.linalg.norm(n)
    e1 = _fnp.array(down, dtype=float); e1 -= n * e1.dot(n); e1 /= _fnp.linalg.norm(e1)
    e2 = _fnp.cross(n, e1)
    lo, hi = _fnp.array(bbox[0], dtype=float), _fnp.array(bbox[1], dtype=float)
    step = .011
    axes = [_fnp.arange(lo[i], hi[i] + step, step) for i in range(3)]
    grid = _fnp.stack(_fnp.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3)
    inside = grid[sdf(grid) < 0]
    assert len(inside) > 100, name + ' implicit volume is empty'
    s_all = inside @ n
    s_min, s_max = float(s_all.min()), float(s_all.max())
    nb = 160
    edges = _fnp.linspace(s_min, s_max, nb + 1)
    idx = _fnp.clip(_fnp.digitize(s_all, edges) - 1, 0, nb - 1)
    perp = inside - _fnp.outer(s_all, n)
    counts = _fnp.bincount(idx, minlength=nb)
    cent = _fnp.stack([_fnp.bincount(idx, perp[:, k], minlength=nb) for k in range(3)], -1)
    valid = counts > 0
    mids = .5 * (edges[:-1] + edges[1:])
    cent = cent[valid] / counts[valid][:, None]
    mids = mids[valid]

    def centroid(s):
        return _fnp.stack([_fnp.interp(s, mids, cent[:, k]) for k in range(3)], -1)

    u = _fnp.linspace(0, 1, rings + 1)[1:-1]
    s_rings = s_min + (s_max - s_min) * (1 - _fnp.cos(math.pi * u)) / 2
    seam_ring = None
    if seam is not None:
        s_seam = float(_fnp.array(seam).dot(n))
        seam_ring = int(_fnp.argmin(_fnp.abs(s_rings - s_seam)))
        s_rings[seam_ring] = s_seam
    origins = _fnp.outer(s_rings, n) + centroid(s_rings)
    angles = math.tau * _fnp.arange(seg + 1) / seg
    dirs = _fnp.outer(_fnp.cos(angles), e1) + _fnp.outer(_fnp.sin(angles), e2)
    R = len(s_rings)
    lo_r = _fnp.zeros((R, seg + 1))
    hi_r = _fnp.full((R, seg + 1), float(_fnp.linalg.norm(hi - lo)))
    for _ in range(40):
        mid = .5 * (lo_r + hi_r)
        P = origins[:, None, :] + dirs[None, :, :] * mid[..., None]
        out = sdf(P.reshape(-1, 3)).reshape(R, seg + 1) > 0
        hi_r = _fnp.where(out, mid, hi_r)
        lo_r = _fnp.where(out, lo_r, mid)
    radius = .5 * (lo_r + hi_r)
    if groove is not None and seam_ring is not None:
        depth, width = groove
        radius = radius - depth * _fnp.exp(-((s_rings - s_rings[seam_ring]) / width) ** 2)[:, None]
    ring_pts = origins[:, None, :] + dirs[None, :, :] * radius[..., None]

    def pole(origin, direction):
        a, b = 0.0, float(_fnp.linalg.norm(hi - lo))
        for _ in range(40):
            m = .5 * (a + b)
            if sdf((origin + direction * m)[None, :])[0] > 0:
                b = m
            else:
                a = m
        return origin + direction * .5 * (a + b)

    start = pole(origins[0], -n)
    end = pole(origins[-1], n)
    seg_len = _fnp.linalg.norm(_fnp.diff(ring_pts, axis=1), axis=-1)
    circ = seg_len.sum(1)
    repeats = _fnp.maximum(1, _fnp.round(circ * uv_density))
    u_ring = _fnp.concatenate([_fnp.zeros((R, 1)), _fnp.cumsum(seg_len, 1)], 1) / circ[:, None] * repeats[:, None]
    gaps = _fnp.linalg.norm(_fnp.diff(ring_pts, axis=0), axis=-1).mean(1)
    v_ring = _fnp.concatenate([[0], _fnp.cumsum(gaps)]) + float(_fnp.linalg.norm(ring_pts[0].mean(0) - start))
    v_end = v_ring[-1] + float(_fnp.linalg.norm(ring_pts[-1].mean(0) - end))
    verts, uv, faces = [], [], []
    for j in range(seg + 1):
        verts.append(tuple(start)); uv.append((u_ring[0, j], 0.0))
    base = len(verts)
    for i in range(R):
        for j in range(seg + 1):
            verts.append(tuple(ring_pts[i, j])); uv.append((u_ring[i, j], v_ring[i] * uv_density))
    tip = len(verts)
    for j in range(seg + 1):
        verts.append(tuple(end)); uv.append((u_ring[-1, j], v_end * uv_density))
    face_ring = []
    for j in range(seg):
        faces.append((j, base + j + 1, base + j)); face_ring.append(-1)
    for i in range(R - 1):
        for j in range(seg):
            a = base + i * (seg + 1) + j
            faces.append((a, a + 1, a + seg + 2, a + seg + 1)); face_ring.append(i)
    last = base + (R - 1) * (seg + 1)
    for j in range(seg):
        faces.append((last + j, last + j + 1, tip + j)); face_ring.append(R - 1)
    obj = _f_mesh(name, verts, faces, uv, mat, parent)
    if nose_mat is not None and seam_ring is not None:
        obj.data.materials.append(MATS[nose_mat])
        uv_layer = obj.data.uv_layers.active.data
        for poly, ring in zip(obj.data.polygons, face_ring):
            if ring >= seam_ring:
                poly.material_index = 1
                for li in poly.loop_indices:
                    co = _fnp.array(obj.data.vertices[obj.data.loops[li].vertex_index].co)
                    scale = nose_uv or 1.4
                    uv_layer[li].uv = (float(co.dot(e2)) * scale + .5, float(co.dot(e1)) * scale + .5)
    _pd_weld_and_scale_uv(obj)
    obj['construction'] = 'Single welded implicit plush volume'
    return obj, seam_ring


def _pd_limb(name, points, radii, mat, parent, sides=22, steps=5, flat=1.0, ref_axis=(0, 0, 1),
             uv_density=2.6, cap=(True, True)):
    """Soft stuffed tube along a Catmull-Rom path with rounded, stuffed ends."""
    pts, rad = [], []
    stations = [(*p, r) for p, r in zip(points, radii)]
    for k in range(len(stations) - 1):
        a = _fnp.array(stations[max(0, k - 1)], dtype=float)
        b = _fnp.array(stations[k], dtype=float)
        c = _fnp.array(stations[k + 1], dtype=float)
        d = _fnp.array(stations[min(len(stations) - 1, k + 2)], dtype=float)
        for s in range(steps):
            t = s / steps
            v = .5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
            pts.append(_FVector(v[:3])); rad.append(max(.004, float(v[3])))
    pts.append(_FVector(stations[-1][:3])); rad.append(float(stations[-1][3]))
    tangents = []
    for j in range(len(pts)):
        t = pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]
        tangents.append(t.normalized())
    caps = 6
    rows = []  # (centre, radius, tangent)
    if cap[0]:
        for k in range(caps, 0, -1):
            phi = math.pi / 2 * k / caps
            rows.append((pts[0] - tangents[0] * rad[0] * math.sin(phi), rad[0] * math.cos(phi), tangents[0]))
    rows += list(zip(pts, rad, tangents))
    if cap[1]:
        for k in range(1, caps + 1):
            phi = math.pi / 2 * k / caps
            rows.append((pts[-1] + tangents[-1] * rad[-1] * math.sin(phi), rad[-1] * math.cos(phi), tangents[-1]))
    ref = _FVector(ref_axis).normalized()
    side = None
    verts, uv, faces = [], [], []
    v_acc = 0.0
    for j, (centre, r, tangent) in enumerate(rows):
        if side is None:
            side = tangent.cross(ref)
            if side.length < 1e-4:
                side = tangent.cross(_FVector((1, 0, 0)))
            side.normalize()
        else:
            side = side - tangent * side.dot(tangent)
            side.normalize()
        up = side.cross(tangent).normalized()
        if j:
            v_acc += (centre - rows[j - 1][0]).length
        repeats = max(1, round(math.tau * r * uv_density)) if r > .01 else 1
        for i in range(sides + 1):
            a = math.tau * i / sides
            verts.append(tuple(centre + side * math.cos(a) * r * flat + up * math.sin(a) * r))
            uv.append((repeats * i / sides, v_acc * uv_density))
    for j in range(len(rows) - 1):
        for i in range(sides):
            a = j * (sides + 1) + i
            faces.append((a, a + sides + 1, a + sides + 2, a + 1))
    obj = _f_mesh(name, verts, faces, uv, mat, parent)
    return _pd_weld_and_scale_uv(obj, merge_dist=1e-5)


def _pd_torso_sdf(P):
    """One smooth pear, wider at the seat and narrowing to the neck.

    Blending separate seat/belly/chest volumes left a pinched waist, a belly
    bulge and a rear bump. The loft only needs a correct inside/outside sign.
    """
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    h = _fnp.clip((z - .02) / 1.0, 0, 1)
    rx = .235 - .08 * h
    ry = .205 - .06 * h
    yc = .05 - .02 * h
    return (x / rx) ** 2 + ((y - yc) / ry) ** 2 + ((z - .52) / .5) ** 2 - 1


# The host dog's neck pivot sits on this chest; the head is shown at this scale.
_PD_NECK = (0, .03, 1.0)
_PD_HEAD_SCALE = .9


def make_plush_dog(name='PlushDog', loc=(0, 0, 0), scale=1, parent=None, yaw=0):
    """A sitting twin of the host dog, modelled on Ferris's childhood toy.

    The head (face, glass eyes, ears and seams) has the host dog's shape, in
    this toy's body velour; only its nose zone wears the matte nylon cap fabric. The chubby sitting
    velour body, stubby arms, short legs and tail are this toy's own.
    """
    fur = _pd_fur_material()
    root = group(name)
    body = group(name + '_Body', (0, .05, .14), root)
    _pd_sdf_loft(name + '_Torso', _pd_torso_sdf, ((-.4, -.35, 0), (.4, .45, 1.1)), (0, 0, 1), (0, 1, 0),
                 34, 40, fur, body)

    for side, sign in [('L', -1), ('R', 1)]:
        arm = group(name + '_Arm_' + side, (sign * .17, -.03, .9), body)
        _pd_limb(name + '_ArmCloth_' + side,
                 [(sign * .15, -.01, .92), (sign * .23, -.09, .84), (sign * .275, -.17, .74), (sign * .285, -.21, .68)],
                 [.075, .088, .092, .096], fur, arm, sides=22, ref_axis=(0, -1, 0))
        leg = group(name + '_Leg_' + side, (sign * .12, 0, .16), body)
        _pd_limb(name + '_LegCloth_' + side,
                 [(sign * .12, .0, .16), (sign * .145, -.15, .115), (sign * .155, -.25, .11)],
                 [.1, .1, .11], fur, leg, sides=24, ref_axis=(1, 0, 0))

    tail = group(name + '_Tail', (0, .24, .27), body)
    _pd_limb(name + '_TailCloth', [(0, .22, .27), (0, .38, .3), (.015, .5, .37), (.03, .56, .45)],
             [.05, .056, .052, .048], fur, tail, sides=18, ref_axis=(1, 0, 0))

    # Author the head exactly as make_dog does, around the same neck pivot,
    # then seat that pivot on this body. Children keep their pivot-relative
    # placement, so eyes, ears and seams stay where the host dog has them.
    p = _f_palette()
    # Head and ears are cut from the same velour as the body; only the nose differs.
    p['fur'] = fur
    p['nose'] = _pd_nose_material()
    head = group(name + '_Head', (0, 0, 1.48), body)
    face = _f_dog_face(name, p, head)
    _f_dog_eye(name, 'L', (-.368, -.417, 2.02), .125, p, head, face)
    _f_dog_eye(name, 'R', (.368, -.417, 2.02), .125, p, head, face)
    for side, sign in [('L', -1), ('R', 1)]:
        ear = group(name + '_Ear_' + side, (sign * .46, .005, 2.12), head)
        ear_cloth = _f_dog_sweep(name + '_EarCloth_' + side, [(sign * .44, .01, 2.16, .055, .052),
            (sign * .53, -.02, 2.07, .15, .08), (sign * .58, -.04, 1.94, .17, .085),
            (sign * .60, -.07, 1.78, .155, .08), (sign * .59, -.11, 1.64, .12, .07),
            (sign * .57, -.14, 1.56, .05, .035), (sign * .56, -.14, 1.54, .003, .003)], p['fur'], ear, sides=28)
        _f_dog_surface_stitch(name + '_EarSeam_' + side, ear_cloth,
            [(sign * .58, -.12, 2.02), (sign * .64, -.15, 1.88),
             (sign * .63, -.17, 1.70), (sign * .58, -.19, 1.56)], p['seam'], ear)

    def shorten_muzzle(y):
        return y if y >= -.28 else -.28 + (y + .28) * .84
    for child in head.children_recursive:
        if child.type == 'EMPTY':
            child.location.y = shorten_muzzle(child.location.y)
        elif child.type == 'MESH':
            for vertex in child.data.vertices:
                vertex.co.y = shorten_muzzle(vertex.co.y)
    bpy.context.view_layer.update()
    head.matrix_world = _FMatrix.Translation(_PD_NECK) @ _FMatrix.Scale(_PD_HEAD_SCALE, 4)

    out = _f_finish_root(root, loc, scale, parent, 'plush_dog', _PD_NECK[2] + (2.41 - 1.48) * _PD_HEAD_SCALE)
    if yaw:
        out.rotation_euler = (0, 0, yaw)
    return out
