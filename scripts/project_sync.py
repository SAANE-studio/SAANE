"""Targeted project Page Bundle bridge; portable source identity is managed by publish_sync."""
import base64, hashlib, re
from pathlib import Path
from urllib.parse import unquote
import yaml
from import_obsidian import Importer
from obsidian_assets import rewrite_images, ImportFailure

def convert_project(meta, body, key, slug, vault, assets, source_history=None):
    resolver=Importer({'vault':str(vault),'assets':assets,'source_history':source_history or {}},Path('.'))
    pending={};bundle=Path('content/projects')/slug
    def asset(src):
        src=src.strip()
        if src.startswith('data:'):
            m=re.fullmatch(r'data:image/(jpg|jpeg|png|gif|webp);base64,(.*)',src,re.S)
            if not m:raise ValueError(key+': unsupported embedded image')
            data=base64.b64decode(re.sub(r'\s+','',unquote(m[2])),validate=True)
            ext='.'+('jpg' if m[1]=='jpeg' else m[1])
            if not data.startswith({'.jpg':b'\xff\xd8\xff','.png':b'\x89PNG','.gif':b'GIF','.webp':b'RIFF'}[ext]):raise ValueError(key+': invalid image')
        else:
            resolved=resolver.resolve(src,key);ext=Path(resolved).suffix.lower()
            if ext not in ('.jpg','.jpeg','.png','.gif','.webp','.svg','.avif'):raise ValueError(key+': unsupported image '+src)
            data=resolver.path(resolved).read_bytes()
        name='image-'+hashlib.sha256(data).hexdigest()[:16]+ext
        pending[bundle/name]=data
        return name
    if body.count('%%')%2:raise ValueError(key+': unclosed private comment')
    body=re.sub(r'%%.*?%%','',body,flags=re.S)
    held=[]
    def hold(m):
        held.append(m[0]);return '\x00CODE'+str(len(held)-1)+'\x00'
    tick=chr(96)
    body=re.sub(r'(?ms)^([ \t]*)('+tick+r'{3,}|~{3,})[^\n]*\n.*?^\1\2[ \t]*$|'+tick+r'[^'+tick+r'\n]+'+tick,hold,body)
    first=None
    def image(ref,raw):
        nonlocal first
        name=asset(ref.destination)
        if first is None:first=name
        title=(' "'+ref.title.replace('"','&quot;')+'"') if ref.title else ''
        return '!['+ref.label+']('+name+title+')'
    body=rewrite_images(body,image,include_wiki=True)
    if first is None:
        m=re.search(r'\{\{<\s*editorial-image\b[^>]*\bsrc="([^"]+)"',body)
        if m:first=asset(m[1])
    if first is None and meta.get('hero'):first=asset(str(meta['hero']))
    if first is None:raise ValueError(key+': add a first image for the hero')
    old_hero=str(meta.get('hero',''))
    def shortcode(m):
        field='src' if re.match(r'\{\{<\s*editorial-image\b',m[0]) else 'images'
        value=re.search(r'\b'+field+r'="([^"]*)"',m[0])
        if not value or not value[1].strip():raise ValueError(key+': image shortcode requires non-empty '+field)
        tag=re.sub(r'\bsrc="([^"]+)"',lambda a:'src="'+(first if a[1]==old_hero else asset(a[1]))+'"',m[0])
        return re.sub(r'\bimages="([^"]+)"',lambda a:'images="'+','.join(asset(x.strip()) for x in a[1].split(','))+'"',tag)
    body=re.sub(r'\{\{<\s*(?:editorial-image|image-slider)\b.*?>\}\}',shortcode,body,flags=re.S)
    def attachment(m):
        label,src=m[1],m[2]
        if src.startswith(('http:','https:','mailto:','#','/')):return m[0]
        if Path(unquote(src)).suffix.lower() not in ('.pdf','.mp4','.webm','.mp3','.wav','.zip'):return m[0]
        resolved=resolver.resolve(src,key);data=resolver.path(resolved).read_bytes()
        name='attachment-'+hashlib.sha256(data).hexdigest()[:16]+Path(resolved).suffix.lower()
        pending[bundle/name]=data
        return '['+label+']('+name+')'
    body=re.sub(r'(?<!!)\[([^\]\n]+)\]\(([^\s)]+)\)',attachment,body)
    if re.search(r'!?\[\[',body):raise ValueError(key+': unresolved wikilink; use standard Markdown links')
    for i,text in enumerate(held):body=body.replace('\x00CODE'+str(i)+'\x00',text)
    front={k:v for k,v in meta.items() if k not in ('publish','website_section','hero_source','build','_build','article_id')}
    front.update(slug=slug,hero=first,publish=True,website_section='projects');front.setdefault('draft',False)
    if not front.get('categories') and front.get('category'):front['categories']=[front['category']]
    if not front.get('hero_alt'):front['hero_alt']=str(front['title'])
    pending[bundle/'index.md']=('---\n'+yaml.safe_dump(front,allow_unicode=True,sort_keys=False)+'---\n\n'+body.lstrip()).encode()
    return pending
def discover_projects(vault, paths, assets, config, previous, root, metadata):
    pending={};managed={};seen={};approved=config.get('projects',{})
    for path in paths:
        if path.suffix.lower()!='.md':continue
        key=path.relative_to(vault).as_posix()
        try:meta,body=metadata(path.read_text(encoding='utf-8-sig'))
        except yaml.YAMLError as error:
            if key in approved:raise ValueError(key+': invalid YAML') from error
            continue
        for field in ('publish','draft'):
            if field in meta and not isinstance(meta[field],bool):
                if key in approved or meta.get('website_section')=='projects':raise ValueError(key+': '+field+' must be a checkbox/boolean')
        selected=meta.get('publish') is True and meta.get('website_section')=='projects'
        if key in approved and not approved[key].get('_identity_only') and 'publish' not in meta and meta.get('website_section','projects')=='projects':selected=True
        if not selected:continue
        slug=meta.get('slug') or approved.get(key,{}).get('slug')
        if not isinstance(slug,str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug):raise ValueError(key+': valid project slug required')
        if not meta.get('title'):raise ValueError(key+': title required')
        if slug in seen:raise ValueError('Duplicate project slug: '+slug)
        seen[slug]=key;output='content/projects/'+slug+'/index.md'
        if (root/output).exists() and previous.get(key)!=output:raise ValueError('Refusing to overwrite unmanaged project: '+output)
        if key in previous and previous[key]!=output:raise ValueError('Project slug changed; migrate explicitly: '+key)
        try:converted=convert_project(meta,body,key,slug,vault,assets,config.get('source_history'))
        except (ValueError,OSError) as error:raise ImportFailure(key+': '+str(error)) from error
        pending.update(converted);managed[key]=output
    return pending,managed

