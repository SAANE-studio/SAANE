"""Publish selected Research and Project notes; stamp portable article IDs transactionally."""
import hashlib, json, os, re, shutil, unicodedata
from datetime import date
from pathlib import Path
import yaml
from import_obsidian import Importer
from project_sync import discover_projects
from obsidian_assets import checked_relative, ImportFailure
from article_identity import plan, committed_registry, REGISTRY

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'scripts/obsidian-publication.json'
FM=re.compile(r'\A\s*---\r?\n(.*?)\r?\n---(?:\r?\n|$)',re.S)

def metadata(text):
    match=FM.match(text)
    if not match:return {},text
    value=yaml.safe_load(match[1]) or {}
    if not isinstance(value,dict):raise ValueError('Metadata must be a YAML mapping')
    return value,text[match.end():]

def normalize_tags(value):
    """Normalize native Obsidian tags without changing the vault or category."""
    if value is None:return []
    if isinstance(value,str):value=re.split(r'[,\s]+',value.strip())
    if not isinstance(value,list) or any(not isinstance(tag,str) for tag in value):
        raise ValueError('tags must be a YAML list of strings or a tag string')
    result=[]
    for raw in value:
        raw=unicodedata.normalize('NFKC',raw).strip().lstrip('#').casefold()
        parts=[re.sub(r'[^\w-]+','-',part.strip()).strip('-') for part in raw.split('/')]
        tag='/'.join(part for part in parts if part)
        if tag and tag not in result:result.append(tag)
    return result

def files(vault):
    for directory, folders, names in os.walk(vault):
        folders[:]=[n for n in folders if not n.startswith('.')]
        for name in sorted(names):
            path=Path(directory)/name
            if not path.resolve().is_relative_to(vault.resolve()):continue
            yield path

def load_config(manifest_path):
    config=json.loads(Path(manifest_path).read_text(encoding='utf-8-sig'))
    if not isinstance(config,dict) or not isinstance(config.get('vault'),str):
        raise ValueError('Manifest requires a vault path')
    vault=Path(config['vault']).resolve()
    if not vault.is_dir():raise ValueError('Vault unavailable: '+str(vault))
    for section in ('notes','projects'):
        entries=config.get(section,{})
        if not isinstance(entries,dict):raise ValueError('Manifest '+section+' must be a mapping')
        for key,info in entries.items():
            if not isinstance(key,str) or not isinstance(info,dict):raise ValueError('Invalid manifest '+section+' entry')
            if not (vault/checked_relative(key)).resolve().is_relative_to(vault):raise ValueError('Manifest source escapes vault')
    return config

def fingerprint(manifest_path=MANIFEST):
    raw=Path(manifest_path).read_bytes(); config=load_config(manifest_path)
    vault=Path(config['vault']); digest=hashlib.sha256(raw)
    if not vault.is_dir():raise ValueError('Vault unavailable: '+str(vault))
    paths=list(files(vault))
    settings=vault/'.obsidian/app.json'
    if settings.is_file():
        if not settings.resolve().is_relative_to(vault.resolve()):raise ValueError('Attachment settings escape vault')
        paths.append(settings)
    # Content identity catches replacements that preserve both size and timestamp.
    # Include settings: Obsidian's attachment folder changes resolution semantics.
    for path in sorted(paths):
        name=str(path.relative_to(vault)).encode()
        digest.update(len(name).to_bytes(8,'big'));digest.update(name)
        digest.update(path.stat().st_size.to_bytes(8,'big'))
        with path.open('rb') as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b''):digest.update(chunk)
    return digest.hexdigest()

def first_image(body):
    # Read the converted article in display order, ignoring code examples.
    body = re.sub(r'(?ms)^\s*(`{3,}|~{3,})[^\n]*\n.*?^\s*\1\s*$', '', body)
    pattern = r'\{\{<\s*research-image\s+[^>]*?src="([^"]+)"|!\[[^\]]*\]\(([^\s)]+)\)'
    match = re.search(pattern, body)
    return (match.group(1) or match.group(2)) if match else 'saane-logo.svg'

def reconcile_sources(config, previous, paths, vault, root):
    """Explicit manifest mappings authorize adoption, never a matching slug alone."""
    selected = {}
    seen = {}
    for path in paths:
        if path.suffix.lower() != '.md': continue
        key = path.relative_to(vault).as_posix()
        try: meta, _ = metadata(path.read_text(encoding='utf-8-sig'))
        except yaml.YAMLError: continue  # Existing import validation reports malformed notes.
        section = meta.get('website_section')
        if meta.get('publish') is not True or section not in ('research', 'projects'): continue
        slug = meta.get('slug') or (config.get('projects', {}).get(key, {}).get('slug', '') if section == 'projects' else '')
        if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug): continue
        identity = (section, slug.casefold())
        if identity in seen:
            raise ValueError(f'Duplicate {section} slug {slug}: {seen[identity]} and {key}')
        seen[identity] = key
        selected[key] = f'content/research/{slug}.md' if section == 'research' else f'content/projects/{slug}/index.md'
    result = dict(previous)
    for section in ('notes', 'projects'):
        for key, info in config.get(section, {}).items():
            output = info.get('output')
            if not output or key not in selected: continue
            if output != selected[key]:
                raise ValueError('Approved output does not match source slug/section: ' + key)
            if key in result and result[key] != output:
                raise ValueError('Source URL changed; migrate explicitly: ' + key)
            owners = [source for source, target in result.items() if target.casefold() == output.casefold() and source != key]
            for owner in owners:
                if (vault / owner).exists():
                    raise ValueError('Output still owned by existing source: ' + owner)
            for owner in owners: del result[owner]
            result[key] = output
    return result

def sync(root=ROOT, manifest_path=MANIFEST, *, excluded=None, report=None):
    # Watcher and manual imports must never commit competing ownership snapshots.
    from sync_lock import SyncLock
    with SyncLock(Path(root)/'.saane-preview'):
        return _sync(root, manifest_path, excluded=excluded, report=report)


def _sync(root=ROOT, manifest_path=MANIFEST, *, excluded=None, report=None):
    root=Path(root); before=fingerprint(manifest_path)
    config=load_config(manifest_path)
    vault=Path(config['vault']); state_path=root/'.saane-preview/managed.json'
    previous=json.loads(state_path.read_text(encoding='utf-8-sig')) if state_path.exists() else {}
    if not isinstance(previous,dict):raise ValueError('Invalid managed state; restore its backup, do not infer ownership')
    for key,output in previous.items():
        if not isinstance(key,str) or not isinstance(output,str):raise ValueError('Invalid managed state mapping')
        target=(root/output).resolve()
        if Path(output).is_absolute() or not target.is_relative_to((root/'content').resolve()):
            raise ValueError('Managed state output escapes content: '+str(output))
    discovered={}; assets=[]; slugs={}
    excluded=set(excluded or ())
    all_paths=list(files(vault))
    config,previous,identity_records,identity_errors,identity_events=plan(config,previous,all_paths,root,metadata,excluded)
    active_errors={k:v for k,v in identity_errors.items() if k not in excluded}
    if active_errors:
        key=sorted(active_errors)[0];raise ValueError(key+': '+active_errors[key])
    paths=[p for p in all_paths if p.relative_to(vault).as_posix() not in excluded]
    previous=reconcile_sources(config, previous, paths, vault, root)
    for path in paths:
        key=path.relative_to(vault).as_posix()
        if path.suffix.lower()!='.md':
            assets.append(key); continue
        text=path.read_text(encoding='utf-8-sig')
        try: meta,body=metadata(text)
        except yaml.YAMLError as error:
            if re.search(r'(?m)^publish:\s*true\s*$',text):raise ValueError(key+': invalid YAML: '+str(error))
            continue
        if meta.get('publish') is not True or meta.get('website_section')!='research':continue
        slug=meta.get('slug') or config.get('notes',{}).get(key,{}).get('slug','')
        if not isinstance(slug,str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug):raise ValueError(key+': valid slug required')
        if not meta.get('title') or not meta.get('category'):raise ValueError(key+': title/category required')
        if slug in slugs:raise ValueError('Duplicate slug: '+slug)
        slugs[slug]=key
        output='content/research/'+slug+'.md'
        approved=config.get('notes',{}).get(key,{}).get('output')
        if (root/output).exists() and previous.get(key)!=output:
            raise ValueError('Refusing to overwrite an unmanaged article: '+output)
        if key in previous and previous[key]!=output:raise ValueError('Slug changed; migrate existing article explicitly: '+key)
        front={k:meta[k] for k in ('title','category','summary','date','article_type','cover','description','tags','draft') if k in meta}
        if 'tags' in front:front['tags']=normalize_tags(front['tags'])
        front.update(slug=slug,article_type=meta.get('article_type','Research'))
        front.setdefault('date',date.today().isoformat())
        discovered[key]={'output':output,'slug':slug,'url':'/research/'+slug+'/','frontmatter':front}
    # Preserve the originally authorized Natural Ventilation workflow until it gets Properties.
    for key,info in config.get('notes',{}).items():
        path=vault/key
        if key not in excluded and key not in discovered and path.is_file():
            meta,_=metadata(path.read_text(encoding='utf-8-sig'))
            if 'publish' not in meta and key not in previous:discovered[key]=info
    manifest={'vault':str(vault),'notes':discovered,'assets':assets,'html_resource_files':config.get('html_resource_files',[]),'source_history':config.get('source_history',{})}
    pending={}; managed={k:v for k,v in previous.items() if k in excluded}
    for key,info in discovered.items():
        importer=Importer(manifest,root)
        try:importer.run(key,False)
        except (ValueError,OSError) as error:raise ImportFailure(key+': '+str(error)) from error
        output=Path(info['output']); generated=importer.pending[output].decode()
        old,body=metadata(generated)
        new=info.get('frontmatter',old).copy()
        new.pop('build',None)
        new['publish']=True
        if 'date' not in metadata((vault/key).read_text(encoding='utf-8-sig'))[0]:new['date']=old.get('date',new['date'])
        source_meta,_=metadata((vault/key).read_text(encoding='utf-8-sig'))
        # Tags belong to the source note, including removal of a previously set property.
        new.pop('tags',None)
        if 'tags' in source_meta:new['tags']=normalize_tags(source_meta['tags'])
        if not source_meta.get('cover'):
            new['cover']=first_image(body)
        elif new['cover'] and not (root/'static'/str(new['cover']).lstrip('/')).is_file():
            try:
                resolved=importer.resolve(str(new['cover']),key)
                new['cover']=importer.asset(resolved,info['slug'])
            except (ValueError,OSError) as error:raise ImportFailure(key+': '+str(error)) from error
        importer.pending[output]=('---\n'+yaml.safe_dump(new,allow_unicode=True,sort_keys=False)+'---\n\n'+body.lstrip()).encode()
        if info.get('frontmatter'):managed[key]=info['output']
        pending.update(importer.pending)
    project_pending,project_managed=discover_projects(vault,paths,assets,config,previous,root,metadata)
    pending.update(project_pending);managed.update(project_managed)
    # Withdraw only auto-managed pages when publish is removed/false; keep files as drafts.
    for key,output in previous.items():
        if key not in discovered and key not in project_managed and not (vault/key).is_file():
            managed[key]=output
            continue
        if key not in excluded and key not in discovered and key not in project_managed and (root/output).is_file():
            front,body=metadata((root/output).read_text(encoding='utf-8'))
            front['draft']=True
            front['publish']=False
            front['build']={'render':'never','list':'never','publishResources':False}
            pending[Path(output)]=('---\n'+yaml.safe_dump(front,allow_unicode=True,sort_keys=False)+'---\n'+body).encode()
            managed[key]=output
    if before!=fingerprint(manifest_path):raise ValueError('Vault changed during import; retrying after save settles')
    for rel in pending:
        if rel.is_absolute() or not (root/rel).resolve().is_relative_to(root.resolve()):
            raise ValueError('Pending output escapes project: '+str(rel))
    import tempfile
    state_path.parent.mkdir(parents=True,exist_ok=True)
    registry_data,source_updates=committed_registry(identity_records,managed,vault,root,pending,metadata,excluded)
    pending[REGISTRY]=registry_data
    pending[Path('.saane-preview/managed.json')]=json.dumps(managed,indent=2).encode()
    source_targets={}
    for i,(key,data) in enumerate(source_updates.items()):
        rel=Path('.saane-preview/source-updates')/(str(i)+'.md')
        source_targets[rel]=vault/checked_relative(key)
        pending[rel]=data
    targets={rel:source_targets.get(rel,root/rel) for rel in pending}
    changes={rel:data for rel,data in pending.items() if not targets[rel].exists() or targets[rel].read_bytes()!=data}
    # Stage the entire validated batch outside Hugo's watched content directories.
    # On an ordinary write/lock failure restore replaced outputs and retain staging.
    stage=Path(tempfile.mkdtemp(prefix='sync-',dir=state_path.parent))
    applied=[];old={};count=0
    try:
        for i,(rel,data) in enumerate(changes.items()):
            staged=stage/str(i);staged.write_bytes(data)
            old[rel]=targets[rel].read_bytes() if targets[rel].exists() else None
        if before!=fingerprint(manifest_path):raise ValueError('Vault changed while staging; retry after save settles')
        order=sorted(changes,key=lambda rel:(2 if rel in (REGISTRY,Path('.saane-preview/managed.json')) else 1 if rel in source_targets else 0,rel.suffix.lower()=='.md'))
        staged_files={rel:stage/str(i) for i,rel in enumerate(changes)}
        for rel in order:
            target=targets[rel]
            if old[rel] is not None and (rel.as_posix().startswith('content/') or rel in (REGISTRY,Path('.saane-preview/managed.json'))):
                backup=root/'.saane-preview/backups'/rel
                if not backup.exists():backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old[rel])
            if rel in source_targets:
                backup=root/'.saane-preview/backups/vault'/target.relative_to(vault)
                if not backup.exists():backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old[rel])
            target.parent.mkdir(parents=True,exist_ok=True)
            os.replace(staged_files[rel],target);applied.append(rel)
            if rel not in source_targets and rel not in (REGISTRY,Path('.saane-preview/managed.json')):count+=1
    except OSError:
        for i,rel in enumerate(reversed(applied)):
            target=targets[rel]
            if old[rel] is None:os.replace(target,stage/('uncommitted-'+str(i)))
            else:
                restore=stage/('restore-'+str(i));restore.write_bytes(old[rel]);os.replace(restore,target)
        raise
    else:
        stage.rmdir()
    # Asset/new-bundle events can race Hugo's directory watcher. A config touch
    # after the complete batch forces resource rediscovery without server restart.
    if count and (root/'hugo.toml').is_file():os.utime(root/'hugo.toml',None)
    if report:
        for key,event in identity_events:
            if key not in excluded:report(event)
    return count
