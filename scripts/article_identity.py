"""Persistent article identity with a portable UUID in each managed source.

UUIDs own outputs. managed.json remains a compatibility path index. A slug or
filename can reconnect only a unique, previously owned, absent source.
"""
import copy
import hashlib
import json
import re
import uuid
import yaml
from pathlib import Path
from obsidian_assets import checked_relative

REGISTRY = Path('.saane-preview/articles.json')
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def coordinates(output):
    m = re.fullmatch(r'content/(research)/([a-z0-9]+(?:-[a-z0-9]+)*)\.md', output)
    if not m:
        m = re.fullmatch(r'content/(projects)/([a-z0-9]+(?:-[a-z0-9]+)*)/index\.md', output)
    if not m:
        raise ValueError('Invalid owned article output: ' + str(output))
    return m[1], m[2]


def plan(config, previous, paths, root, metadata, excluded=()):
    """Pure planning: no migration or ownership change until sync commits."""
    config = copy.deepcopy(config)
    vault = Path(config['vault'])
    excluded = set(excluded)
    registry_path = root / REGISTRY
    raw = json.loads(registry_path.read_text(encoding='utf-8-sig')) if registry_path.exists() else {'version': 1, 'articles': {}}
    if raw.get('version') != 1 or not isinstance(raw.get('articles'), dict):
        raise ValueError('Invalid identity registry; restore backup')
    records = copy.deepcopy(raw['articles'])
    outputs = {}; sources = {}
    for aid, record in records.items():
        if str(uuid.UUID(aid)) != aid:
            raise ValueError('Invalid registry UUID')
        section, slug = coordinates(record['output'])
        if record['section'] != section or record['slug'] != slug:
            raise ValueError('Identity registry URL mismatch')
        for source in [record['source']]+record.get('source_history',[]):
            if not (vault/checked_relative(source)).resolve().is_relative_to(vault.resolve()):
                raise ValueError('Identity source escapes vault')
        if not (root/record['output']).resolve().is_relative_to((root/'content').resolve()):
            raise ValueError('Identity output escapes content')
        output = record['output'].casefold()
        if output in outputs or record['source'] in sources:
            raise ValueError('Ambiguous registry ownership')
        outputs[output] = aid; sources[record['source']] = aid
    for source, output in previous.items():
        if not (vault/checked_relative(source)).resolve().is_relative_to(vault.resolve()):
            raise ValueError('Managed source escapes vault')
        section, slug = coordinates(output)
        aid = outputs.get(output.casefold())
        if aid:
            if records[aid]['source'] != source:
                raise ValueError('Registry/path index ownership conflict: ' + source)
            continue
        aid = str(uuid.uuid4())
        records[aid] = dict(source=source, output=output, section=section, slug=slug)
        outputs[output.casefold()] = aid; sources[source] = aid
    # The UUID registry remains authoritative if the compatibility index is lost.
    previous = {r['source']: r['output'] for r in records.values()}
    notes = {}; errors = {}; events = []; matches = {}; ids = {}; filenames = {}
    for path in paths:
        if path.suffix.lower() != '.md': continue
        key = path.relative_to(vault).as_posix()
        filenames.setdefault(path.name.casefold(), []).append(key)
        try:
            meta, _ = metadata(path.read_text(encoding='utf-8-sig'))
        except (ValueError, OSError, yaml.YAMLError):
            continue
        notes[key] = meta
        value = meta.get('article_id')
        if value is not None:
            try:
                value = str(uuid.UUID(str(value)))
            except ValueError:
                errors[key] = 'IDENTITY CONFLICT: article_id must be a UUID'; continue
            ids.setdefault(value, []).append(key)
    for aid, keys in ids.items():
        if len(keys) > 1:
            for key in keys: errors[key] = 'Duplicate article_id ' + aid + ': ' + ', '.join(keys)
    claims = {}
    for key, meta in notes.items():
        if key in excluded or key in errors: continue
        section = meta.get('website_section')
        if key in sources and section is None and meta.get('publish') is not True:
            section=records[sources[key]]['section']
        if section not in ('research', 'projects') and key not in sources: continue
        field = 'projects' if section == 'projects' else 'notes'
        approved = config.get(field, {}).get(key, {})
        explicit = str(uuid.UUID(str(meta['article_id']))) if meta.get('article_id') is not None else None
        slug = meta.get('slug') or approved.get('slug')
        aid = None; method = None
        if explicit:
            if explicit in records: aid = explicit; method = 'persistent UUID'
            elif key in sources:
                errors[key] = 'IDENTITY CONFLICT: article_id differs from registered UUID'; continue
        if aid is None and key in sources:
            aid = sources[key]; method = 'registered source'
        if aid is None and not explicit:
            tiers = [
                ('slug', [i for i,r in records.items() if r['section'] == section and r['slug'] == slug]) if slug else ('slug', []),
                ('source hash', [i for i,r in records.items() if r['section'] == section and not (vault/r['source']).exists() and r.get('source_sha256') == digest(vault/key)]),
                ('unique filename', [i for i,r in records.items() if r['section'] == section and not (vault/r['source']).exists() and Path(r['source']).name.casefold() == Path(key).name.casefold()]),
            ]
            for method, candidates in tiers:
                if not candidates: continue
                if len(candidates) != 1 or (method == 'unique filename' and len(filenames[Path(key).name.casefold()]) != 1):
                    errors[key] = 'AMBIGUOUS IDENTITY: ' + method + ' matches multiple sources'; break
                aid = candidates[0]; break
        if key in errors: continue
        if aid is None:
            if explicit and slug and any(r['section'] == section and r['slug'] == slug for r in records.values()):
                errors[key] = 'OWNERSHIP CONFLICT: new article_id cannot claim existing slug'
            continue
        record = records[aid]; old = record['source']
        if old != key and (vault/old).exists() and not (vault/old).samefile(vault/key):
            errors[key] = 'OWNERSHIP CONFLICT: Output still owned by existing source: ' + old; continue
        if section != record['section'] or (slug and slug != record['slug']):
            errors[key] = 'IDENTITY CONFLICT: Source URL changed; migrate explicitly'; continue
        target = root/record['output']
        if record.get('output_sha256') and target.exists() and digest(target) != record['output_sha256']:
            errors[key] = 'OWNERSHIP CONFLICT: managed output changed outside sync: ' + record['output']; continue
        matches[key] = (aid, method)
        claims.setdefault(aid, []).append(key)
    for aid, keys in claims.items():
        if len(keys) > 1:
            for key in keys: errors[key] = 'AMBIGUOUS IDENTITY: multiple notes claim UUID ' + aid + ': ' + ', '.join(keys)
    for key, (aid, method) in matches.items():
        if key in errors: continue
        record = records[aid]; old = record['source']
        field = 'projects' if record['section'] == 'projects' else 'notes'
        info = dict(config.get(field, {}).get(old, {}))
        if not info and key not in config.get(field, {}):info['_identity_only']=True
        info.update(config.get(field, {}).get(key, {}))
        info.update(slug=record['slug'], output=record['output'], url='/' + record['section'] + '/' + record['slug'] + '/')
        config.setdefault(field, {}).pop(old, None)
        config[field][key] = info
        if old != key:
            previous.pop(old, None); previous[key] = record['output']
            kind = 'RENAME' if Path(old).name != Path(key).name else 'RELOCATION'
            events.append((key, f'{kind} DETECTED: {notes[key].get("title", Path(key).stem)}\nPrevious source: {old}\nCurrent source: {key}\nIdentity: Matched ({method}; {aid})\nSlug: {record["slug"]}\nOwnership: Verified\nAction: Source path updated\nStatus: SYNC OK'))
        if old != key:
            record['source_history']=list(dict.fromkeys(record.get('source_history',[])+[old]))
        config.setdefault('source_history',{})[key]=record.get('source_history',[])
        record['source'] = key
    return config, previous, records, errors, events


def committed_registry(records, managed, vault, root, pending, metadata, excluded):
    result = {}; source_updates = {}
    by_output = {r['output']: (aid, r) for aid,r in records.items()}
    for source, output in managed.items():
        aid, record = by_output.get(output, (None, {}))
        record = dict(record)
        section, slug = coordinates(output)
        path = vault/source
        if aid is None:
            meta, _ = metadata(path.read_text(encoding='utf-8-sig'))
            aid = str(uuid.UUID(str(meta['article_id']))) if meta.get('article_id') else str(uuid.uuid4())
        if aid in result: raise ValueError('Duplicate article_id: ' + aid)
        record.update(source=source, output=output, section=section, slug=slug)
        if source not in excluded and path.is_file():
            raw=path.read_bytes()
            stamped=stamp_uuid(raw,aid,metadata)
            if stamped!=raw:source_updates[source]=stamped
            record['source_sha256']=hashlib.sha256(stamped).hexdigest()
        data = pending.get(Path(output))
        if data is not None: record['output_sha256'] = hashlib.sha256(data).hexdigest()
        elif (root/output).is_file() and not record.get('output_sha256'): record['output_sha256'] = digest(root/output)
        result[aid] = record
    return json.dumps({'version': 1, 'articles': result}, indent=2, ensure_ascii=False).encode(), source_updates


def stamp_uuid(raw, aid, metadata):
    """Insert one property without reserializing YAML, changing BOM or line endings."""
    meta, _=metadata(raw.decode('utf-8-sig'))
    if meta.get('article_id') is not None:
        if str(uuid.UUID(str(meta['article_id'])))!=aid:
            raise ValueError('IDENTITY CONFLICT: source UUID changed during sync')
        return raw
    opening=re.match(rb'\A(?:\xef\xbb\xbf)?\s*---\r?\n',raw)
    newline=b'\r\n' if b'\r\n' in raw else b'\n'
    field=b'article_id: '+aid.encode('ascii')+newline
    if opening:
        return raw[:opening.end()]+field+raw[opening.end():]
    bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    return bom+b'---'+newline+field+b'---'+newline+raw[len(bom):]
