"""Square covers made from the pinned kit geometry on GitHub Actions."""
import numpy as np
from PIL import Image, ImageFilter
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
        light=.47+.68*np.maximum(normal@[-.54,.67,.50],0)+.13*normal[:,1]+.19*np.maximum(normal@[.7,.2,-.6],0)
        rgb.append(np.clip(1.055*(c*light[:,None])**(1/2.4)-.055,0,1))
    p=np.vstack(xyz)
    a,b=radians(yaw),radians(pitch)
    camera=np.array([[cos(a),0,-sin(a)],[-sin(a)*sin(b),cos(b),-cos(a)*sin(b)],
                     [-sin(a)*cos(b),-sin(b),-cos(a)*cos(b)]]).T
    v=p@camera
    center=(v.min(0)+v.max(0))/2
    zoom=.906/abs(v[:,:2]-center[:2]).max()
    fb=ctx.simple_framebuffer((2560,2560),components=4)
    fb.use()
    def draw(points):
        view=points@camera-center
        view[:,:2]*=zoom
        view[:,2]/=abs(view[:,2]).max()+1
        buf=ctx.buffer(np.hstack((view,np.vstack(rgb))).astype('f4').tobytes())
        vao=ctx.simple_vertex_array(program,buf,'point','colour')
        fb.clear(0,0,0,0)
        vao.render()
        img=Image.frombytes('RGBA',fb.size,fb.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        vao.release()
        buf.release()
        return img.resize((1024,1024),Image.Resampling.LANCZOS)
    surface=Image.new('RGB',(1024,1024),'#dce3e6')
    for shift,blur,weight in ((.28,19,.21),(.03,6,.22)):
        shadow=p.copy()
        height=shadow[:,1]-shadow[:,1].min()
        shadow[:,0]+=shift*height
        shadow[:,2]-=shift*height
        shadow[:,1]=shadow[:,1].min()
        mask=draw(shadow).getchannel('A').filter(ImageFilter.GaussianBlur(blur))
        surface.paste('#182433',(0,0,1024,1024),mask.point(lambda x:x*weight))
    model=draw(p)
    surface.paste(model,(0,0),model)
    fb.release()
    return surface

# A single camera and scale per view. Keep transforms from the shipped layout.
views=[
 ('Fishing Wharf','*',32,39),
 ('Harbor Bakery','counter awning',-30,18),
 ('Pottery Workshop','kiln',32,23),
 ('Market Garden','beanwalk',32,21),
 ('Cacao Orchard','cacao',-23,12),
 ('Cacao Drying Yard','dryer cover',26,27),
 ('Maple Sugar Camp','tap pail',-32,14),
 ('Trained Fruit Orchard','fan',-26,18),
 ('Parcel Depot','feed weigh diverter gate slide bin clerk runner',32,36),
 ('Night Train Dining','booth linen lamp',31,27),
 ('Night Train Sleeper','sleeper steps',-32,19),
 ('Clockmaker Toy Shop','bear',24,17),
]
sheet=Image.new('RGB',(1215,910),'white')
for i,(name,keys,yaw,pitch) in enumerate(views):
    rows=renderer['study'](True) if keys=='*' else [
        r for r in plans[name]['rows'] if r[0].split('.')[1] in keys.split()]
    img=render_group(rows,yaw,pitch)
    img.save(dest/(name+'.png'))
    sheet.paste(img.resize((300,300),Image.Resampling.LANCZOS),(i%4*305,i//4*305))
sheet.save(dest/'review.jpg',quality=96)

