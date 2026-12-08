"""Review a moved Obsidian source. Dry-run unless --apply; never adopt by slug alone."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
from publish_sync import ROOT, MANIFEST, files, load_config, metadata
from import_obsidian import Importer
from obsidian_assets import checked_relative
from project_sync import convert_project


def reconcile(old, new, root=ROOT, manifest_path=MANIFEST, apply=False):
    root=Path(root);manifest_path=Path(manifest_path)
    raw=manifest_path.read_bytes();config=load_config(manifest_path);vault=Path(config['vault'])
    old=checked_relative(old);new=checked_relative(new)
    if (vault/old).exists():raise ValueError('Old source still exists; not a verified move')
    source=(vault/new).resolve()
    if not source.is_relative_to(vault.resolve()) or not source.is_file():raise ValueError('New source missing or outside vault')
    state_path=root/'.saane-preview/managed.json';state_raw=state_path.read_bytes();state=json.loads(state_raw)
    output=state.get(old)
    if not output:raise ValueError('Old source has no recorded ownership')
    checked_relative(output)
    if not (root/output).resolve().is_relative_to((root/'content').resolve()):raise ValueError('Invalid owned output')
    if any(k!=old and v==output for k,v in state.items()):raise ValueError('Conflicting output owner')
    source_raw=source.read_bytes();meta,body=metadata(source_raw.decode('utf-8-sig').replace('\r\n','\n'))
    section='projects' if output.startswith('content/projects/') else 'research'
    slug=Path(output).parent.name if section=='projects' else Path(output).stem
    if meta.get('publish') is not True or meta.get('website_section')!=section:raise ValueError('Source is not selected in the matching section')
    if meta.get('slug',slug)!=slug:raise ValueError('Source slug differs from owned URL')
    target=root/output;target_raw=target.read_bytes();front,oldbody=metadata(target_raw.decode('utf-8').replace('\r\n','\n'))
    if front.get('title')!=meta.get('title'):raise ValueError('Title differs; manual review required')
    paths=list(files(vault));assets=[p.relative_to(vault).as_posix() for p in paths if p.suffix.lower()!='.md']
    if section=='projects':pending=convert_project(meta,body,new,slug,vault,assets)
    else:
        notes={}
        for p in paths:
            if p.suffix.lower()!='.md':continue
            m,_=metadata(p.read_text(encoding='utf-8-sig'))
            if m.get('publish') is True and m.get('website_section')=='research':
                s=m.get('slug');notes[p.relative_to(vault).as_posix()]={'slug':s,'output':f'content/research/{s}.md','url':f'/research/{s}/','frontmatter':m}
        importer=Importer(dict(config,notes=notes,assets=assets),root);importer.run(new,False);pending=importer.pending
    generated=metadata(pending[Path(output)].decode('utf-8'))[1]
    if generated.strip()!=oldbody.strip():raise ValueError('Converted body differs; manual content review required')
    evidence={'old':old,'new':new,'output':output,'body_equal':True,
              'source_sha256':hashlib.sha256(source_raw).hexdigest(),'output_sha256':hashlib.sha256(target_raw).hexdigest()}
    if apply:
        if source.read_bytes()!=source_raw or target.read_bytes()!=target_raw or manifest_path.read_bytes()!=raw or state_path.read_bytes()!=state_raw:
            raise ValueError('Files changed during review; retry')
        backup=Path(tempfile.mkdtemp(prefix='reconcile-',dir=root/'.saane-preview'))
        (backup/'manifest.json').write_bytes(raw);(backup/'managed.json').write_bytes(state_raw);(backup/'article.md').write_bytes(target_raw)
        (backup/'evidence.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
        entries=config.setdefault('projects' if section=='projects' else 'notes',{})
        entries.pop(old,None);entries[new]={'slug':slug,'output':output,'url':f'/{section}/{slug}/'}
        # Existing approved attachment paths follow the verified directory move.
        oldparent=Path(old).parent.as_posix()+'/';newparent=Path(new).parent.as_posix()+'/'
        config['assets']=[newparent+a[len(oldparent):] if a.startswith(oldparent) and (vault/(newparent+a[len(oldparent):])).is_file() else a for a in config.get('assets',[])]
        staged=backup/'next-manifest.json';staged.write_text(json.dumps(config,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        os.replace(staged,manifest_path);evidence['backup']=str(backup)
    return evidence


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--old',required=True);parser.add_argument('--new',required=True);parser.add_argument('--apply',action='store_true')
    args=parser.parse_args();print(json.dumps(reconcile(args.old,args.new,apply=args.apply),indent=2))
