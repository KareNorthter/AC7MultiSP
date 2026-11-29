"""第二批已获作者授权的十七组机体；同包皮肤按准确类逐项读取。"""
from pathlib import Path
import json

BASES={
 'su34k':'Su-34K 2879.zip','su30mkm':'Su-30MKM 3585.zip','su33ubm':'Su-33UBM 2737.zip',
 'f15n':'F-15N 2382.zip','f15n2':'F-15M 3592.zip','fck1':'F-CK-1C 2870.zip',
 'f18c':'FA-18C 3065.zip','a4nk':'A-4NK 2563.zip','active':'F-15 ACTIVE 2548.zip',
 'su37u':'Su-37U 3380.zip','su25a':'Su-25TM 2216.zip','su25b':'Su-25TM 2216.zip',
 'm31m':'MiG-31M2 2381.zip','f18b3':'FA-18E 3518.zip','y141':'Yak-141 2724.zip',
 'f05e':'F-5 2246.zip','f20a':'F-5 2246.zip','f08e':'F-8E Crusader 3213.zip',
}

def targets(index):
    packages=json.loads(Path(index).read_text(encoding='utf-8'))
    result={};pawns={};native={}
    for code,archive in BASES.items():
        result[code]=archive;native[code]=code
        prefix='AcePlayerPawn_'+code+'_s'
        for pak in packages:
            if Path(pak['archive']).name!=archive:continue
            for member in pak['members']:
                stem=Path(member).stem
                if '/Pawn/Skin/' not in member or not member.endswith('.uasset') or not stem.startswith(prefix):continue
                alias=stem[len('AcePlayerPawn_'):]
                result[alias]=archive;native[alias]=code
                pawns[alias]='/Game/'+member.split('Nimbus/Content/',1)[1][:-7]
    return result,pawns,native
