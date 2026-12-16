"""Isolate source failures; retain strict sync's atomic commit and rollback.

A unique slug can reconnect only a previously owned, absent source.
Unknown/global failures abort the complete commit.
"""
import json
import re
import yaml
from pathlib import Path

from article_identity import plan
from publish_sync import ROOT, MANIFEST, files, load_config, metadata, normalize_tags, sync


def sync_batch(root=ROOT, manifest_path=MANIFEST, report=None):
    root=Path(root)
    config=load_config(manifest_path)
    vault=Path(config['vault'])
    state=root/'.saane-preview/managed.json'
    previous=json.loads(state.read_text(encoding='utf-8-sig')) if state.exists() else {}
    paths=list(files(vault))
    config,previous,records,errors,events=plan(config,previous,paths,root,metadata)
    candidates={}; identities={}; excluded=set()
    for path in paths:
        if path.suffix.lower()!='.md':continue
        key=path.relative_to(vault).as_posix()
        try:
            text=path.read_text(encoding='utf-8-sig')
            meta,_=metadata(text)
        except (ValueError,OSError,yaml.YAMLError) as error:
            # A malformed known source must never be mistaken for an unpublish.
            errors[key]=str(error);continue
        section=meta.get('website_section')
        approved=config.get('projects' if section=='projects' else 'notes',{}).get(key,{})
        if section not in ('research','projects'):
            if key in previous and meta.get('publish') is True:
                errors[key]='Published managed note requires website_section research or projects'
            continue
        if 'publish' in meta and not isinstance(meta['publish'],bool):
            errors[key]='publish must be a checkbox/boolean';continue
        if meta.get('publish') is not True:continue
        slug=meta.get('slug') or approved.get('slug')
        try:
            if not isinstance(slug,str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug):
                raise ValueError('valid slug required')
            output=f'content/research/{slug}.md' if section=='research' else f'content/projects/{slug}/index.md'
            candidates[key]=output
            identities.setdefault((section,slug.casefold()),[]).append(key)
            if not meta.get('title') or (section=='research' and not meta.get('category')):
                raise ValueError('title/category required')
            if 'draft' in meta and not isinstance(meta['draft'],bool):raise ValueError('draft must be a checkbox/boolean')
            if 'tags' in meta:normalize_tags(meta['tags'])
            if key in previous and previous[key]!=output:raise ValueError('Source URL changed; migrate explicitly')
            owners=[k for k,v in previous.items() if v.casefold()==output.casefold() and k!=key]
            authorized=approved.get('output')==output
            if any((vault/k).exists() for k in owners):raise ValueError('Output still owned by existing source: '+', '.join(owners))
            if (root/output).exists() and previous.get(key)!=output and not authorized:
                raise ValueError('Refusing to overwrite an unmanaged article: '+output)
            if approved.get('output') and approved['output']!=output:raise ValueError('Approved output does not match source')
        except ValueError as error:errors.setdefault(key,str(error))
    for identity,keys in identities.items():
        if len(keys)>1:
            for key in keys:errors[key]='Duplicate '+identity[0]+' slug '+identity[1]+': '+', '.join(keys)

    while True:
        excluded.update(errors)
        # Retain the previous owner of any conflicted destination, even after a move.
        protected={candidates[k].casefold() for k in errors if k in candidates}
        excluded.update(k for k,v in previous.items() if v.casefold() in protected)
        try:
            changed=sync(root,manifest_path,excluded=excluded,report=report)
            break
        except ValueError as error:
            # Import/asset errors are explicitly attributed at the conversion boundary.
            # Removing a failed embed dependency can in turn fail its dependants.
            message=str(error)
            key=next((k for k in candidates if k not in excluded and message.startswith(k+': ')),None)
            if key is None:raise
            errors[key]=message[len(key)+2:]
    successful=sorted(k for k in candidates if k not in excluded)
    result={'changed':changed,'successful':successful,'errors':errors,'preserved':sorted(excluded)}
    if report:
        for key in successful:report('SYNC OK: '+key)
        for key,error in sorted(errors.items()):report('SYNC ERROR (versi terakhir dipertahankan): '+key+' | '+error)
        report(f'SYNC {"PARTIAL" if errors else "OK"}: {len(successful)} valid, {len(errors)} failed, {changed} file(s) updated')
    return result
