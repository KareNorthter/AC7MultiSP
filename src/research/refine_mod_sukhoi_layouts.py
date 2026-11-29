"""按作者尺寸反馈微调两架苏霍伊；保留旧编号和资源，不编译、打包或安装。"""
import argparse
import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from prepare_mod_external_mounts import ROOT, band, outside, save, sha
from split_static_mount_asset import load_mesh, split_geometry, run_converter
from audit_mount_socket_references import audit_document


RECIPES = [
    ('su27m', 0, 'xlaa_wing', outside(20)),
    ('su27m', 2, 'hcaa_rear', [band(-5, 5, xhi=0)]),
    ('su27m', 2, 'hcaa_no_front', outside(5)+[band(-5, 5, xhi=0)]),
    ('su27mks', 0, 'saam_inner_mid_center', [band(-40, 40)]),
    ('su27mks', 1, 'odmm_outer', outside(40)),
    ('su27mks', 0, 'saam_mid_center', [band(-40, -25), band(25, 40), band(-5, 5)]),
]


def append_resources(record, source_root, tools_root, out, recipes, suffix):
    """只追加新资源及完整资格记录；调用方先登记新目录，不覆盖历史。"""
    manifest = json.loads((source_root/'manifest.json').read_text(encoding='utf-8'))
    if sha(source_root/'manifest.json') != record['source_manifest_sha256']:
        raise ValueError('原包结构清单变化')
    planes = {p['code']: p for p in record['planes']}
    assets = record['baseline_assets'] + record['appended_assets']
    variants, sources = {}, {}
    for code, pool, label, boxes in recipes:
        group = planes[code]['groups'][pool]
        source_code = planes[code].get('source_code', code)
        row, = [r for r in manifest if r['code']==source_code and r['package']==group['rack_package']]
        source = Path(row['json'])
        if sha(source) != row['json_sha256']:
            raise ValueError('原料改变：'+code+'/'+label)
        doc, export, raw, mesh = load_mesh(source)
        split_geometry(raw, mesh, boxes)
        name = 'MSP_mod_'+code+'_'+label+'_'+suffix
        if name in assets:
            raise ValueError('新资源与历史重名：'+name)
        recipe = dict(name=name, aircraft=code, source_asset=source.stem,
                      source_extras_sha256=hashlib.sha256(raw).hexdigest(), keep_boxes=boxes)
        recipe_path = out/(name+'-recipe.json');save(recipe_path, recipe)
        target = out/name
        subprocess.run([sys.executable, '-X', 'utf8', str(ROOT/'src/research/split_static_mount_asset.py'),
                        '--source-json', str(source), '--recipe', str(recipe_path), '--output', str(target),
                        '--tools-root', str(tools_root)], check=True, capture_output=True)
        report = json.loads((target/'report.json').read_text(encoding='utf-8'))
        if report['recipe'] != recipe or not all(report.get(k) is True for k in
                ('asset_roundtrip', 'renamed_ac7_roundtrip', 'all_exports_payload_preserved',
                 'non_index_bytes_preserved', 'sockets_and_materials_preserved')):
            raise ValueError('新挂架未完整回读：'+name)
        audit_dir = target/'cooked-audit';audit_dir.mkdir()
        audit_path = audit_dir/(name+'.json')
        run_converter(tools_root, ['tojson', target/'encoded/decoded'/(name+'.uasset'),
                                       audit_path, 'VER_UE4_18'], audit_path)
        audit = audit_document(audit_path)
        if not audit['passed'] or audit['errors']:
            raise ValueError('实际cooked引用不符：'+name)
        audit.update(asset=name, encoded_hashes=report['encoded_hashes'])
        after = json.loads(audit_path.read_text(encoding='utf-8-sig'))
        if len(doc['Exports']) != len(after['Exports']):
            raise ValueError('子对象数量变化：'+name)
        for a, b in zip(doc['Exports'], after['Exports']):
            if a is export:
                continue
            for key in ('ObjectName', 'Data', 'Extras', 'ClassIndex', 'OuterIndex', 'TemplateIndex', 'SuperIndex'):
                if a.get(key) != b.get(key):
                    raise ValueError('完整子对象被改变：'+name+'/'+key)
        body_index = int.from_bytes(raw[6:10], 'little', signed=True)
        if body_index > 0:
            body = doc['Exports'][body_index-1]
            match = re.fullmatch(r'(.+)_([0-9]+)', body['ObjectName'])
            record['collision_preservation'].append(dict(asset=name, source=group['rack'],
                source_package=group['rack_package'], body_name=match[1] if match else body['ObjectName'],
                body_number=int(match[2])+1 if match else 0, body_guid=list(base64.b64decode(body['Extras'])[:16])))
        variants[code, label] = len(assets);assets.append(name)
        record['appended_assets'].append(name)
        record['resource_reports'].append(report);record['resource_audits'].append(audit)
        sources[name] = target/'encoded'
        print('已准备', name, flush=True)
    return assets, variants, sources


def save_resources(record, assets, sources, old_source, out, receipt):
    resources = out/'source';resources.mkdir()
    for name in assets:
        for suffix in ('.uasset', '.uexp'):
            src = sources.get(name, old_source)/(name+suffix)
            shutil.copy2(src, resources/src.name)
    record['resources'] = str(resources)
    save(receipt, record)
    save(out/'input-manifest.json', dict(schema=1, resources=str(resources), names=assets,
        members={'Nimbus/Content/AC7MultiSP/Research/'+name+suffix:sha(resources/(name+suffix))
                 for name in assets for suffix in ('.uasset', '.uexp')}, compiled=False, tests_run=False, pak_built=False))


def main(args):
    out = args.output.resolve()
    if not out.is_relative_to(ROOT/'Temp/tasks') or out.exists() or args.receipt.exists():
        raise ValueError('仅使用任务Temp内新目录和新回执')
    prior = ROOT/'evidence/mod-external-runtime-source-r2-20261103.json'
    record = deepcopy(json.loads(prior.read_text(encoding='utf-8')))
    old_source = Path(record['resources'])
    if len(record['baseline_assets'])+len(record['appended_assets']) != 121:
        raise ValueError('微调来源必须是原121资源阶段')
    out.mkdir(parents=True)
    assets, variants, sources = append_resources(record, args.source, args.tools_root, out, RECIPES, 'r4')
    planes = {p['code']: p for p in record['planes']}

    su = planes['su27m'];plans = su['plans']
    # LGPB本组只有一个机腹点；另一枚借更靠后的HCAA点SP40，避免两枚炸弹首尾接触。
    for mask in (2, 3, 6, 7):
        p = plans[mask];p['selected'][1] = [2]
        p['borrowed_positions'] = [dict(kind=1, pool=2, socket=0)]
        p['racks'] = mask|4;p['variants'][1] = assets.index('MSP_mod_su27m_lgpb_front_r1')
        if mask & 1:
            p['selected'][0] = [0, 1]  # 两枚翼下XLAA，机腹前后留给LGPB。
            p['variants'][0] = variants['su27m', 'xlaa_wing']
        if not mask & 4:
            p['variants'][2] = variants['su27m', 'hcaa_rear']
        if mask == 6:
            p['selected'][2] = [3, 2, 5, 4, 7, 6, 9, 8]
            p['variants'][2] = variants['su27m', 'hcaa_no_front']
        if mask == 7:
            p['variants'][2] = assets.index('MSP_mod_su27m_hcaa_outer_inner_rear_r1')
    # 原单挂仅LGPB改为作者指定的双枚机腹；原库存和真实逻辑队列不变。
    su['single_layout_masks'] = [2]
    mks = planes['su27mks']['plans']
    mks[3]['selected'] = [[4, 5, 2, 3, 6, 7], [7, 6], []]
    mks[3]['variants'] = [variants['su27mks', 'saam_inner_mid_center'], variants['su27mks', 'odmm_outer'], -1]
    mks[5]['selected'] = [[2, 3, 6, 7], [], [5, 0]]
    mks[5]['variants'][0] = variants['su27mks', 'saam_mid_center']
    mks[7]['selected'] = [[2, 3, 6, 7], [7, 6], [5, 0]]
    mks[7]['variants'][:2] = [variants['su27mks', 'saam_mid_center'], variants['su27mks', 'odmm_outer']]
    record.update(refinement=dict(previous=prior.name, previous_sha256=sha(prior),
        request='Su-27M的LGPB固定双枚机腹、混挂导弹取偶数；Su-27MKS的大SAAM优先机腹/内侧，小ODMM优先外翼'),
        position_order_policy='保留r2其余七机与原编号；本轮仅苏霍伊两机，左右对称站位负Y在先，中线前后顺序登记')
    save_resources(record, assets, sources, old_source, out, args.receipt)
    print('两机微调及完整输入已准备：', len(assets), '资源；未编译、打包或安装')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--tools-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    main(parser.parse_args())
