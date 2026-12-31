"""Local hub commands. Python 3.11+, PyYAML."""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

import yaml

ROOT = Path(__file__).resolve().parents[1]
CARD = ROOT / 'collab/CURRENT_HANDOFF.md'
TASK = ROOT / 'collab/ACTIVE_TASK.md'
BOOK = ROOT / 'evidence/EVIDENCE_OR_SPEC_LEDGER.md'
STATE = ROOT / 'PROJECT_STATE.yaml'
AGENTS = ['CODEX', 'ANTIGRAVITY', 'HUMAN']
ROLES = ['ORCHESTRATE', 'BUILD', 'DIAGNOSE', 'AUDIT', 'WRITE']
REQUIRED = """AGENTS.md GEMINI.md .agent/rules/00-governance.md
.agent/workflows/boot.md .agent/workflows/audit.md .agent/workflows/handoff.md
.agent/workflows/build.md .agent/workflows/approve.md TEMPLATE_BOOTSTRAP.md
collab/reviews/README.md collab/archive/.gitkeep PROJECT_STATE.yaml DECISIONS.md CHANGELOG.md evidence/EVIDENCE_OR_SPEC_LEDGER.md
collab/CURRENT_HANDOFF.md collab/ACTIVE_TASK.md .gitignore scripts/hub_cli.py""".split()
LEAK = re.compile(r"""sk-[\w-]{16,}|gh[pousr]_[\w]{24,}|-----BEGIN (?:RSA |EC )?PRIVATE KEY-----|(?:api[_ -]?key|password|access_token|raw_text|private_data)["']?\s*[:=]\s*["']?[\w+/.-]{8,}""", re.I)


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        need(len(result) == len(node.value), 'duplicate YAML key')
        return result


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return path.read_text(encoding='utf-8-sig')


def local(name):
    path = (ROOT / name).resolve()
    need(name and not Path(name).anchor and path.is_relative_to(ROOT) and path.exists(),
         'invalid local path ' + name)
    return path


def state():
    s = yaml.load(read(STATE), Loader=UniqueLoader)
    need(s['profile'] in ('research', 'dev', 'study'), 'profile')
    need(isinstance(s['project_name'], str) and s['project_name'].strip(), 'project_name')
    need(isinstance(s['devices'], dict) and s['governance_authority']
         and s['governance_authority'] in s['devices'], 'authority')
    need(isinstance(s['slots'], dict), 'slots')
    for key, rows in s['slots'].items():
        need(isinstance(rows, list), key)
        ids = {a['id'] for a in rows}
        need(len(ids) == len(rows), 'duplicate id ' + key)
        for a in rows:
            need(a['status'] in ('ACTIVE', 'SUPERSEDED', 'PLANNED', 'PENDING'), key)
            need(a['device'] in s['devices'], key)
            if a['status'] == 'SUPERSEDED':
                need(a.get('replaced_by') in ids - {a['id']}, 'replacement ' + key)
        need(sum(a['status'] == 'ACTIVE' for a in rows) <= 1, 'conflict ' + key)
    return s


def active(s):
    for key, rows in s['slots'].items():
        for a in rows:
            if a['status'] == 'ACTIVE':
                yield key, a


def card():
    raw = read(CARD)
    need(len(raw.splitlines()) <= 60 and raw.startswith('---\n'), 'card length/header')
    meta, body = raw[4:].split('\n---\n', 1)
    h = yaml.load(meta, Loader=UniqueLoader)
    datetime.fromisoformat(str(h['updated_at']))
    for k, r in [('active_writer', 'active_role'), ('last_agent', 'last_role'),
                 ('next_recommended_agent', 'next_recommended_role')]:
        need((h[k] == h[r] == 'NONE') or
             (h[k] in AGENTS and h[r] in ROLES), k)
    return h, body


def brief():
    s = state()
    h, _ = card()
    lines = [f"{s['project_name']} | {s['profile']} | {s.get('current_phase', 'INIT')}",
             'governance_authority ' + s['governance_authority'],
             f"active_writer {h['active_writer']} | active_role {h['active_role']}"]
    rows = list(active(s))
    lines.append(f'ACTIVE {len(rows)}')
    lines.extend(f"{k} [{a['device']}] {a['path']}" for k, a in rows)
    task = next((x for x in read(TASK).splitlines() if x.strip() and not x.startswith('#')), '待填写')
    print(*lines, '工单 ' + task, sep='\n')


def resolve(key):
    s = state()
    rows = [a for k, a in active(s) if k == key]
    need(len(rows) == 1, 'no unique ACTIVE for ' + key)
    a = rows[0]
    path = str(local(a['path'])) if a['device'] == s['governance_authority'] else None
    print(json.dumps(dict(a, abs_path=path, sha256=a.get('sha256')), ensure_ascii=False))


def assets(check):
    s = state()
    for k, a in active(s):
        need(isinstance(a['path'], str) and a['path'].strip(), k)
        if a['device'] == s['governance_authority']:
            p = local(a['path'])
            if check and 'sha256' in a:
                with p.open('rb') as f:
                    need(hashlib.file_digest(f, 'sha256').hexdigest() == a['sha256'], k)


def evidence():
    s = state()
    if s['profile'] == 'study':
        return
    if s['profile'] == 'dev':
        for name in ('spec', 'tests'):
            p = local(s['entrypoints'][name])
            need(p.is_file() and p.stat().st_size, name)
        return
    book = read(BOOK)
    refs = re.findall(r'\]\((<[^>]+>|[^)\n]+)\)', book)
    refs += re.findall(r'(?m)^\s*\[[^\]]+\]:\s*(\S+)', book)
    refs += [v for v in re.findall(r'\x60([^\x60\n]+)\x60', book)
             if '/' in v or '\\' in v or re.search(r'\.[a-zA-Z]\w*$', v)]
    for v in refs:
        v = v.strip().strip('<>')
        if not re.match(r'https?://|mailto:|#', v):
            local(unquote(v.split('#')[0]))
    token = r'\bEVID-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*'
    ids = re.findall('(?m)^#+ +(' + token + r')\b', book)
    need(len(ids) == len(set(ids)), 'duplicate evidence ID')
    for name in s.get('manuscripts', []):
        base = local(name)
        for p in ([base] if base.is_file() else base.rglob('*')):
            if p.suffix.lower() in {'.md', '.tex', '.qmd', '.txt'} and p.is_file():
                need(p.resolve().is_relative_to(ROOT), 'external manuscript')
                missing = set(re.findall(token, read(p))) - set(ids)
                need(not missing, str(missing))


def safety():
    paths = {ROOT/x for x in REQUIRED if not x.endswith('.py')}
    for d in ['collab', 'docs', 'evidence', '.agent']:
        paths.update(p for p in (ROOT/d).rglob('*') if p.is_file()
                     and p.suffix.lower() in {'.md', '.txt', '.yaml', '.yml', '.json', '.csv'})
    for p in paths:
        need(not LEAK.search(read(p)), 'inspect ' + str(p.relative_to(ROOT)))


def isolation():
    rules = read(ROOT/'.gitignore').splitlines()
    for rule in '.venv*/ .env .env.* secrets/ private/ data/ *.key *.pem *.zip *.parquet *.pt'.split():
        need(rule in rules, rule)


def verify(check):
    failed = False
    tests = [('files', lambda: [need(local(x).is_file(), x) for x in REQUIRED]),
             ('state', state), ('assets', lambda: assets(check)), ('handoff', card),
             ('evidence', evidence), ('safety', safety), ('isolation', isolation)]
    for name, test in tests:
        try:
            test()
            print('PASS', name)
        except Exception as exc:
            failed = True
            print('FAIL', name, type(exc).__name__ if isinstance(exc, yaml.YAMLError) else exc)
    return int(failed)


def mutate(a):
    # Exclusive creation protects the read-modify-replace operation.
    guard = CARD.with_suffix('.guard')
    with guard.open('x'):
        pass
    try:
        now = datetime.now().astimezone()
        h, body = card()
        if a.command == 'lock':
            need(h['active_writer'] in ('NONE', a.agent) or a.force, 'busy')
            h.update(active_writer=a.agent, active_role=a.role)
        else:
            need((h['active_writer'], h['active_role']) == (a.agent, a.role), 'not owner')
            need(a.summary.strip() and len(a.summary.splitlines()) == 1
                 and not LEAK.search(a.summary), 'invalid summary')
            if not a.keep_lock:
                h.update(active_writer='NONE', active_role='NONE')
            h.update(last_agent=a.agent, last_role=a.role,
                     next_recommended_agent=a.next, next_recommended_role=a.next_role)
            body = '# 交接\n' + a.summary.strip() + '\n详见 ACTIVE_TASK.md。\n'
        h['updated_at'] = now.isoformat()
        content = '---\n' + yaml.safe_dump(h, sort_keys=False) + '---\n' + body
        need(len(content.splitlines()) <= 60, 'shorten card')
        if a.command == 'handoff':
            dest = CARD.parent/'archive'/f'{now:%Y%m%d_%H%M%S_%f}_{a.agent}.md'
            with dest.open('xb') as f:
                f.write(CARD.read_bytes())
        tmp = CARD.with_suffix('.new')
        with tmp.open('x', encoding='utf8') as f:
            f.write(content)
        os.replace(tmp, CARD)
        print(h['active_writer'], h['active_role'])
    finally:
        guard.unlink()


def review(a):
    h, _ = card()
    need((h['active_writer'], h['active_role']) == (a.agent, 'AUDIT'), 'AUDIT lock required')
    need(h['last_role'] != 'BUILD' or h['last_agent'] != a.agent, 'self-review')
    need(re.fullmatch(r'[\w-]{1,70}', a.topic), 'invalid topic')
    path = CARD.parent/'reviews'/f'{datetime.now():%Y%m%d_%H%M%S_%f}_{a.topic}_{a.agent}.md'
    with path.open('x', encoding='utf8') as f:
        f.write(f"""# {a.topic} · 独审 {a.agent}
执行者 / 版本 / 输入 SHA-256
- [ ] 复算或测试命令、预期、实测与差异
- [ ] 防泄露检查
- [ ] 口径或规格一致性与来源路径
## 问题清单与整改复验
裁决选项 PENDING | PASS | CHANGES_REQUESTED
VERDICT: PENDING
""")
    print(path)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('brief')
    sub.add_parser('resolve').add_argument('slot')
    sub.add_parser('verify').add_argument('--check-sha', action='store_true')
    for name in ['lock', 'handoff', 'review-init']:
        p = sub.add_parser(name)
        p.add_argument('--agent', choices=AGENTS, required=True)
        if name == 'review-init':
            p.add_argument('topic')
            continue
        p.add_argument('--role', choices=ROLES, required=True)
        if name == 'lock':
            p.add_argument('--force', action='store_true')
        else:
            p.add_argument('--next', choices=AGENTS, required=True)
            p.add_argument('--next-role', choices=ROLES, required=True)
            p.add_argument('--summary', required=True)
            p.add_argument('--keep-lock', action='store_true')
    a = parser.parse_args()
    if a.command == 'brief':
        brief()
    elif a.command == 'verify':
        return verify(a.check_sha)
    elif a.command == 'resolve':
        resolve(a.slot)
    elif a.command == 'review-init':
        review(a)
    else:
        mutate(a)


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf8')
    try:
        sys.exit(main())
    except Exception as exc:
        sys.exit(type(exc).__name__ if isinstance(exc, yaml.YAMLError) else str(exc))
