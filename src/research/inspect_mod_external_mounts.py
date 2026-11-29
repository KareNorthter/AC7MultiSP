"""只读提取指定Mod原包的挂载依赖；原料只写本任务Temp，不操作游戏。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
TARGETS = {
    'su27': 'Su-27 2139.zip', 'f14b': 'F-14B 2219.zip',
    'rflc': 'Rafale C 3035.zip', 'su27m': 'Su-27M 2930.zip',
    'su27mks': 'Su-27M 2930.zip', 'f15cx': 'F-15CX 2671.zip',
    'f15d': 'F-15D 2957.zip', 'su27ub': 'Su-27UB 3345.zip',
    'active': 'F-15 ACTIVE 2548.zip', 'su35sx': 'SU-35SX 3007.zip',
}
BASE_FILES = {
    'Su-27 2139.zip': ('~FlankerB_Base_P.pak', '~~FlankerB_Addon_P.pak'),
    'F-15CX 2671.zip': ('~~~~F-15CX_BASE_P.pak',),
    'F-15D 2957.zip': ('~~~F-15D_BASE_P.pak',),
    'Rafale C 3035.zip': ('~~~Rafale C_ADDON MODULE_P.pak',),
    'J-15T 3738.zip': ('~~~J-15T_BASE-ADDON_P.pak',),
}


def main(args, targets=None, pawn_packages=None, native_codes=None):
    """每架只取其原包和原版依赖，禁止混用其他Mod的同名武器。"""
    out = args.output.resolve()
    if not out.is_relative_to(ROOT/'Temp/tasks') or (out.exists() and not args.resume):
        raise ValueError('输出必须是本工作树任务Temp中的新目录')
    source = args.source_root.resolve(strict=True)
    tools = source/'tools'
    static = source/'Temp/ace7-aircraft-static-20261020'
    sys.path[:0] = [str(tools/'test-python'), str(source/'src'), str(static), str(ROOT/'src/research')]
    from decode_tables import members, read_member, decode_asset
    from summarize_mount_assets import properties, resolve
    packages = json.loads((static/'download-paks.json').read_text(encoding='utf-8'))
    game = args.paks_root.resolve(strict=True)
    native = [{'path': str(game/name), 'members': members(game/name)} for name in
              ('pakchunk0-WindowsNoEditor.pak', 'pakchunk0-WindowsNoEditor_0_P.pak')]
    out.mkdir(parents=True, exist_ok=args.resume)
    manifest, planes = [], []
    for code, archive in (TARGETS if targets is None else targets).items():
        own = [p for p in packages if Path(p['archive']).name == archive]
        if archive in BASE_FILES:
            own = [p for p in own if Path(p['path']).name in BASE_FILES[archive]]
        if not own:
            raise ValueError('缺少原包索引：'+archive)
        # 覆盖仅发生于明确的原版更新包和该机原包，原包之间同名差异即停止。
        lookup = {}
        for pak in native+own:
            for name in pak['members']:
                if not name.endswith('.uasset') or 'Nimbus/Content/' not in name:
                    continue
                package = '/Game/'+name.split('Nimbus/Content/', 1)[1][:-7]
                prior = lookup.get(package)
                if pak in own and prior and prior[0] in own:
                    a = read_member(Path(prior[0]['path']), prior[0]['members'][prior[1]])
                    b = read_member(Path(pak['path']), pak['members'][name])
                    if a != b:
                        raise ValueError('该原包内存在同名不同内容，需明确选件：'+package)
                lookup[package] = (pak, name)
        cache = {}

        def load(package):
            if package in cache:
                return cache[package]
            if package not in lookup:
                raise ValueError('缺少依赖，不猜补：'+code+' '+package)
            pak, name = lookup[package]
            ident = hashlib.sha256((pak['path']+name).encode()).hexdigest()[:16]
            folder = out/'assets'/ident
            folder.mkdir(parents=True, exist_ok=True)
            original = folder/Path(name).name
            target = folder/'decoded'/original.name
            parsed = target.with_suffix('.json')
            if not parsed.exists():
                a = read_member(Path(pak['path']), pak['members'][name])
                b = read_member(Path(pak['path']), pak['members'][name[:-7]+'.uexp'])
                original.write_bytes(a)
                original.with_suffix('.uexp').write_bytes(b)
                da, db = decode_asset(name, a, b)
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(da)
                target.with_suffix('.uexp').write_bytes(db)
                result = subprocess.run([str(tools/'assets/UAssetGUI.exe'), 'tojson', str(target),
                    str(parsed), 'VER_UE4_18'], env=dict(os.environ, DOTNET_ROOT_X64=str(tools/'dotnet8')),
                    capture_output=True, encoding='utf-8', timeout=30)
                if result.returncode or not parsed.is_file():
                    raise RuntimeError('资源转换失败：'+name+' '+result.stderr)
            doc = json.loads(parsed.read_text(encoding='utf-8-sig'))
            cache[package] = doc
            manifest.append(dict(code=code, pak=pak['path'], asset=name, package=package, json=str(parsed),
                encrypted_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
                decoded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                json_sha256=hashlib.sha256(parsed.read_bytes()).hexdigest()))
            return doc

        def reference(doc, index):
            if not index:
                return None
            item = doc['Exports'][index-1] if index > 0 else doc['Imports'][-index-1]
            name = item['ObjectName']
            while item.get('OuterIndex', 0) < 0:
                item = doc['Imports'][-item['OuterIndex']-1]
                if item['ObjectName'].startswith('/Game/'):
                    return dict(name=name, package=item['ObjectName'])
            return dict(name=name, package=None)

        chain, configs, components = [], [{}, {}, {}], [{}, {}, {}]
        package = (pawn_packages or {}).get(code, '/Game/Blueprint/Player/Pawn/AcePlayerPawn_'+code)
        while package:
            doc = load(package)
            chain.append((package, doc))
            cls = next(e for e in doc['Exports'] if e['ObjectName'] == Path(package).name+'_C')
            parent = reference(doc, cls['SuperIndex'])
            package = parent['package'] if parent else None
        for package, doc in reversed(chain):
            for exp in doc['Exports']:
                props = properties(exp)
                if exp['ObjectName'] == 'PlayerWeaponActivator':
                    for k in range(3):
                        for key, val in props.get('SpecialWeaponConfig'+str(k+1), {}).items():
                            configs[k][key] = reference(doc, val) if key == 'WeaponClass' else val
                for k in range(3):
                    if exp['ObjectName'] == 'SWP'+str(k+1)+'_GEN_VARIABLE':
                        components[k].update({key: reference(doc, val) if key in ('StaticMesh', 'SkeletalMesh') else val
                                              for key, val in props.items()})
                        components[k]['component_class'] = resolve(doc, exp['ClassIndex'])
        context = []
        for package, doc in chain:
            for exp in doc['Exports']:
                if exp['ObjectName'] != 'PlaneBodyMesh':
                    continue
                props = properties(exp)
                if props.get('SkeletalMesh'):
                    ref = reference(doc, props['SkeletalMesh'])
                    body = load(ref['package'])
                    be = next(e for e in body['Exports'] if e['ObjectName'].casefold() == ref['name'].casefold())
                    skeleton = reference(body, properties(be)['Skeleton'])
                    load(skeleton['package'])
                    context.append(dict(role='body', mesh=ref, skeleton=skeleton))
        # 只取明确的机体/兵装动画，不递归复制材质、音频或游戏资源。
        native_code = (native_codes or {}).get(code, code)
        for package in tuple(lookup):
            stem = Path(package).name
            if stem in (native_code+'_AnimBP', 'PartsAnimationConfig_'+native_code, native_code+'_SWP3_AnimBP', native_code+'_SWP3_Anim'):
                load(package)
        groups = []
        for config, component in zip(configs, components):
            mesh = component.get('SkeletalMesh') or component.get('StaticMesh')
            if not mesh or not mesh['package']:
                raise ValueError('未找到完整挂架引用：'+code)
            rack = load(mesh['package'])
            export = next(e for e in rack['Exports'] if e['ObjectName'].casefold() == mesh['name'].casefold())
            socket_doc, socket_export = rack, export
            if component['component_class'] == 'SkeletalMeshComponent':
                skeleton = reference(rack, properties(export)['Skeleton'])
                socket_doc = load(skeleton['package'])
                socket_export = next(e for e in socket_doc['Exports'] if e['ObjectName'] == skeleton['name'])
            sockets = [properties(socket_doc['Exports'][i-1]) for i in properties(socket_export).get('Sockets', [])]
            current = config['WeaponClass']
            weapon_chain, defaults, meshes = [], {}, []
            while current and current['package']:
                doc = load(current['package'])
                weapon_chain.append(current)
                cls = next(e for e in doc['Exports'] if e['ObjectName'] == current['name'])
                default = next(e for e in doc['Exports'] if e['ObjectName'] == 'Default__'+current['name'])
                for key, val in properties(default).items():
                    if key in ('WeaponID', 'MaxLoadedCount', 'bFireAllInOneShot', 'LoadTime'):
                        defaults.setdefault(key, val)
                for exp in doc['Exports']:
                    props = properties(exp)
                    if props.get('StaticMesh'):
                        ref = reference(doc, props['StaticMesh'])
                        meshes.append(dict(object=exp['ObjectName'], **ref))
                current = reference(doc, cls['SuperIndex'])
            visible = next((m for m in meshes if m['object'] == 'Static Mesh' and m['package']), None)
            if visible:
                load(visible['package'])
            groups.append(dict(config=config, component=component, sockets=sockets,
                weapon_chain=weapon_chain, unparsed_parent=current, defaults=defaults, meshes=meshes))
        planes.append(dict(code=code, pawn_chain=[p for p, _ in chain], context=context, groups=groups))
        print(code, [(g['component']['component_class'], len(g['sockets']), g['defaults']) for g in groups], flush=True)
        if getattr(args,'progress',False):
            # 大批皮肤逐项保留已完成来源；中断不把未完成项伪装成完整检查。
            (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            (out/'inspection.json').write_text(json.dumps(planes,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    (out/'inspection.json').write_text(json.dumps(planes, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--paks-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--resume', action='store_true', help='复用同一输入的已解析原料，补齐中断的摘要')
    main(parser.parse_args())
