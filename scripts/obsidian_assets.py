"""Shared local asset resolution and balanced Obsidian/Markdown image parsing."""
from dataclasses import dataclass
from pathlib import Path
import html, json, posixpath, re, unicodedata
from urllib.parse import unquote

class ImportFailure(ValueError): pass
IMAGE_EXTENSIONS={'.png','.jpg','.jpeg','.gif','.webp','.svg','.avif'}

def normalize(value):
    # Decode exactly once. A literal %2520 must not become a space.
    return unicodedata.normalize('NFC',re.sub(r'\\([ ()\[\]<>])',r'\1',html.unescape(unquote(value))).replace('\\','/'))

def checked_relative(value):
    value=value.replace(chr(92),'/')
    if value.startswith('/') or re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:',value):
        raise ImportFailure('Absolute/external asset path is not allowed: '+value)
    value=posixpath.normpath(value)
    if value=='..' or value.startswith('../'):
        raise ImportFailure('Path escapes vault: '+value)
    return value

def attachment_folder(vault):
    config=Path(vault)/'.obsidian/app.json'
    if not config.exists():return ''
    if not config.resolve().is_relative_to(Path(vault).resolve()):raise ImportFailure('Attachment settings escape vault')
    try:value=json.loads(config.read_text(encoding='utf-8-sig')).get('attachmentFolderPath','')
    except (ValueError,OSError) as error:raise ImportFailure('Cannot read Obsidian attachment settings: '+str(error)) from error
    if not isinstance(value,str):raise ImportFailure('attachmentFolderPath must be text')
    return value

def resolve_reference(vault, options, name, current, note=False):
    vault=Path(vault).resolve()
    if not isinstance(options,(list,tuple,dict)):raise ImportFailure('Invalid publication asset/note allowlist')
    # Approval is the supplied allowlist, not the existence of a file on disk.
    approved={}
    for raw in options:
        if not isinstance(raw,str):raise ImportFailure('Allowlist entries must be paths')
        original=checked_relative(raw)
        key=unicodedata.normalize('NFC',original)
        path=(vault/original).resolve()
        if not path.is_relative_to(vault):raise ImportFailure('Approved path escapes vault: '+raw)
        approved.setdefault(key,[]).append(raw)
    name=normalize(name)
    if name.startswith('/') or re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:',name):raise ImportFailure('Absolute/external asset path is not allowed: '+name)
    parent=posixpath.dirname(checked_relative(current))
    local=posixpath.normpath(posixpath.join(parent,name))
    if local=='..' or local.startswith('../'):raise ImportFailure('Path escapes vault: '+name)
    explicit=name.startswith(('./','../'))
    root=posixpath.normpath(name)
    folder=attachment_folder(vault) if not note else ''
    folders=[]
    if folder:
        folders.append(posixpath.normpath(posixpath.join(parent,folder)) if folder.startswith('.') else checked_relative(folder))
    tiers=[[local]]
    if not explicit:
        tiers += [[posixpath.normpath(posixpath.join(f,name)) for f in folders],[root]]
    def choose(candidates):
        candidates=list(dict.fromkeys(candidates))
        if len(candidates)>1:raise ImportFailure('Ambiguous approved reference: '+name+' '+str(candidates))
        if not candidates:return None
        result=candidates[0]
        path=(vault/checked_relative(result)).resolve()
        if not path.is_relative_to(vault):raise ImportFailure('Path escapes vault: '+result)
        if not path.is_file():raise ImportFailure('Missing approved asset: '+result)
        return result
    def match(keys,fold=False,stem=False):
        result=[]
        for key,raws in approved.items():
            actual=posixpath.splitext(key)[0] if stem else key
            for wanted in keys:
                if (actual.casefold() if fold else actual)==(wanted.casefold() if fold else wanted):
                    if not stem or (note and key.lower().endswith('.md')) or (not note and Path(key).suffix.lower() in IMAGE_EXTENSIONS):
                        result+=raws;break
        return choose(result)
    extensionless=not Path(name).suffix
    for fold in (False,True):
        for tier in tiers:
            result=match(tier,fold) or (match(tier,fold,True) if extensionless else None)
            if result:return result
    # Explicit paths never fall back to a different directory.
    if not explicit:
        for fold in (False,True):
            candidates=[]
            for key,raws in approved.items():
                actual=posixpath.splitext(key)[0] if extensionless else key
                wanted=name
                if fold:actual=actual.casefold();wanted=wanted.casefold()
                if actual==wanted or actual.endswith('/'+wanted):
                    if not extensionless or (note and key.lower().endswith('.md')) or (not note and Path(key).suffix.lower() in IMAGE_EXTENSIONS):
                        candidates+=raws
            result=choose(candidates)
            if result:return result
    raise ImportFailure('Missing or not publication-approved: '+name+' (from '+current+')')

@dataclass
class ImageReference:
    start:int
    end:int
    label:str
    destination:str
    title:str=''
    width:str=''
    wiki:bool=False

def image_references(text,include_wiki=False):
    """Scan balanced inline destinations, escaped characters and optional titles."""
    refs=[];cursor=0
    while True:
        start=text.find('![',cursor)
        if start<0:break
        if start and text[start-1]=='\\':cursor=start+2;continue
        if text.startswith('![[',start):
            end=text.find(']]',start+3)
            if end<0:raise ImportFailure('Unclosed image wikilink')
            if include_wiki:
                dest,_,alias=text[start+3:end].partition('|')
                size=alias if re.fullmatch(r'\d+(?:x\d+)?',alias) else ''
                refs.append(ImageReference(start,end+2,'' if size else alias,dest,width=size,wiki=True))
            cursor=end+2;continue
        i=start+2;depth=1
        while i<len(text) and depth:
            if text[i]=='\\':i+=2;continue
            if text[i]=='[':depth+=1
            if text[i]==']':depth-=1
            i+=1
        if depth or i>=len(text) or text[i]!='(':cursor=i;continue
        label=text[start+2:i-1];j=i+1;depth=1;angle=False;quote=None
        while j<len(text) and depth:
            c=text[j]
            if c=='\\':j+=2;continue
            if quote:
                if c==quote:quote=None
            elif angle:
                if c=='>':angle=False
            elif c=='<' and not text[i+1:j].strip():angle=True
            elif c in ('"',"'") and j>i+1 and text[j-1].isspace():quote=c
            elif c=='(':depth+=1
            elif c==')':depth-=1
            j+=1
        if depth:raise ImportFailure('Unclosed Markdown image destination near '+label)
        raw=text[i+1:j-1].strip();title=''
        m=re.fullmatch(r'(.*?)\s+(?:"([^"]*)"|\'([^\']*)\')',raw,re.S)
        if m:raw=m[1];title=m[2] if m[2] is not None else m[3]
        if raw.startswith('<') and raw.endswith('>'):raw=raw[1:-1]
        refs.append(ImageReference(start,j,label,raw,title))
        cursor=j
    return refs

def rewrite_images(text,callback,include_wiki=False):
    refs=image_references(text,include_wiki)
    chunks=[];cursor=0
    for ref in refs:
        chunks.extend((text[cursor:ref.start],callback(ref,text[ref.start:ref.end])))
        cursor=ref.end
    return ''.join(chunks)+text[cursor:]
