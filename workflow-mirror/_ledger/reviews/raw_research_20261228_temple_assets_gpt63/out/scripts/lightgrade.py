if kind=='master':
    night=o['night']
    s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.115 if night else .47
    sun=bpy.data.objects['斜日']
    sun.data.energy=.88 if night else 6.4
    sun.data.color=(.31,.54,1.) if night else (1.,.764,.46)
    s.view_settings.exposure=-.33 if night else .26
    if night:
        s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.057
        s.view_settings.exposure=.01
    if o['unit']=='EXT-00':s.view_settings.exposure=.12

