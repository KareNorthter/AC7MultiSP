"""将完整七组合离线方案编译为静态运行白名单；不操作游戏。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODES = ['f02a','f15c','f15j','f15m','f16c','fa27','mr2k','mrgn','rflm','typn','su35','su37','f04e','f14atg','j39e','su30','su34','m29a','f16x','m35d']
LAYOUT_REVIEW = 'evidence/static-mount-five-aircraft-review.json'
LAYOUT_FEEDBACK = 'evidence/static-mount-five-aircraft-feedback.json'
MODEL_CAPACITY = 'evidence/f04e-ugb-model-capacity.json'
F04E_ALTERNATING_STOCK = 'evidence/f04e-ugb-alternating-stock.json'
M35D_INNER_AGM = 'evidence/m35d-inner-4agm-layout.json'


def apply_m35d_size_priority(planes, assets):
    """4AGM优先原生内侧，SAAM借空闲外侧导轨；仅覆盖两个明确组合。"""
    record = json.loads((ROOT/M35D_INNER_AGM).read_text(encoding='utf-8'))
    if record['schema'] != 1 or record['code'] != 'm35d' or assets != record['baseline_assets']:
        raise ValueError('MiG35内侧4AGM修订的机体或资源基线不符')
    plane = next(p for p in planes if p['code'] == 'm35d')
    seen = set()
    for item in record['plan_overrides']:
        mask = item['mask']
        if mask not in (5,7) or mask in seen or plane['plans'][mask] != item['expected_plan']:
            raise ValueError('MiG35内侧4AGM修订的原方案已变化或组合重复')
        seen.add(mask)
        plan = item['replacement_plan']
        wanted_borrowed = [{'kind':0,'pool':1,'socket':i} for i in ([0,1] if mask == 5 else [1])]
        if (set(plan) != {'selected','racks','variants','borrowed_positions','full_borrowed_kinds'} or
                plan['selected'] != [[], [] if mask == 5 else [0], [2,3]] or
                plan['racks'] != 6 or plan['full_borrowed_kinds'] != 1 or
                plan['borrowed_positions'] != wanted_borrowed or plan['variants'] != [
                    -1, assets.index('MSP_m35d_6aam_outer_pair'), assets.index('MSP_m35d_4agm_inner_pair')]):
            raise ValueError('MiG35迁位必须保原内侧4AGM及不重复的最外空空弹位置')
        if plane['groups'][1]['sockets'][:2] != ['sp21','sp22'] or plane['groups'][2]['sockets'][2:] != ['sp33','sp34']:
            raise ValueError('MiG35借位原生Socket表已变化')
        plane['plans'][mask] = plan
    if seen != {5,7}:
        raise ValueError('MiG35内侧4AGM修订遗漏组合')


def apply_model_capacity(planes):
    """核对并重现历史独立容量来源，最终由库存与左右交替修订覆盖撤销。"""
    record = json.loads((ROOT/MODEL_CAPACITY).read_text(encoding='utf-8'))
    item = record['override']
    if record['schema'] != 1 or (item['code'], item['mask'], item['model_capacity_mask']) != ('f04e',5,1):
        raise ValueError('独立模型容量登记超出F4的UGB＋SASM范围')
    plane = next(p for p in planes if p['code'] == item['code'])
    plan = plane['plans'][item['mask']]
    if plan != item['expected_plan'] or plane['groups'][0]['sockets'] != item['expected_ugb_sockets']:
        raise ValueError('F4独立模型容量的原生布局已变化，须先复核')
    if len(plan['selected'][0]) != 12 or plane['groups'][0]['fixed'] or plane['groups'][0]['launcher']:
        raise ValueError('F4独立模型容量必须对应十二个UGB原生弹体位置')
    plan['model_capacity_mask'] = item['model_capacity_mask']


def apply_f04e_alternating_stock(planes):
    """精确替换旧十二模型特例，保完整布局并按库存左右交替占位。"""
    record = json.loads((ROOT/F04E_ALTERNATING_STOCK).read_text(encoding='utf-8'))
    item = record['override']
    if record['schema'] != 1 or (item['code'], item['mask']) != ('f04e',5):
        raise ValueError('左右交替修订超出F4的UGB＋SASM范围')
    plane = next(p for p in planes if p['code'] == item['code'])
    group = plane['groups'][0]
    sockets = ['sp11','sp13','sp15','sp17','sp19','sp21','sp12','sp14','sp16','sp18','sp20','sp22']
    if (plane['plans'][5] != item['expected_plan'] or group['sockets'] != sockets or
            item['expected_ugb_sockets'] != sockets or group['fixed'] or group['launcher']):
        raise ValueError('F4左右交替的旧方案或原生弹体位置已变化，须先复核')
    # 原生表按整侧分组；只交替使用顺序，不改变Socket身份、模型池或逻辑队列。
    order = [position for pair in zip(range(6),range(6,12)) for position in pair]
    replacement = {'selected':[order,[],[0,1]],'racks':5,'variants':[-1,-1,-1]}
    if (item['replacement_plan'] != replacement or
            item['alternating_ugb_sockets'] != [sockets[i] for i in order]):
        raise ValueError('F4左右交替必须保十二原生位置且不得登记独立模型容量')
    plane['plans'][5] = replacement


def apply_layout_review(planes, assets, source, targets):
    """按精确旧方案应用修订；资源可只复用，旧证据和其余组合不回改。"""
    review = json.loads((ROOT/source).read_text(encoding='utf-8'))
    if review['schema'] != 1 or assets != review['baseline_assets']:
        raise ValueError('五机复核的旧资源基线不符，须先复核差异')
    appended = review['appended_assets']
    reports = {r['recipe']['name']: r for r in review['resource_reports']}
    if (len(set(assets + appended)) != len(assets) + len(appended) or
            len(reports) != len(review['resource_reports']) or set(appended) != set(reports)):
        raise ValueError('五机复核的新增资源清单无效')
    for name, report in reports.items():
        if not all(report.get(k) is True for k in (
                'asset_roundtrip', 'renamed_ac7_roundtrip', 'all_exports_payload_preserved')):
            raise ValueError('新增挂架缺少完整资源往返依据：'+name)
    assets.extend(appended)
    by_code = {p['code']: p for p in planes}
    seen = set()
    for item in review['plan_overrides']:
        code, mask = item['code'], item['mask']
        if (code, mask) in seen or (code, mask) not in targets:
            raise ValueError('五机复核存在重复或超范围组合')
        seen.add((code, mask))
        plane = by_code[code]
        if plane['plans'][mask] != item['expected_plan']:
            raise ValueError('五机复核的旧布局已变化：'+code+'/'+str(mask))
        if len(item['selected_sockets']) != 3 or len(item['variants']) != 3:
            raise ValueError('挂载修订必须明确三组选择及载体')
        selected, variants = [], []
        for pool, group in enumerate(plane['groups']):
            wanted = item['selected_sockets'][pool]
            if (len(set(wanted)) != len(wanted) or not set(wanted) <= set(group['sockets']) or
                    bool(wanted) != bool(mask & (1 << pool))):
                raise ValueError('双挂修订含未知、重复或未选兵装Socket')
            selected.append([i for i, socket in enumerate(group['sockets']) if socket in wanted])
            name = item['variants'][pool]
            if name is not None:
                report = reports[name]
                if (not wanted or report['recipe']['aircraft'] != code or
                        report['recipe']['source_asset'] != group['rack']):
                    raise ValueError('双挂副本必须属于该兵装原生挂架')
            variants.append(assets.index(name) if name is not None else -1)
        if item['racks'] != mask:
            raise ValueError('本轮挂载只显示已选兵装的原组挂架')
        # 首次使用派生挂架时沿用静态分区守卫；纯原生补位不新增碰撞配置要求。
        if any(name is not None for name in item['variants']):
            plane['requires_no_collision'] = True
        plane['plans'][mask] = {'selected':selected, 'racks':item['racks'], 'variants':variants}
    if seen != targets:
        raise ValueError('五机复核缺少已登记的挂载修订')


def build(include_remaining=True, include_mods=True, include_j15t=True, include_feedback=True, include_next=True):
    samples = {}
    for batch in range(1,4):
        for sample in json.loads((ROOT/f'evidence/mount-expansion-batch{batch}.json').read_text(encoding='utf-8'))['aircraft']:
            samples[sample['code']] = sample
    # 新批次独立留证，不改旧资源/工具执行回执的历史含义。
    for sample in json.loads((ROOT/'evidence/static-expansion-2.11.0.json').read_text(encoding='utf-8'))['aircraft']:
        samples[sample['code']] = sample
    native_overrides = []
    for name in ('static-expansion-2.12.0.json', 'static-expansion-2.13.0.json', 'static-expansion-2.14.0.json'):
        feedback = json.loads((ROOT/'evidence'/name).read_text(encoding='utf-8'))
        for sample in feedback['aircraft']:
            samples[sample['code']] = sample
        native_overrides.extend(feedback.get('native_carrier_overrides', []))
    # 旧资源即使本版不再加载，也保留原编号与成套字节；只在末尾增加本轮副本。
    assets = list(feedback['baseline_assets'])
    appended = feedback['appended_assets']
    if len(set(assets + appended)) != len(assets) + len(appended):
        raise ValueError('资源编号基线或新增清单重复')
    if set(appended) != {r['recipe']['name'] for r in feedback['resource_reports']}:
        raise ValueError('新增资源清单与逐资源回执不符')
    allowed_assets = set(assets + appended)
    for override in native_overrides:
        sample = samples[override['code']]
        singles = [c for c in sample['proposal']['combinations'] if len(c['weapons']) == 1]
        weapons = [c['weapons'][0] for c in singles]
        group = 'SWP' + str(override['pool'])
        if override['mode'] != 'native' or not 1 <= override['pool'] <= 3:
            raise ValueError('原生挂架覆盖参数无效')
        found = set()
        for combo in sample['proposal']['combinations']:
            mask = sum(1 << weapons.index(w) for w in combo['weapons'])
            if mask not in override['masks']:
                continue
            assignment = next(a for a in combo['assignments'] if a['group'] == group)
            if assignment['sockets'] != override['expected_selected_sockets']:
                raise ValueError('恢复原生挂架不能改变既有弹位')
            carrier = next(c for c in combo['rack_plan']['carriers'] if c['group'] == group)
            if carrier.get('variant') != override['previous_variant']:
                raise ValueError('待恢复的派生挂架与覆盖依据不符')
            carrier['mode'] = 'native'
            carrier.pop('variant', None)
            carrier.pop('package', None)
            found.add(mask)
        if found != set(override['masks']):
            raise ValueError('原生挂架覆盖遗漏组合')
    planes = []
    for code in CODES:
        sample = samples[code]
        if not sample['integration_gate']['eligible']:
            raise ValueError('整机七组合门槛未通过：'+code)
        proposal = sample['proposal']
        singles = [c for c in proposal['combinations'] if len(c['weapons'])==1]
        weapons = [c['weapons'][0] for c in singles]
        groups = []
        for index, group in enumerate(sample['groups']):
            assignment = singles[index]['assignments'][0]
            mesh = next((x['mesh'] for x in group['weapon_mesh_references'] if x['object']=='Static Mesh'),None)
            fixed = assignment['position_role'] not in ('ordnance_station_candidate','launcher_muzzle')
            if fixed and (not mesh or not mesh.startswith('w_')):
                mesh = None
            groups.append({'class':group['config']['WeaponClass'], 'rack':group['rack_mesh'], 'mesh':mesh,
                           'sockets':[x['name'].lower() for x in group['sockets']],
                           'window':group['weapon']['defaults'].get('MaxLoadedCount',{}).get('value',0),
                           'fixed':fixed, 'launcher':assignment['position_role']=='launcher_muzzle'})
        plans = [None]*8
        for combo in proposal['combinations']:
            mask = sum(1<<weapons.index(w) for w in combo['weapons'])
            selected = [[],[],[]]
            for assignment in combo['assignments']:
                pool = int(assignment['group'][-1])-1
                wanted = {x.lower() for x in assignment['sockets']}
                selected[pool] = [i for i,s in enumerate(groups[pool]['sockets']) if s in wanted]
                if len(selected[pool])!=len(wanted):
                    raise ValueError('方案中存在未知或重复Socket')
            racks, variants = mask, [-1]*3
            rack_plan = combo['rack_plan']
            if isinstance(rack_plan,dict) and len(combo['weapons'])>1:
                racks = 0
                for carrier in rack_plan['carriers']:
                    pool = int(carrier['group'][-1])-1
                    if carrier['mode']!='hidden_self':
                        racks |= 1<<pool
                    if carrier['mode']=='split_variant':
                        name = carrier['variant']
                        if name not in allowed_assets:
                            raise ValueError('方案引用了未登记资源：' + name)
                        if name not in assets:
                            assets.append(name)
                        variants[pool] = assets.index(name)
            elif code=='typn' and mask in (3,5,6,7):
                racks = {3:2,5:4,6:2,7:2}[mask]
            plan = {'selected':selected,'racks':racks,'variants':variants}
            # 可选借位只使用已登记原生池/Socket；旧方案没有此字段，仍走原路径。
            borrowed = combo.get('borrowed_positions', [])
            if borrowed:
                seen = set()
                for item in borrowed:
                    if set(item) != {'kind', 'pool', 'socket'} or any(type(v) is not int for v in item.values()):
                        raise ValueError('借位必须明确逻辑kind、原生pool及Socket序号')
                    kind, pool, socket = item['kind'], item['pool'], item['socket']
                    if not (0 <= kind < 3 and 0 <= pool < 3 and kind != pool and
                            0 <= socket < len(groups[pool]['sockets'])):
                        raise ValueError('借位原生池或Socket越界')
                    if not selected[kind] or selected[pool] or not (racks & (1 << pool)):
                        raise ValueError('借位要求逻辑兵装已选、提供池未选且挂架可见')
                    key = (pool, socket)
                    if key in seen:
                        raise ValueError('借位不能重复使用同一原生Socket')
                    seen.add(key)
                plan['borrowed_positions'] = borrowed
            plans[mask] = plan
        if any(p is None for p in plans[1:]):
            raise ValueError('必须同时生成整机七组合')
        plane={'code':code,'groups':groups,'plans':plans}
        if sample.get('requires_no_collision'):
            plane['requires_no_collision']=True
        planes.append(plane)
    if assets[len(feedback['baseline_assets']):] != appended:
        raise ValueError('新增资源编号顺序与追加清单不符')
    apply_layout_review(planes, assets, LAYOUT_REVIEW, {('m35d',3),('m35d',5),('m35d',6),('fa27',3)})
    apply_layout_review(planes, assets, LAYOUT_FEEDBACK, {('f15m',3),('f15m',7)})
    apply_model_capacity(planes)
    apply_m35d_size_priority(planes, assets)
    apply_f04e_alternating_stock(planes)
    if __package__:
        from .native_static_batch_data import append_native_static_batch
    else:
        from native_static_batch_data import append_native_static_batch
    append_native_static_batch(planes, assets, ROOT)
    if __package__:
        from .local_four_runtime_data import append_local_four
    else:
        from local_four_runtime_data import append_local_four
    append_local_four(planes, assets, ROOT)
    if __package__:
        from .m31b_offset_data import append_m31b_offset, apply_m31b_offset_r2, apply_m31b_offset_r3
    else:
        from m31b_offset_data import append_m31b_offset, apply_m31b_offset_r2, apply_m31b_offset_r3
    append_m31b_offset(planes, assets, ROOT)
    apply_m31b_offset_r2(planes, assets, ROOT)
    apply_m31b_offset_r3(planes, assets, ROOT)
    proof_path=ROOT/'evidence/native-seven-collision-preservation.json'
    collision=json.loads(proof_path.read_text(encoding='utf-8'))
    if (collision['schema']!=1 or collision['status']!='offline_collision_payload_preserved_runtime_candidate'
            or len(collision['entries'])!=19):
        raise ValueError('七机碰撞保持依据不完整')
    import hashlib
    preserved=[]
    for entry in collision['entries']:
        report_path=ROOT/'evidence'/entry['source_receipt']
        if hashlib.sha256(report_path.read_bytes()).hexdigest()!=entry['source_receipt_sha256']:
            raise ValueError('原资源依据已变化，不能沿用碰撞资格')
        plane=next(p for p in planes if p['code']==entry['aircraft'])
        index=assets.index(entry['asset'])
        used=[pool for pool,g in enumerate(plane['groups']) if g['rack']==entry['source']]
        if len(used)!=1 or not any(p['variants'][used[0]]==index for p in plane['plans'][1:]):
            raise ValueError('碰撞保持资源与原生挂架方案不符')
        if not entry['collision_references_unchanged'] or not entry['complete_body_and_nav_exports_unchanged']:
            raise ValueError('碰撞子对象或引用改变')
        preserved.append({k:entry[k] for k in ('asset','source','source_package','body_name','body_number','body_guid')})
    if collision['body_layout']['size']!=0x3a0 or collision['body_layout']['guid_offset']!=0x2e0:
        raise ValueError('原生BodySetup布局依据改变')
    # 在旧19项原始资格核验完成后追加反馈；旧资源即使不再使用也保留编号与字节。
    if __package__:
        from .f18e_layout_feedback_data import apply_f18e_layout_feedback
    else:
        from f18e_layout_feedback_data import apply_f18e_layout_feedback
    apply_f18e_layout_feedback(planes, assets, preserved, ROOT)
    if __package__:
        from .f18etg_socket_r2_data import apply_f18etg_socket_r2
    else:
        from f18etg_socket_r2_data import apply_f18etg_socket_r2
    apply_f18etg_socket_r2(planes, assets, preserved, ROOT)
    data = {'planes':planes,'assets':assets,'collision_preservation':preserved,
            'collision_body_layout':{k:collision['body_layout'][k] for k in ('size','guid_offset')}}
    if __package__:
        from .pkfa_internal_runtime_data import append_pkfa_internal, apply_pkfa_dual_4aam
    else:
        from pkfa_internal_runtime_data import append_pkfa_internal, apply_pkfa_dual_4aam
    data = apply_pkfa_dual_4aam(append_pkfa_internal(data, ROOT), ROOT)
    pkfa = data['planes'].pop()
    if include_remaining:
        if __package__:
            from .remaining_external_mount_data import append_remaining_external
        else:
            from remaining_external_mount_data import append_remaining_external
        append_remaining_external(data['planes'], data['assets'], data['collision_preservation'], ROOT)
    data['planes'].append(pkfa)
    if include_remaining:
        if __package__:
            from .f22_internal_runtime_data import append_f22_internal
        else:
            from f22_internal_runtime_data import append_f22_internal
        append_f22_internal(data, ROOT)
        if __package__:
            from .su57tg_static_mount_candidate import prepare_su57tg_candidate
        else:
            from su57tg_static_mount_candidate import prepare_su57tg_candidate
        data['planes'].append(prepare_su57tg_candidate(ROOT))
    if include_remaining and include_mods:
        if __package__:
            from .mod_external_runtime_data import append_mod_external
        else:
            from mod_external_runtime_data import append_mod_external
        append_mod_external(data, ROOT)
        if include_j15t:
            if __package__:
                from .j15t_runtime_data import append_j15t
            else:
                from j15t_runtime_data import append_j15t
            append_j15t(data, ROOT)
            if include_feedback:
                if __package__:
                    from .mount_feedback_data import apply_feedback
                else:
                    from mount_feedback_data import apply_feedback
                apply_feedback(data, ROOT)
                if include_next:
                    if __package__:
                        from .mod_next_runtime_data import append_next
                    else:
                        from mod_next_runtime_data import append_next
                    append_next(data,ROOT)
    return data


def lua_asset_text(data):
    """同机体多套精确皮肤配装合并预加载清单，组合掩码取并集。"""
    aircraft = {}
    for plane in data['planes']:
        if plane.get('models_disabled',False):continue
        entries = aircraft.setdefault(plane.get('asset_code',plane['code']),{})
        for mask,plan in enumerate(plane['plans'][1:],1):
            for pool,index in enumerate(plan['variants'],1):
                if index>=0:entries[index,pool]=entries.get((index,pool),0)|(1<<mask)
    lua = '-- 独立挂架资源清单；由同一份七组合数据生成。\nreturn {\n'
    for code,entries in aircraft.items():
        rows=['{'+str(i)+',"'+data['assets'][i]+'",'+str(pool)+','+str(entries[i,pool])+'}' for i,pool in sorted(entries)]
        lua += '    '+code+'={' + ','.join(rows) + '},\n'
    return lua+'}\n'


if __name__=='__main__':
    data = build()
    encoded = json.dumps(data,ensure_ascii=False,separators=(',',':'))
    header = '// 由 build_runtime_mount_data.py 从七组合研究表生成，禁止手工改选位。\n#pragma once\n'
    header += 'const Json& mountExpansionData() { static const Json data=Json::parse(R"MSP('+encoded+')MSP");return data; }\n'
    (ROOT/'src/mount_expansion_data.hpp').write_bytes(header.encode('utf-8'))
    (ROOT/'dist/DualSP/Scripts/mount_assets.lua').write_bytes(lua_asset_text(data).encode('utf-8'))
    active = [plane for plane in data['planes'] if not plane.get('models_disabled',False)]
    native = sum(p.get('native_only',False) for plane in active for p in plane['plans'][1:])
    print('已生成静态布局记录',len(data['planes']),'生效',len(active),'组合决策',len(active)*7,
          '其中原生退让',native,'独立挂架资源',len(data['assets']))
