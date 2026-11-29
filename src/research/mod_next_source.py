"""第二批原包依赖读取；复用已核JSON，补取明确引用，不混用其他机体包。"""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from mod_next_catalog import BASES

ROOT=Path(__file__).resolve().parents[2]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def reference(doc,index):
    if not index:return None
    item=doc['Exports'][index-1] if index>0 else doc['Imports'][-index-1];name=item['ObjectName']
    while item.get('OuterIndex',0)<0:
        item=doc['Imports'][-item['OuterIndex']-1]
        if item['ObjectName'].startswith('/Game/'):return dict(name=name,package=item['ObjectName'])
    return dict(name=name,package=None)

class Source:
    def __init__(self,folder,tools=Path('E:/AC7_MultiSP/tools')):
        self.folder=Path(folder);self.tools=tools
        self.manifest=json.loads((self.folder/'manifest.json').read_text(encoding='utf-8'))
        self.inspected={r['code']:r for r in json.loads((self.folder/'inspection.json').read_text(encoding='utf-8'))}
        self.cache={};self.index=None;self.native=None
        sys.path[:0]=[str(tools/'test-python'),'E:/AC7_MultiSP/Temp/ace7-aircraft-static-20261020']
    def load(self,code,package):
        key=code,package
        if key in self.cache:return self.cache[key]
        matches=[r for r in self.manifest if r['code']==code and r['package']==package]
        if matches:
            row,=matches;path=Path(row['json'])
            if sha(path)!=row['json_sha256']:raise ValueError('原料改变：'+package)
        else:
            from decode_tables import members,read_member,decode_asset
            if self.index is None:
                self.index=json.loads(Path('E:/AC7_MultiSP/Temp/ace7-aircraft-static-20261020/download-paks.json').read_text(encoding='utf-8'))
                game=Path('E:/SteamLibrary/steamapps/common/ACE COMBAT 7/Game/Content/Paks')
                self.native=[dict(path=str(game/n),members=members(game/n)) for n in ('pakchunk0-WindowsNoEditor.pak','pakchunk0-WindowsNoEditor_0_P.pak')]
            base=code.split('_s')[0];archive=BASES[base]
            member='../../../Nimbus/Content/'+package.removeprefix('/Game/')+'.uasset'
            options=[p for p in self.native+[p for p in self.index if Path(p['archive']).name==archive] if member in p['members']]
            if not options:raise ValueError('缺少明确依赖：'+code+' '+package)
            pak=options[-1];a=read_member(Path(pak['path']),pak['members'][member]);b=read_member(Path(pak['path']),pak['members'][member[:-7]+'.uexp'])
            folder=self.folder/'dependencies'/hashlib.sha256((pak['path']+member).encode()).hexdigest()[:16]
            folder.mkdir(parents=True,exist_ok=True);path=folder/(Path(package).name+'.json')
            if not path.exists():
                da,db=decode_asset(member,a,b);asset=path.with_suffix('.uasset');asset.write_bytes(da);asset.with_suffix('.uexp').write_bytes(db)
                result=subprocess.run([str(self.tools/'assets/UAssetGUI.exe'),'tojson',str(asset),str(path),'VER_UE4_18'],
                    env=dict(os.environ,DOTNET_ROOT_X64=str(self.tools/'dotnet8')),capture_output=True,timeout=30)
                if result.returncode or not path.exists():raise ValueError('明确依赖解析失败：'+package)
            self.manifest.append(dict(code=code,package=package,pak=pak['path'],asset=member,json=str(path.resolve()),json_sha256=sha(path),encrypted_sha256=hashlib.sha256(a).hexdigest()))
        doc=json.loads(path.read_text(encoding='utf-8-sig'));self.cache[key]=doc;return doc
    def save(self):
        (self.folder/'manifest.json').write_text(json.dumps(self.manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
