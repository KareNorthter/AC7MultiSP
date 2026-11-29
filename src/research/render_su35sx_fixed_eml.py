"""将Su-35SX原炮体蒙皮到指定固定姿态，输出离线示意图，不改游戏资源。"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from read_cooked_skeletal_mount import read_skeletal_mesh, skin_points


def main(args):
    record = json.loads(args.layout.read_text(encoding='utf-8'))
    manifest = json.loads((args.source/'manifest.json').read_text(encoding='utf-8'))
    row, = [r for r in manifest if r['code']=='su35sx' and Path(r['package']).name=='su35sx_SWP3']
    doc = json.loads(Path(row['json']).read_text(encoding='utf-8-sig'))
    model = read_skeletal_mesh(doc, 'su35sx_SWP3')
    pose = {r['name']:(r['component_position'],r['component_rotation']) for r in record['fixed_eml_pose']['pose']}
    lod = model['lods'][0]
    points = skin_points(model, lod, pose)
    font = Path('C:/Windows/Fonts/msyh.ttc')
    title_font = ImageFont.truetype(str(font), 32)
    text_font = ImageFont.truetype(str(font), 21)
    image = Image.new('RGB', (1600, 1060), '#f1f4f6')
    draw = ImageDraw.Draw(image)
    draw.text((48, 30), 'Su-35SX · EML 固定炮体姿态候选', fill='#172d3c', font=title_font)
    draw.text((48, 82), '原炮体网格 + 原序列第100键；不播放展开/收回动画。此图是离线示意，不是游戏验收。', fill='#506674', font=text_font)
    for top, axes, label in [(150,(0,1),'俯视'), (550,(0,2),'侧视')]:
        draw.rounded_rectangle((40, top, 1560, top+365), radius=18, fill='white')
        draw.text((64, top+16), label, font=text_font, fill='#172d3c')
        ranges = [(min(p[a] for p in points),max(p[a] for p in points)) for a in axes]
        scale = min(1300/(ranges[0][1]-ranges[0][0]),250/max(ranges[1][1]-ranges[1][0],1))
        centers = [(a+b)/2 for a,b in ranges]
        def screen(p):
            return (800+(p[axes[0]]-centers[0])*scale,top+200-(p[axes[1]]-centers[1])*scale)
        other = next(a for a in range(3) if a not in axes)
        triangles = [lod['indices'][i:i+3] for i in range(0,len(lod['indices']),3)]
        triangles.sort(key=lambda t:sum(points[i][other] for i in t))
        for t in triangles:
            draw.polygon([screen(points[i]) for i in t], fill='#9aaab4', outline='#657c8a')
        mark = screen(record['fixed_eml_pose']['emitter_reference_position'])
        draw.ellipse((mark[0]-5,mark[1]-5,mark[0]+5,mark[1]+5),fill='#d95e31')
        draw.text((mark[0]+12,mark[1]+12),'原生炮口骨 sp31',font=text_font,fill='#b64b22')
    draw.text((48, 965), '展示姿态与弹药库存分开；原生武器类、Helios弹丸、伤害、冷却和开火机制保持。',fill='#506674',font=text_font)
    draw.text((48, 1001), '尚需接入姿态租约及显示/发射取位，并核对关闭模型、重建、补给、换机和失败归还。',fill='#506674',font=text_font)
    if args.output.exists():
        raise ValueError('不覆盖既有示意图')
    image.save(args.output)
    print(args.output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--layout',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    main(parser.parse_args())
