"""准备J-15T两套十四组合及四份静态派生挂架，不编译、打包或安装。"""
import argparse
import hashlib
import json
from pathlib import Path

from j15t_layouts import profiles, AUTHOR_SOURCE
from refine_mod_sukhoi_layouts import ROOT, band, outside, sha, append_resources, save_resources


RECIPES = [
    ('j15t', 0, 'aam_outer_belly', outside(40)+[band(-10,10)]),
    ('j15t', 0, 'aam_belly', [band(-10,10)]),
    ('j15t', 1, 'lasm_inner', [band(-40,40)]),
    ('j15t_type2', 1, 'laam_inner', [band(-40,40)]),
]


def main(args):
    out = args.output.resolve()
    if not out.is_relative_to(ROOT/'Temp/tasks') or out.exists() or args.receipt.exists():
        raise ValueError('仅使用任务Temp内新目录和新回执')
    from build_runtime_mount_data import build
    baseline = build(include_j15t=False)
    if len(baseline['planes'])!=44 or len(baseline['assets'])!=132:
        raise ValueError('J-15T必须接续已核对的44布局/132资源基线')
    prior = ROOT/'evidence/mod-external-runtime-source-r5-20261104.json'
    old_source = Path(json.loads(prior.read_text(encoding='utf-8'))['resources'])
    record = dict(schema=1, status='runtime_source_candidate_not_compiled', baseline_assets=baseline['assets'],
        baseline_planes_sha256=hashlib.sha256(json.dumps(baseline['planes'],ensure_ascii=False,
            sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest(),
        appended_assets=[], planes=profiles(args.source), resource_reports=[], resource_audits=[], collision_preservation=[],
        source_manifest_sha256=sha(args.source/'manifest.json'), author_source=AUTHOR_SOURCE,
        resources=str(old_source), compiled=False, tests_run=False, installed=False, game_verified=False)
    out.mkdir(parents=True)
    assets, variants, sources = append_resources(record,args.source,args.tools_root,out,RECIPES,'r1')
    standard, type2 = record['planes']
    outer = variants['j15t','aam_outer_belly'];belly = variants['j15t','aam_belly']
    lasm = variants['j15t','lasm_inner'];laam = variants['j15t_type2','laam_inner']
    for mask in (3,7):standard['plans'][mask]['variants']=[outer,lasm,-1]
    for mask in (3,5):type2['plans'][mask]['variants']=[outer,laam,-1]
    type2['plans'][7]['variants']=[belly,-1,-1]
    save_resources(record,assets,sources,old_source,out,args.receipt)
    print('J-15T两套十四组合及完整输入已准备：',len(assets),'资源；未编译、打包或安装')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--tools-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--receipt',type=Path,required=True)
    main(parser.parse_args())
