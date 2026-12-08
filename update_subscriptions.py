import base64, json, os, re, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import unquote
import yaml

ROOT = Path(__file__).resolve().parent
CFG = ROOT / 'sources.json'
OUT = ROOT / 'generated'
LIMIT = 60


def fetch(url):
    req = Request(url, headers={'User-Agent': 'Egern-Node-Cap/1.0'})
    with urlopen(req, timeout=45) as r:
        return r.read().decode('utf-8-sig', errors='replace')


def maybe_b64(text):
    stripped = ''.join(text.split())
    if not stripped or re.search(r'(://|proxies:|proxy-groups:)', text, re.I):
        return text
    try:
        decoded = base64.b64decode(stripped + '=' * (-len(stripped) % 4), validate=True).decode('utf-8')
        if '://' in decoded or 'proxies:' in decoded or 'proxy-groups:' in decoded:
            return decoded
    except Exception:
        pass
    return text


def uri_name(line):
    line = line.strip()
    if '#' in line:
        return unquote(line.rsplit('#', 1)[1])
    # VMess names may be stored in base64 JSON payload.
    if line.lower().startswith('vmess://'):
        try:
            raw = line.split('://', 1)[1]
            obj = json.loads(base64.b64decode(raw + '=' * (-len(raw) % 4)))
            return str(obj.get('ps') or obj.get('name') or '')
        except Exception:
            return ''
    return ''


def parse_source(raw):
    raw = maybe_b64(raw).strip()
    try:
        obj = yaml.safe_load(raw)
    except Exception:
        obj = None
    if isinstance(obj, dict) and isinstance(obj.get('proxies'), list):
        proxies = obj['proxies']
        return ('yaml', obj, proxies)
    # Plain subscription list: keep URI lines and comments/blank lines are discarded.
    lines = [x.strip() for x in raw.splitlines() if x.strip() and not x.lstrip().startswith(('#', ';'))]
    uri_lines = [x for x in lines if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', x)]
    if uri_lines:
        return ('text', None, uri_lines)
    raise ValueError('Kaynak tanınamadı: Clash YAML içinde proxies listesi veya URI satırları bulunamadı.')


def item_name(kind, item):
    if kind == 'yaml':
        if isinstance(item, dict):
            return str(item.get('name') or item.get('tag') or '')
        return str(item)
    return uri_name(item)


def main():
    data = json.loads(CFG.read_text(encoding='utf-8'))
    OUT.mkdir(exist_ok=True)
    errors, report = [], []
    for policy in data['policies']:
        name, url = policy['name'], policy['url']
        try:
            raw = fetch(url)
            kind, obj, items = parse_source(raw)
            pattern = re.compile(policy['filter']) if policy.get('filter') else None
            if pattern:
                items = [x for x in items if pattern.search(item_name(kind, x))]
            selected = items[:int(data.get('limit_per_policy', LIMIT))]
            if not selected:
                raise ValueError('Filtre sonrası node kalmadı; boş dosya yayımlanmadı.')
            if kind == 'yaml':
                obj['proxies'] = selected
                rendered = yaml.safe_dump(obj, allow_unicode=True, sort_keys=False)
                suffix = '.yaml'
            else:
                rendered = '\n'.join(selected) + '\n'
                suffix = '.txt'
            (OUT / f'{name}{suffix}').write_text(rendered, encoding='utf-8')
            report.append(f'{name}: {len(selected)} / {len(items)} node')
        except Exception as e:
            errors.append(f'{name}: {e}')
    (OUT / 'REPORT.txt').write_text('\n'.join(report + ([''] if errors else []) + errors) + '\n', encoding='utf-8')
    print('\n'.join(report))
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
