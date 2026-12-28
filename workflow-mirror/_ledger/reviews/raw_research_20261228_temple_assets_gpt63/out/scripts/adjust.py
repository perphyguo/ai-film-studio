def aim(key,p,t,lens):
    o=bpy.data.objects[key];o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
aim('EXT_03_上方佛殿',(3.15,5.77,2.97),(0,38,8.47),26)
aim('EXT_11_西厢崔寓_书院闲阶',(-32.1,77.48,6.44),(-37,89,2.87),23)

