"""只打包生成白名单中的自有游戏派生挂架；原始/生成资源不进入Git。"""
import hashlib
import io
import json
from pathlib import Path
import struct

from release_tools import ROOT, digest

PAK_NAME = 'AC7MultiSP_Mounts_P.pak'


def qualified_files(source):
    from research.build_runtime_mount_data import build as runtime_data
    from research.mod_external_runtime_data import RECEIPT as mod_receipt
    from research.j15t_runtime_data import RECEIPT as j15t_receipt
    from research.mount_feedback_data import RECEIPT as feedback_receipt
    from research.mod_next_runtime_data import RECEIPT as next_receipt
    from research.su30mkm_gpb_runtime_data import RUNTIME as mkm_receipt
    from research.mod_visual_feedback_runtime_data import RUNTIME as visual_receipt
    from research.su25tm_review_runtime_data import RUNTIME as su25_receipt,UGB,resource_fields
    from research.mod_flight_feedback_runtime_data import RUNTIME as flight_receipt
    from research.mod_f18c_rack_runtime_data import RUNTIME as f18c_receipt
    names = runtime_data()['assets']
    audit=json.loads((ROOT/'evidence/mount-socket-reference-audit-20261021.json').read_text(encoding='utf-8'))
    remaining=json.loads((ROOT/'evidence/remaining-external-mounts-20261028.json').read_text(encoding='utf-8'))
    extra_audit=json.loads((ROOT/'evidence/remaining-external-mount-audit-20261028.json').read_text(encoding='utf-8'))
    mgp=json.loads((ROOT/'evidence/mgp-single-pod-20261028.json').read_text(encoding='utf-8'))
    mods=json.loads((ROOT/'evidence'/mod_receipt).read_text(encoding='utf-8'))
    j15t=json.loads((ROOT/'evidence'/j15t_receipt).read_text(encoding='utf-8'))
    feedback=json.loads((ROOT/'evidence'/feedback_receipt).read_text(encoding='utf-8'))
    next_batch=json.loads((ROOT/'evidence'/next_receipt).read_text(encoding='utf-8'))
    mkm=json.loads((ROOT/'evidence'/mkm_receipt).read_text(encoding='utf-8'))
    visual=json.loads((ROOT/'evidence'/visual_receipt).read_text(encoding='utf-8'))
    su25=json.loads((ROOT/'evidence'/su25_receipt).read_text(encoding='utf-8'))
    flight=json.loads((ROOT/'evidence'/flight_receipt).read_text(encoding='utf-8'))
    f18c=json.loads((ROOT/'evidence'/f18c_receipt).read_text(encoding='utf-8'))
    qualified=[row for row in audit['rows'] if row['candidate']]
    qualified.extend(extra_audit['rows'])
    qualified.extend(mgp['resource_audits'])
    qualified.extend(mods['resource_audits'])
    qualified.extend(j15t['resource_audits'])
    qualified.extend(feedback['resource_audits'])
    qualified.extend(next_batch['resource_audits'])
    qualified.extend(mkm['resource_audits'])
    qualified.extend(visual['resource_audits'])
    qualified.extend(su25['resource_audits'])
    qualified.extend(flight['resource_audits'])
    qualified.extend(f18c['resource_audits'])
    if (audit['schema']!=1 or audit['status']!='completed' or audit['candidate_failures'] or
            audit['candidate_asset_names']!=remaining['baseline_assets'] or
            audit['candidate_asset_names']+remaining['appended_assets']+mgp['appended_assets']!=mods['baseline_assets'] or
            mods['baseline_assets']+mods['appended_assets']!=j15t['baseline_assets'] or
            j15t['baseline_assets']+j15t['appended_assets']!=feedback['baseline_assets'] or
            feedback['baseline_assets']+feedback['appended_assets']!=next_batch['baseline_assets'] or
            next_batch['baseline_assets']+next_batch['appended_assets']!=mkm['baseline_assets'] or
            mkm['baseline_assets']+mkm['appended_assets']!=visual['baseline_assets'] or
            visual['baseline_assets']+visual['appended_assets']!=su25['baseline_assets'] or
            su25['baseline_assets']+su25['appended_assets']!=flight['baseline_assets'] or
            flight['baseline_assets']+flight['appended_assets']!=f18c['baseline_assets'] or
            f18c['baseline_assets']+f18c['appended_assets']!=names or len(qualified)!=len(names) or
            len({row['asset'] for row in qualified})!=len(names) or
            {row['asset'] for row in qualified}!=set(names) or any(not row['passed'] or row['errors'] for row in qualified)):
        raise ValueError('整套资源缺少与当前白名单一致的离线引用资格，须先复核再打包')
    qualified={row['asset']:row for row in qualified}
    proof = json.loads((ROOT/'evidence/sp-combination-static-split-experiment.json').read_text(encoding='utf-8'))
    reports = {v['recipe']['name']:v for v in proof['variants']}
    for evidence in ('static-expansion-2.11.0.json', 'static-expansion-2.12.0.json', 'static-expansion-2.13.0.json',
                     'static-mount-five-aircraft-review.json', 'static-native-three-aircraft.json',
                     'local-four-mount-runtime.json', 'm31b-saam-offset-r1.json', 'm31b-saam-offset-r2.json',
                     'm31b-saam-offset-r3.json', 'f18e-layout-feedback-r1.json', 'f18etg-whole-rack-socket-r2.json',
                     'remaining-external-mounts-20261028.json', 'mgp-single-pod-20261028.json',
                     mod_receipt, j15t_receipt, feedback_receipt, next_receipt, mkm_receipt, visual_receipt, su25_receipt, flight_receipt, f18c_receipt):
        extra = json.loads((ROOT/'evidence'/evidence).read_text(encoding='utf-8'))
        for report in extra['resource_reports']:
            name = report['recipe']['name']
            if name in reports:
                previous = reports[name]
                # 曾离线研究但未安装的同名副本，只有配方关键来源和实际编码字节全相同才复用。
                if (previous.get('encoded_hashes') != report.get('encoded_hashes') or any(
                        previous['recipe'].get(key) != report['recipe'].get(key)
                        for key in ('source_asset', 'source_extras_sha256', 'keep_boxes'))):
                    raise ValueError('同名历史副本与本轮资源来源或字节不符：' + name)
            reports[name] = report
    files = {}
    collision=json.loads((ROOT/'evidence/native-seven-collision-preservation.json').read_text(encoding='utf-8'))
    for entry in collision['entries']:
        if reports[entry['asset']]['encoded_hashes']!=entry['encoded_hashes']:
            raise ValueError('碰撞保持依据与实际打包资源字节不符：'+entry['asset'])
    feedback=json.loads((ROOT/'evidence/f18e-layout-feedback-r1.json').read_text(encoding='utf-8'))
    for entry in feedback['collision_preservation']:
        if reports[entry['asset']]['encoded_hashes']!=entry['encoded_hashes']:
            raise ValueError('两机反馈碰撞依据与实际资源字节不符：'+entry['asset'])
    fixed=json.loads((ROOT/'evidence/f18etg-whole-rack-socket-r2.json').read_text(encoding='utf-8'))
    report,=fixed['resource_reports']
    entry,=fixed['collision_preservation']
    if (fixed['previous_asset'] in names or fixed['asset'] not in names or
            not report['cooked_socket_references_verified'] or report['cooked_socket_references']!=[4,5] or
            entry['encoded_hashes']!=report['encoded_hashes']):
        raise ValueError('TGM错误旧资源仍在打包白名单或新引用资格不完整')
    for name in names:
        report = reports[name]
        translated=name=='MSP_mod_active_lagm_inboard_pair_n3' and report['recipe'].get('kind')=='symmetric_support_translation' and report['recipe'].get('target_abs_y')==21
        fields=('all_exports_payload_roundtrip','registered_translation_bytes_only','indices_materials_collision_preserved','socket_names_and_count_preserved') if translated else ('all_exports_payload_preserved',)
        if name==UGB:fields=resource_fields(report)
        if not all(report.get(k) is True for k in ('asset_roundtrip','renamed_ac7_roundtrip')+fields):
            raise ValueError('资源副本缺少完整离线依据：'+name)
        for suffix in ('.uasset','.uexp'):
            path = source/(name+suffix)
            if (digest(path)!=report['encoded_hashes'][suffix] or
                    report['encoded_hashes'][suffix]!=qualified[name]['encoded_hashes'][suffix]):
                raise ValueError('本地派生资源与已核对回执不符：'+name+suffix)
            files['Nimbus/Content/AC7MultiSP/Research/'+name+suffix] = path.read_bytes()
    return names,files


def build(source, output):
    names,files=qualified_files(source)

    def string(value):
        encoded = value.encode('utf-8')+b'\0'
        return struct.pack('<i',len(encoded))+encoded

    def entry(offset, data):
        return struct.pack('<QQQI20sBI',offset,len(data),len(data),0,hashlib.sha1(data).digest(),0,0)

    # AC7原生PAK版本4；独立文件使用未压缩/未加密的标准记录，内部资源仍为AC7编码。
    archive, rows = io.BytesIO(), []
    for name,data in sorted(files.items()):
        offset = archive.tell()
        archive.write(entry(0,data));archive.write(data)
        rows.append(string(name)+entry(offset,data))
    index = string('../../../')+struct.pack('<i',len(rows))+b''.join(rows)
    offset = archive.tell();archive.write(index)
    archive.write(struct.pack('<BIIQQ20s',0,0x5A6F12E1,4,offset,len(index),hashlib.sha1(index).digest()))
    target = output/PAK_NAME
    with target.open('xb') as stream:
        stream.write(archive.getvalue())
    # 用项目已有的独立读取器逐字节回读全部成员，不以写入成功替代核对。
    from inspect_hud_assets import inspect
    extracted = inspect(target,lambda name:True,output/'mount-pak-check')
    if extracted['mount']!='../../../' or {x['name']:x['sha256'] for x in extracted['assets']} != {
            name:hashlib.sha256(data).hexdigest() for name,data in files.items()}:
        raise ValueError('挂架PAK的独立回读不匹配')
    result = {'file':PAK_NAME,'sha256':digest(target),'variants':names,'file_count':len(files),
              'members':{name:hashlib.sha256(data).hexdigest() for name,data in files.items()},
              'independent_readback':True,'game_loaded':False}
    (output/'mount-assets-receipt.json').write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    return result
