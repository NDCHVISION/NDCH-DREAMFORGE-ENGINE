import sys,json; from kit2 import *; import bag
class Mara(Base):
    N=240
    def build(s):
        s.R=bag.build(); s.setd()
    def setd(s):
        col=s.col; D=s.D={}; W=dict(wood=wood_mat('wood_bench',(.42,.235,.10)),dark=wood_mat('wood_dark',(.20,.105,.050)),wall=paint('paint_plaster',(.44,.36,.255),rough=.8,var=.10,fp=.5),steel=paint('paint_iron',(.05,.055,.06),rough=.4),enamel=paint('paint_enamel',(.045,.13,.17),rough=.18,bump=.15,var=.05),cream=paint('paint_rim',(.75,.68,.52),rough=.3,bump=.2,var=.04)); D['M']=W
        for i in range(5): bx('plank%d'%i,(0,-1.02+.62*i,-.05),(3.4,.300,.05),W['wood'],None,1,0,.012,.03)
        bx('apron',(0,-1.355,-.575),(3.4,.05,.50),W['dark'],None,1,0,.012,.03); bx('apron2',(0,-1.36,-1.70),(3.4,.05,.55),W['dark'],None,2,0,.012,.03)
        bx('wall',(0,3.0,2.2),(6,.1,3.4),W['wall'],None,2,0,.01,.1)
        for z in(1.05,2.05,3.05): bx('shelf',(0,2.62,z),(3.6,.34,.040),W['dark'],None,3,0,.01,.03)
        rg=np.random.default_rng(8); cols=[(.105,.098,.040),(.27,.185,.085),(.30,.075,.030),(.045,.075,.095),(.42,.31,.17),(.055,.052,.045),(.50,.20,.035)]; mats=[canvas_mat('cloth_roll%d'%i,c,.75,3,.15,.8,.2) for i,c in enumerate(cols)]
        for lv,z in enumerate((1.09,2.09)):
            x=-2.7
            while x<2.7:
                r=rg.uniform(.15,.24); m=mats[rg.integers(7)]
                a=np.linspace(0,2*math.pi*5,160); rr=r*(1-.13*a/(2*math.pi)); C=np.stack([rr*np.cos(a),np.zeros_like(a),rr*np.sin(a)],1); v,f=ribbon(C,(0,1,0),1.0,.022*r/.2); o=obj('roll',v,f,m); o.location=(x+r,2.75+rg.uniform(-.06,.06),z+r); o.rotation_euler=(0,rg.uniform(0,6),0); x+=2*r+rg.uniform(.0,.06)
        # spools on the bench
        tc=[(.82,.60,.30),(.50,.10,.03),(.10,.16,.20),(.70,.62,.48)]
        for i,(x,y) in enumerate(((-1.12,.55),(-.98,1.0),(1.20,.75),(1.02,1.22),(-1.42,.95))):
            e=empty('sp',None,(x,y,0)); lathe('spw',[(0,0),(.12,0),(.13,.02),(.10,.05),(.06,.06),(.06,.36),(.10,.37),(.13,.40),(.12,.42),(0,.42)],W['wood'],e,seg=32); z=np.linspace(.065,.355,58); pr=[(.0,.062)]+[(.105+.004*(k%2),q) for k,q in enumerate(z)]+[(0,.358)]; lathe('spt',pr,clay_mat('thread%d'%i,tc[i%4],.6,0,.2,.05),e,seg=32)
        # enamel jug that does the raining
        j=D['jug']=empty('JUG'); lathe('jb',[(0,0),(.20,0),(.225,.03),(.235,.25),(.215,.42),(.165,.52),(.160,.56),(.185,.62),(.175,.62),(.150,.56),(.155,.52),(.20,.42),(.215,.25),(.205,.05),(0,.04)],W['enamel'],j,wob=.004); lathe('jr',[(.176,.612),(.190,.612),(.192,.628),(.176,.628)],W['cream'],j)
        C=bez([(.17,0,.50),(.46,0,.60),(.46,0,.18),(.22,0,.16)],30); v,f=ribbon(C,(0,1,0),.055,.026); obj('jh',v,f,W['enamel'],j); C=bez([(-.14,0,.50),(-.20,0,.60),(-.25,0,.64)],12); v,f=ribbon(C,(0,1,0),.10,.016); obj('js',v,f,W['enamel'],j)
        import peppr; g=peppr.thin('water',.42,1.0,(.90,.97,1.0)); gs=bpy.data.materials.new('stream'); gs.use_nodes=True; N=gs.node_tree.nodes; L=gs.node_tree.links; pb=N['Principled BSDF']; pb.inputs['Base Color'].default_value=(.80,.92,.97,1); pb.inputs['Roughness'].default_value=.06; pb.inputs['Coat Weight'].default_value=1; pb.inputs['Specular IOR Level'].default_value=.8; tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.30; ma=N.new('ShaderNodeMath'); ma.operation='ADD'; ma.inputs[1].default_value=.13; L.new(lw.outputs['Fresnel'],ma.inputs[0]); L.new(ma.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(pb.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs[0]); D['stream']=obj('stream',V([[0,0,0],[.1,0,0],[0,0,.1]]),[(0,1,2)],gs); D['water']=obj('water',V([[0,0,0],[.1,0,0],[0,0,.1]]),[(0,1,2)],g); D['bead']=obj('bead',V([[0,0,0],[.1,0,0],[0,0,.1]]),[(0,1,2)],g,s.R['body'])
        # drops that stay: rolled clear beads on the canvas
        rg=np.random.default_rng(12); S=s.R['surf']; D['stay']=[]
        while len(D['stay'])<120:
            x,z=rg.uniform(-.58,.58),rg.uniform(.80,1.66); 
            if abs(z-bag.zc(x))<.21 and abs(x)<.52: continue
            if min((x-.225)**2+(z-1.375)**2,(x+.225)**2+(z-1.375)**2)<.031 or (abs(z-1.585)<.07 and .08<abs(x)<.37): continue
            D['stay'].append((S.on(x,z,.004),rg.uniform(.008,.019),rg.uniform(0,1)))
        area('key',(-3.2,-2.6,3.6),(0,-.1,1.0),330,.9,(1,.80,.56),col); area('fill',(3.2,-3.4,1.5),(0,0,1.0),70,2.4,(.62,.76,1),col); area('rim',(2.3,1.9,2.9),(0,0,1.2),210,.8,(1,.70,.40),col); area('front',(.2,-4.2,2.2),(0,-.3,1.2),26,.6,(1,.92,.82),col); area('back',(-1.5,1.2,3.9),(0,3,1.8),120,1.2,(1,.76,.48),col)
        w=bpy.data.worlds.new('w'); s.sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.085,.07,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
    def set(s,i): 
        import mara_act; mara_act.act(s,i)
if __name__=='__main__': Mara().main(sys.argv)
