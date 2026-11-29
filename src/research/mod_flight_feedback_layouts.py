"""2026-11-06飞行反馈选位：固定外形、离架净空和真实支撑优先。"""
from copy import deepcopy


def revise(baseline):
    codes=['fck1','fck1_s01','su25a','su25b','active','active_s01','f18c_s07','f18c_s08','f18c_s11','f05e','f05e_s01','f05e_s02']
    planes=deepcopy([p for p in baseline['planes'] if p['code'] in codes]);recipes=[]
    def recipe(code,k,label,boxes):recipes.append((code,k,label,boxes));return (code,label)
    def band(lo,hi):return [[-10000,-hi,-10000,10000,hi,10000]] if lo==0 else [[-10000,-hi,-10000,10000,-lo,10000],[-10000,lo,-10000,10000,hi,10000]]
    fck_laam=recipe('fck1',1,'laam_no_fixed_qaam',[[-10000,-10,-10000,10000,10,10000]])
    fck_lacm=recipe('fck1',2,'lacm_no_fixed_qaam',band(10,30))
    mgp6=recipe('su25b',0,'mgp_outer_six',band(24,10000));rkt6=recipe('su25b',1,'rkt_outer_six',band(24,10000));rkt4=recipe('su25b',1,'rkt_mid_four',band(24,39.5))
    # 原8AAM承载架横梁连续，保完整原架；只减少所选弹体，不截断横梁。
    aam_inner=-1;aam_mid=-1
    agm_inner=recipe('f18c_s07',1,'agm_inner_pair',band(0,27))
    saam_outer=recipe('f18c_s08',1,'saam_outer_pair',band(30,10000))
    qaam_outer=recipe('f05e',0,'qaam_outer_pair',band(27,10000))
    f5={}
    for code in ['f05e','f05e_s02']:
        f5[code]=dict(agm=recipe(code,2,'agm_inner_pair',band(0,27)),
            aam_left=recipe(code,1,'aam_inner_left',[[-10000,-27,-10000,10000,0,10000]]),
            agm_right=recipe(code,2,'agm_inner_right',[[-10000,0,-10000,10000,27,10000]]))
    active_left=recipe('active',0,'mgp_left_native',[[-10000,-10000,-10000,10000,0,10000]])
    active_right=recipe('active',2,'lagm_right_native',[[-10000,0,-10000,10000,10000,10000]])
    pair_ports=lambda first,n:[v for i in range(n) for v in (first+i,first+n+i)]
    for p in planes:
        code=p['code']
        for mask in [3,5,6,7]:
            plan=p['plans'][mask]
            if code.startswith('fck1'):
                plan['variants']=[202 if mask&1 else -1,fck_laam if mask&2 else -1,fck_lacm if mask&4 else -1]
            elif code=='su25a':
                choices={3:[[2,3,4,5],pair_ports(0,20),[]],5:[[2,3],[],[0,1,2,3]],6:[[],pair_ports(40,20),[0,1,2,3]],7:[[2,3],pair_ports(0,20),[2,3]]}
                plan['selected']=choices[mask];plan['variants']=[-1,(211 if mask in (3,7) else 212) if mask&2 else -1,-1]
                plan.pop('socket_transform_overrides',None);plan.pop('changed_socket_names',None)
            elif code=='su25b' and mask in (5,6,7):
                plan['selected']={5:[[2,3,4,5,6,7],[],[0,1]],6:[[],pair_ports(10,5)+pair_ports(20,5)+pair_ports(30,5),[0,1]],7:[[6,7],pair_ports(10,5)+pair_ports(20,5),[0,1]]}[mask]
                plan['variants']={5:[mgp6,-1,-1],6:[-1,rkt6,-1],7:[164,rkt4,-1]}[mask]
            elif p['native_code']=='active' and mask in (5,7):
                plan['selected'][0]=[0];plan['selected'][2]=[1]
                plan['variants'][0]=active_left;plan['variants'][2]=active_right
                plan.pop('socket_transform_overrides',None);plan.pop('changed_socket_names',None)
            elif code=='f18c_s07' and mask in (3,5,7):
                plan['selected'][0]=[3,4];plan['variants'][0]=aam_inner
                if mask==3:plan['selected'][1]=[0,1];plan['variants'][1]=154
            elif code=='f18c_s07' and mask==6:plan['variants'][1]=agm_inner
            elif code=='f18c_s08' and mask in (3,6,7):
                plan['selected'][1]=[0,5];plan['variants'][1]=saam_outer
            elif code=='f18c_s11':
                plan.pop('borrowed_positions',None);plan.pop('full_borrowed_kinds',None)
                if mask in (3,5):
                    plan['selected'][0]=[3,4];plan['variants'][0]=aam_inner
                if mask in (6,7):
                    plan['selected']=[[2,7] if mask==7 else [],[],[0,1] if mask==7 else [0,1,2,3]]
                    plan['borrowed_positions']=[dict(kind=1,pool=0,socket=3),dict(kind=1,pool=0,socket=4)];plan['full_borrowed_kinds']=2
                    plan['racks']=7
                    plan['variants']=[aam_mid if mask==7 else aam_inner,-1,-1]
            elif code.startswith('f05e') and mask in (3,5,7):
                russian=code=='f05e_s02';parts=f5['f05e_s02' if russian else 'f05e']
                plan['selected'][0]=[2,3];plan['variants'][0]=qaam_outer
                if mask==3:plan['selected'][1]=[0,1];plan['variants'][1]=186 if russian else 181
                if mask==5:plan['selected'][2]=[0,1];plan['variants'][2]=parts['agm']
                if mask==7:
                    plan['selected'][1]=[0];plan['selected'][2]=[1];plan['variants'][1]=parts['aam_left'];plan['variants'][2]=parts['agm_right']
    return planes,recipes
