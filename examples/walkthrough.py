"""运行一条可复算的制版演示，打印正常与边界结果。"""
import argparse
import json
import struct
import zlib
from contextlib import contextmanager
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from levelweft.examples import load_example
from levelweft.server import StudioServer


@contextmanager
def studio():
    with StudioServer(('127.0.0.1', 0)) as service:
        thread = Thread(target=service.serve_forever, daemon=True)
        thread.start()
        try:
            yield f'http://127.0.0.1:{service.server_port}'
        finally:
            service.shutdown()
            thread.join()


def request(base, action, data=None, *, status=200, raw=None):
    body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
    headers = {'Content-Type': 'application/json'} if body is not None else {}
    target = Request(base + '/levelweft/api/' + action, data=body, headers=headers)
    try:
        response = urlopen(target, timeout=12)
    except HTTPError as exc:
        response = exc
    with response:
        if response.status != status:
            raise RuntimeError(f'预期状态 {status}，实际为 {response.status}: {response.read()[:400]!r}')
        payload = response.read()
        if response.headers.get_content_type() == 'application/json':
            payload = json.loads(payload)
        return payload, response.headers.get('X-Levelweft-Proof')


def proof(base, recipe):
    result, identity = request(base, 'proof', recipe)
    if identity != result['proof_id']:
        raise RuntimeError('校样版号不一致。')
    return result


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def sample(base):
    with urlopen(base, timeout=5) as page:
        require('等纹'.encode() in page.read(), '没有加载工作台。')
    items, _ = request(base, 'examples')
    known, _ = request(base, 'examples/' + items[0]['id'])
    missing, _ = request(base, 'examples/absent', status=404)
    result = proof(base, known)
    return {'版样': [i['title'] for i in items], '图版': result['recipe']['title'], '缺席': missing['message']}


def sources(base):
    recipe = load_example('crosswind')
    initial = proof(base, recipe)
    recipe['sources'].append({'kind': 'slope', 'dx': 0.8, 'dy': -0.4, 'bias': 0.1})
    next_result = proof(base, recipe)
    require(initial['grid'] != next_result['grid'] and initial['svg'] != next_result['svg'], '叠加未进入图版。')
    recipe['sources'][-1]['dx'] = 25
    error, _ = request(base, 'proof', recipe, status=422)
    return {'叠加前': initial['grid'], '叠加后': next_result['grid'], '拒绝字段': error['field']}


def thresholds(base):
    recipe = load_example('crosswind')
    result = proof(base, recipe)
    empty = result['levels'][-1]
    require(empty['segments'] == 0 and any(level['segments'] for level in result['levels']), '空级与有效级未分开。')
    recipe['thresholds'][1] = recipe['thresholds'][0]
    error, _ = request(base, 'proof', recipe, status=422)
    return {'空级': empty['value'], '有效级数': sum(level['segments'] > 0 for level in result['levels']), '拒绝字段': error['field']}


def windows(base):
    recipe = load_example('cutglass')
    result = proof(base, recipe)
    ends = sum(level['window_ends'] for level in result['levels'])
    require(ends > 0 and result['grid']['excluded'] > 0, '遮罩没有切断线条。')
    recipe['windows'] = [{'x': 0, 'y': 0, 'radius': 10}]
    empty = proof(base, recipe)
    require(empty['grid']['included'] == 0 and all(not level['segments'] for level in empty['levels']), '全遮罩仍有线条。')
    return {'穿窗端点': ends, '遮罩格点': result['grid']['excluded'], '全遮罩': empty['grid']}


def probe(base):
    # 两条平面波和常数相加，四角依次是 2.1、-1.9、2.1、-1.9。
    recipe = load_example('crosswind') | {'bounds': [0, 0, 1, 1], 'view': None, 'grid': [2, 2], 'thresholds': [0]}
    recipe['sources'] = [{'kind': 'wave', 'kx': 0.5, 'ky': 0.5, 'amplitude': 2, 'phase': 0},
                         {'kind': 'slope', 'dx': 0, 'dy': 0, 'bias': 0.1}]
    left = {'recipe': recipe, 'probe': {'point': [0.5, 0.5], 'threshold_index': 0}}
    positive, _ = request(base, 'probe', left)
    recipe['sources'][1]['bias'] = -0.1
    negative, _ = request(base, 'probe', left)
    require(positive['state'] == negative['state'] == 'saddle' and positive['pairs'] != negative['pairs'], '鞍格方向没有改变。')
    masked, _ = request(base, 'probe', {'recipe': load_example('cutglass'), 'probe': {'point': [-0.35, -0.45], 'threshold_index': 4}})
    require(masked['state'] == 'masked' and masked['interpolated'] is None, '遮罩格仍有插值。')
    left['probe']['point'] = [1.1, 0.5]
    error, _ = request(base, 'probe', left, status=422)
    return {'正判别': positive['pairs'], '负判别': negative['pairs'], '遮罩格': masked['cell'], '拒绝字段': error['field']}


def viewport(base):
    recipe = load_example('cutglass')
    crop = proof(base, recipe)
    full = proof(base, recipe | {'view': None})
    for field in ('closed', 'open', 'window_ends', 'boundary_ends'):
        require([r[field] for r in crop['levels']] == [r[field] for r in full['levels']], '取景改变了全域拓扑。')
    require(crop['svg'] != full['svg'] and crop['projection'] != full['projection'], '取景没有进入图版。')
    error, _ = request(base, 'proof', recipe | {'view': [-4, -1, 2, 1]}, status=422)
    return {'局部': crop['projection'], '全幅': full['projection'], '拒绝字段': error['field']}


def ink(base):
    recipe = load_example('undertow')
    initial = proof(base, recipe)
    recipe['ink'] |= {'paper': '#eaddc4', 'width': 1.5, 'accent_every': 2}
    change = proof(base, recipe)
    require(change['levels'][0]['width'] > change['levels'][1]['width'] and initial['svg'] != change['svg'], '落墨未更新。')
    recipe['ink']['light'] = 'olive'
    error, _ = request(base, 'proof', recipe, status=422)
    return {'落墨宽度': [level['width'] for level in change['levels'][:4]], '拒绝字段': error['field']}


def svg(base):
    recipe = load_example('crosswind') | {'title': '风脊 < 矢量 & 校样'}
    receipt = proof(base, recipe)
    artwork, identity = request(base, 'print.svg', recipe)
    require(artwork.decode() == receipt['svg'] and identity == receipt['proof_id'], '矢量与校样不一致。')
    root = ElementTree.fromstring(artwork)
    require(root.find('{*}title').text == recipe['title'], '矢量题名无法回读。')
    count = len(root.findall('.//{*}path'))
    request(base, 'print.svg', recipe | {'version': 2}, status=422)
    return {'版号': identity, '非空图层': count, '画幅': root.get('viewBox')}


def png(base):
    recipe = load_example('cutglass')
    payload, identity = request(base, 'print.png', recipe)
    require(payload.startswith(b'\x89PNG\r\n\x1a\n'), '位图头不合法。')
    offset, pixels, tag = 8, None, None
    while offset < len(payload):
        length, kind = struct.unpack_from('>I4s', payload, offset)
        data = payload[offset + 8:offset + 8 + length]
        require(zlib.crc32(kind + data) == struct.unpack_from('>I', payload, offset + 8 + length)[0], '位图块校验失败。')
        if kind == b'IDAT':
            pixels = zlib.decompress(data)
        elif kind == b'tEXt':
            tag = data
        offset += 12 + length
    width, height = struct.unpack_from('>II', payload, 16)
    require(tag.endswith(identity.encode()) and [width, height] == recipe['sheet'][:2], '位图版号或尺寸不匹配。')
    paper = bytes.fromhex(recipe['ink']['paper'][1:])
    require(pixels[1:4] == paper and pixels != (b'\0' + paper * width) * height, '纸边或成像像素不正确。')
    error, _ = request(base, 'print.png', recipe | {'sheet': [160, 128, 80]}, status=422)
    return {'位图': [width, height], '版号': identity, '拒绝字段': error['field']}


def reuse(base):
    starting = load_example('cutglass')
    canonical, identity = request(base, 'recipe', starting)
    imported, same = request(base, 'recipe', canonical)
    require(imported == canonical and identity == same == proof(base, imported)['proof_id'], '配方回读后版号改变。')
    invalid, _ = request(base, 'recipe', raw=b'{"version":1,"version":1}', status=422)
    return {'版号': identity, '重复字段拒绝': invalid['field']}


FLOWS = {fn.__name__: fn for fn in (sample, sources, thresholds, windows, probe, viewport, ink, svg, png, reuse)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('flow', nargs='?', choices=FLOWS)
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    if args.list:
        print('\n'.join(FLOWS))
    elif args.flow is None:
        parser.error('请选择一条制版流程。')
    else:
        with studio() as base:
            print(json.dumps(FLOWS[args.flow](base), ensure_ascii=False))


if __name__ == '__main__':
    main()
