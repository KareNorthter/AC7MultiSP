"""接续r4，按作者指定三挂数量独立优化MKS双挂；不编译、打包或安装。"""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from refine_mod_sukhoi_layouts import ROOT, band, outside, sha, append_resources, save_resources


RECIPES = [
    ('su27mks', 0, 'saam_center', [band(-5, 5)]),
    ('su27mks', 1, 'odmm_outer_mid', outside(25)),
    ('su27mks', 0, 'saam_inner_center', [band(-20, 20)]),
    ('su27mks', 2, 'xlmm_inner_mid', [band(-40, 40)]),
    ('su27mks', 1, 'odmm_outer_center', outside(40)+[band(-5, 5)]),
]


def main(args):
    out = args.output.resolve()
    if not out.is_relative_to(ROOT/'Temp/tasks') or out.exists() or args.receipt.exists():
        raise ValueError('仅使用任务Temp内新目录和新回执')
    prior = ROOT/'evidence/mod-external-runtime-source-r4-20261104.json'
    record = deepcopy(json.loads(prior.read_text(encoding='utf-8')))
    if len(record['baseline_assets'])+len(record['appended_assets']) != 127:
        raise ValueError('必须从已核对的r4阶段继续')
    old_source = Path(record['resources']);out.mkdir(parents=True)
    assets, variants, sources = append_resources(record, args.source, args.tools_root, out, RECIPES, 'r5')
    p = next(p for p in record['planes'] if p['code']=='su27mks')['plans']
    # 有SAAM时让大弹占机腹/内侧，小ODMM使用中外翼，双挂独立安排四加四。
    p[3]['selected'] = [[4, 5, 6, 7], [5, 4, 7, 6], []]
    p[3]['variants'] = [variants['su27mks', 'saam_inner_center'], variants['su27mks', 'odmm_outer_mid'], -1]
    # 无SAAM时把空出的中翼也交给XLMM，ODMM保留外翼和原生中线，共四加四。
    p[6]['selected'] = [[], [7, 6, 1, 0], [5, 0, 3, 4]]
    p[6]['variants'] = [-1, variants['su27mks', 'odmm_outer_center'], variants['su27mks', 'xlmm_inner_mid']]
    # 三挂按作者明确数量：机腹SAAM2、中外翼ODMM4、最内侧XLMM2。
    p[7]['selected'] = [[6, 7], [5, 4, 7, 6], [5, 0]]
    p[7]['variants'][:2] = [variants['su27mks', 'saam_center'], variants['su27mks', 'odmm_outer_mid']]
    record['pair_refinement'] = dict(previous=prior.name, previous_sha256=sha(prior),
        request='三挂SAAM2+ODMM4+XLMM2，并独立优化双挂；Su-27M三套双挂保持r4',
        pair_capacities={'su27m':[[2,2,0],[4,0,6],[0,2,8]], 'su27mks':[[4,4,0],[4,0,2],[0,4,4]]})
    save_resources(record, assets, sources, old_source, out, args.receipt)
    print('三挂和双挂已更新：', len(assets), '资源；未编译、打包或安装')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--tools-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    main(parser.parse_args())
