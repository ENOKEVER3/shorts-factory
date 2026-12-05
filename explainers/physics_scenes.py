"""Original schematic physics models, loaded only by the optional Blender generator.

No imports of bpy at module scope: tests and posting need no Blender installation.
Geometry, timing and deformation are illustrative, not simulation results.
"""
import math

SCENES = ('mars_entry', 'earth_dynamo', 'submarine_pressure')


def hull_radius(progress: float) -> float:
    """Exaggerated elastic deformation, never a depth/failure prediction."""
    if not 0 <= progress <= 1:
        raise ValueError('Progress must be between zero and one')
    return 1 - .06 * progress


def convection_position(phase: float, angle: float) -> tuple:
    """Closed flow path entirely in the schematic liquid outer-core layer."""
    radius = 1.25 + .25 * math.sin(phase)
    return (radius * math.cos(angle), radius * math.sin(angle), .45 * math.cos(phase))


def build(scene_name, sphere, key, material):
    import bpy
    from mathutils import Vector
    if scene_name not in SCENES:
        raise ValueError('Unsupported physics scene')
    metal = material('Pressure structure', (.28, .36, .42), .65)
    warm = material('Thermal schematic', (.85, .23, .035))
    flow = material('Flow and field schematic', (.07, .65, .8), .15)
    pale = material('Interior structure', (.72, .78, .8))

    def curve(name, points, mat, width=.035):
        data = bpy.data.curves.new(name, 'CURVE')
        data.dimensions = '3D'; data.bevel_depth = width; data.bevel_resolution = 3
        spline = data.splines.new('POLY'); spline.points.add(len(points) - 1)
        for target, source in zip(spline.points, points):
            target.co = (*source, 1)
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj); data.materials.append(mat)
        return obj

    def arrow(name, start, end, mat):
        delta = Vector(end) - Vector(start)
        curve(name + ' shaft', [start, end], mat, .028)
        bpy.ops.mesh.primitive_cone_add(radius1=.11, radius2=0, depth=.28,
                                       location=Vector(end) - delta.normalized() * .14)
        obj = bpy.context.object; obj.name = name
        obj.rotation_euler = delta.to_track_quat('Z', 'Y').to_euler()
        obj.data.materials.append(mat)

    def shell(name, radius, mat):
        # Remove the front hemisphere facing the fixed camera; solid cut faces reveal layers.
        vertices, faces = [], []
        rows, cols = 32, 48
        for i in range(rows + 1):
            theta = math.pi * i / rows
            for j in range(cols + 1):
                phi = math.pi * j / cols
                vertices.append((radius * math.sin(theta) * math.cos(phi),
                                 radius * math.sin(theta) * math.sin(phi),
                                 radius * math.cos(theta)))
        for i in range(rows):
            for j in range(cols):
                a = i * (cols + 1) + j
                faces.append((a, a + 1, a + cols + 2, a + cols + 1))
        mesh = bpy.data.meshes.new(name); mesh.from_pydata(vertices, [], faces); mesh.update()
        obj = bpy.data.objects.new(name, mesh); bpy.context.collection.objects.link(obj)
        mesh.materials.append(mat)
        for polygon in mesh.polygons:
            polygon.use_smooth = True
        return obj

    if scene_name == 'mars_entry':
        # Axisymmetric generic aeroshell, NOT a Perseverance CAD reconstruction.
        shield = sphere('Generic blunt heat shield', (0, 0, -.3), (1.7, 1.7, .38), metal)
        sphere('Protected generic capsule', (0, 0, .3), (1.2, 1.2, .75), pale)
        for y in [-1, -.5, 0, .5, 1]:
            points = [(x / 20, y, -.65 - .75 * (1 - (x / 40) ** 2)) for x in range(-40, 41)]
            curve('Detached bow-shock schematic', points, warm, .025)
        for i in range(12):
            angle = i * math.tau / 12
            x, y = 1.9 * math.cos(angle), 1.9 * math.sin(angle)
            obj = sphere('Incoming gas marker', (x, y, -2.7), (.06, .06, .12), flow)
            for frame in range(1, 121, 3):
                key(obj, frame, location=(x, y, -2.7 + ((frame - 1 + i * 3) % 40) / 39 * 2.5))
            arrow('Gas diverted around shield', (x, y, -.9), (x * 1.25, y * 1.25, .25), flow)
        key(shield, 1, scale=(1.7, 1.7, .38)); key(shield, 120, scale=(1.7, 1.7, .38))
        title = 'MARS ENTRY\nShock-heated gas • protective shield'
    elif scene_name == 'earth_dynamo':
        shell('Schematic crust', 2.1, material('Crust', (.12, .4, .46)))
        shell('Solid mantle schematic', 1.95, material('Mantle', (.5, .24, .08)))
        shell('Liquid outer core cutaway', 1.65, warm)
        sphere('Solid inner core', (0, 0, 0), (.65, .65, .65), pale)
        for i in range(10):
            angle = math.pi + (i + .5) * math.pi / 10
            phase = math.tau * i / 10
            obj = sphere('Conducting liquid flow marker', convection_position(phase, angle), (.07,) * 3, flow)
            for frame in range(1, 121, 4):
                key(obj, frame, location=convection_position(phase + math.tau * (frame - 1) / 119, angle))
            key(obj, 120, location=convection_position(phase, angle))
        for sign in [-1, 1]:
            points = [(sign * (1.0 + 1.8 * math.sin(math.pi * i / 60)), -.05,
                       2.4 * math.cos(math.pi * i / 60)) for i in range(61)]
            curve('Schematic magnetic field line', points, flow)
        title = 'EARTH GEODYNAMO\nConducting liquid flow • schematic field'
    else:
        hull = sphere('Generic pressure hull', (0, 0, 0), (2.6, .9, .9), metal)
        for x in [-1.7, -.85, 0, .85, 1.7]:
            radius = .9 * math.sqrt(1 - (x / 2.6) ** 2) + .02
            points = [(x, radius * math.cos(math.tau * i / 60), radius * math.sin(math.tau * i / 60))
                      for i in range(61)]
            rib = curve('Reinforcement ring', points, pale, .04)
            key(rib, 1, scale=(1, 1, 1)); key(rib, 120, scale=(1, hull_radius(1), hull_radius(1)))
        key(hull, 1, scale=(2.6, .9, .9))
        key(hull, 120, scale=(2.6, .9 * hull_radius(1), .9 * hull_radius(1)))
        for x in [-1.4, 0, 1.4]:
            for angle in [0, math.pi / 2, math.pi, 3 * math.pi / 2]:
                start = (x, 1.8 * math.cos(angle), 1.8 * math.sin(angle))
                end = (x, 1.06 * math.cos(angle), 1.06 * math.sin(angle))
                arrow('External pressure acts inward', start, end, flow)
        title = 'SUBMARINE PRESSURE\nDeformation exaggerated • no failure-depth model'
    return title