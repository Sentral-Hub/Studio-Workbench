"""Square covers made from the pinned kit geometry on GitHub Actions."""
import numpy as np
from PIL import Image, ImageFilter, ImageFont, ImageDraw, ImageColor
from math import radians, sin, cos

dest = Path('build/covers')
dest.mkdir(exist_ok=True)
ctx, program = renderer['ctx'], renderer['program']
def render_group(rows, yaw, pitch):
    xyz, rgb = [], []
    for key, x, y, z, angle, *_ in rows:
        a = radians(angle)
        rot = np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
        p,n,c = renderer['meshes'][key]
        xyz.append(p@rot+[x,y,z])
        normal=n@rot
        light=.56+.55*np.maximum(normal@[-.48,.78,.39],0)+.14*normal[:,1]
        rgb.append(np.clip(1.055*(c*light[:,None])**(1/2.4)-.055,0,1))
    p=np.vstack(xyz)
    a,b=radians(yaw),radians(pitch)
    v=p@np.array([[cos(a),0,-sin(a)],[-sin(a)*sin(b),cos(b),-cos(a)*sin(b)],
                   [-sin(a)*cos(b),-sin(b),-cos(a)*cos(b)]]).T
    v-=(v.min(0)+v.max(0))/2
    v[:,:2]*=.98/abs(v[:,:2]).max()
    v[:,2]/=abs(v[:,2]).max()+1
    buf=ctx.buffer(np.hstack((v,np.vstack(rgb))).astype('f4').tobytes())
    vao=ctx.simple_vertex_array(program,buf,'point','colour')
    fb=ctx.simple_framebuffer((2400,2400),components=4)
    fb.use()
    fb.clear(0,0,0,0)
    vao.render()
    img=Image.frombytes('RGBA',fb.size,fb.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    for obj in (buf,vao,fb): obj.release()
    return img.crop(img.getbbox())

# Main subject, left and right accents. Preserve scale within each assembly.
art = {
 'Fishing Wharf':('103453','68ddd4',['*']),
 'Harbor Bakery':('672843','ffc684',['counter awning','oven','cart']),
 'Pottery Workshop':('293252','82c6ca',['kiln','wheel stool','drying']),
 'Market Garden':('154342','d6e98b',['beanwalk','terrace','watercart']),
 'Cacao Orchard':('153e36','c8df76',['cacao','plantain','platform']),
 'Cacao Drying Yard':('733848','ffcf79',['dryer cover','stair','basket']),
 'Maple Sugar Camp':('5d2430','ffb357',['tap pail','sled','arch']),
 'Trained Fruit Orchard':('1b4941','deec95',['arch','fan','tier']),
 'Parcel Depot':('103e54','80dacc',['feed weigh diverter gate slide bin','clerk','runner']),
 'Night Train Dining':('302247','d99689',['booth linen lamp','trolley','hatch']),
 'Night Train Sleeper':('171a48','988acd',['sleeper steps','basin','rack']),
 'Clockmaker Toy Shop':('46234e','eba786',['bear','bench','tiers']),
}
sheet=Image.new('RGB',(1200,900))
for index,(name,(dark,bright,groups)) in enumerate(art.items()):
    y,x=np.mgrid[0:1024,0:1024]/1024
    mix=np.clip(1.14-1.29*np.hypot((x-.48)*.85,y-.77),0,1)[...,None]
    col=lambda h:np.array(ImageColor.getrgb('#'+h))
    canvas=Image.fromarray(((1-mix)*col(dark)+mix*col(bright)).astype('uint8'))
    d=ImageDraw.Draw(canvas)
    def label(t,cy,size,fill):
        while True:
            font=ImageFont.truetype('/usr/share/fonts/truetype/lato/Lato-Black.ttf',size)
            if d.textlength(t,font=font)<920: break
            size-=2
        d.text((512,cy),t,font=font,anchor='mm',fill=fill)
    label(name,114,118,'#fff8e7')
    label('S T A R T E R   K I T',219,38,'#fff3d0')
    for start in (246,696): d.rounded_rectangle((start,218,start+82,222),2,fill='#fff3d0')
    for i,group in enumerate(groups):
        if group=='*':
            rows=renderer['study'](True)
            box=(512,611,948,678,28,38)
        else:
            rows=[r for r in plans[name]['rows'] if r[0].split('.')[1] in group.split()]
            box=[(526,543,702,543,22,24),(213,745,378,365,24,26),(813,742,341,348,-24,24)][i]
        cx,cy,w,h,yaw,pitch=box
        if group in ('basin','hatch'):
            yaw+=180
        if group=='*':
            pitch=43
        img=render_group(rows,yaw,pitch)
        img.thumbnail((w,h),Image.Resampling.LANCZOS)
        iw,ih=img.size
        left,top=cx-iw//2,cy-ih//2
        shadow=Image.new('L',canvas.size)
        ImageDraw.Draw(shadow).ellipse((left+6,top+ih*.81,left+iw+12,top+ih*1.04),fill=112)
        canvas.paste('#211329',(0,0,1024,1024),shadow.filter(ImageFilter.GaussianBlur(18)))
        canvas.paste(img,(left,top),img)
    canvas.save(dest/(name+'.png'))
    sheet.paste(canvas.resize((300,300),Image.Resampling.LANCZOS),(index%4*300,index//4*300))
sheet.save(dest/'review.jpg',quality=95)

