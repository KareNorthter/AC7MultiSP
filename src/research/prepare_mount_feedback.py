"""接续136资源基线，落实作者现场布局反馈；不编译、打包、安装或操作游戏。"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from refine_mod_sukhoi_layouts import ROOT, band, outside, sha, append_resources, save_resources


RECIPES = [
    ('su27m',2,'hcaa_mid_rear',[band(-55,-40),band(40,55),band(-5,5,xhi=0)]),
    ('j15t',0,'aam_wings',outside(20)),
    ('j15t',0,'aam_outer',outside(40)),
]


def main(args):
    out=args.output.resolve()
    if not out.is_relative_to(ROOT/'Temp/tasks') or out.exists() or args.receipt.exists():
        raise ValueError('仅使用任务Temp内新目录和新回执')
    from build_runtime_mount_data import build
    baseline=build(include_feedback=False)
    if len(baseline['planes'])!=46 or len(baseline['assets'])!=136:
        raise ValueError('必须接续46布局/136资源基线')
    prior=ROOT/'evidence/j15t-runtime-source-20261104.json'
    old_source=Path(json.loads(prior.read_text(encoding='utf-8'))['resources'])
    planes=deepcopy([next(p for p in baseline['planes'] if p['code']==code) for code in ('su27m','j15t','j15t_type2')])
    su,j15t,_=planes
    for mask in (3,7):
        su['plans'][mask]['borrowed_positions']=[dict(kind=0,pool=2,socket=7),dict(kind=0,pool=2,socket=6),dict(kind=1,pool=2,socket=0)]
    su['plans'][7]['selected'][2]=[3,2,9,8]
    j15t['plans'][5]['selected'][0]=[0,2,1,3]
    j15t['plans'][7]['selected'][0]=[0,2]
    record=dict(schema=1,status='runtime_source_candidate_not_compiled',baseline_assets=baseline['assets'],
        baseline_sha256=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        appended_assets=[],planes=planes,resource_reports=[],resource_audits=[],collision_preservation=[],
        source_manifest_sha256=sha(args.source/'manifest.json'),resources=str(old_source),
        feedback='Su-27M保持XLAA4并借用HCAA中翼一对；带EML的J-15T组合不占机腹导弹位',
        runtime_fixes=dict(j15t_carrier='直接核对已发布组件骨姿态，不经世界坐标转换',
            su27m_lgpb='三逻辑槽/双装填窗口/两机腹点；以当前待发槽为锚连续轮转，投放和空位共用映射'),
        compiled=False,tests_run=False,installed=False,game_verified=False)
    out.mkdir(parents=True)
    assets,variants,sources=append_resources(record,args.source,args.tools_root,out,RECIPES,'feedback_r1')
    su['plans'][3]['variants'][2]=variants['su27m','hcaa_mid_rear']
    j15t['plans'][5]['variants'][0]=variants['j15t','aam_wings']
    j15t['plans'][7]['variants'][0]=variants['j15t','aam_outer']
    save_resources(record,assets,sources,old_source,out,args.receipt)
    print('现场反馈布局及完整输入已准备：',len(assets),'资源；未编译、打包或安装')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--tools-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--receipt',type=Path,required=True)
    main(parser.parse_args())
