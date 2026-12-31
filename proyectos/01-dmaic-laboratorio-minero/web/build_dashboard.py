from pathlib import Path
import json
root = Path(__file__).resolve().parents[1]
data = json.loads((root / 'results' / 'summary.json').read_text(encoding='utf8'))
template = (root / 'web' / 'dashboard_template.html').read_text(encoding='utf8')
(root / 'index.html').write_text(template.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':'))), encoding='utf8')
print('Dashboard actualizado.')
