"""Idempotent gallery importer. Originals live in ignored gallery-source/YYYY."""
from pathlib import Path
from PIL import Image, ImageOps
import argparse,hashlib,json,os,sys,tempfile,shutil

ROOT=Path(__file__).resolve().parents[1]
FORMATS={'.jpg','.jpeg','.png','.webp'}
VERSION=1
def read(path,default):
 return json.loads(path.read_text(encoding='utf-8')) if path.exists() else default
def atomic(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');os.replace(tmp,path)
def run(year,source=None,force=False):
 if not str(year).isdigit() or len(str(year))!=4:raise ValueError('Use a four-digit year')
 source=Path(source).resolve() if source else ROOT/'gallery-source'/str(year)
 if not source.is_dir():raise ValueError(f'Source folder does not exist: {source}')
 if list(source.rglob('*.heic'))+list(source.rglob('*.HEIC'))+list(source.rglob('*.heif'))+list(source.rglob('*.HEIF')):
  raise ValueError('Convert HEIC/HEIF to JPG, PNG, or WebP before importing (see GALLERY_README.md).')
 manifestpath=ROOT/'gallery-manifests'/f'{year}.json'
 old=read(manifestpath,{'year':int(year),'images':[]});previous={p['id']:p for p in old['images']}
 metadata=read(ROOT/'gallery-metadata'/f'{year}.json',read(source/'metadata.json',{}))
 entries=[];seen=set();generated=skipped=0
 stage=Path(tempfile.mkdtemp(prefix='.gallery-stage-',dir=ROOT))
 try:
  for path in sorted(source.rglob('*')):
   if not path.is_file() or path.suffix.lower() not in FORMATS:continue
   digest=hashlib.sha256(path.read_bytes()).hexdigest();identity=f'cw{year}-{digest[:20]}'
   if digest in seen:continue
   seen.add(digest);prior=previous.get(identity,{})
   basename=f'{identity}.webp';relative=path.relative_to(source).as_posix()
   thumb=f'assets/gallery/{year}/thumbnails/{basename}';large=f'assets/gallery/{year}/large/{basename}'
   override=metadata.get('images',{}).get(identity,metadata.get('images',{}).get(relative,{}))
   with Image.open(path) as check:check.verify()
   if not force and prior.get('importVersion')==VERSION and all((ROOT/p).is_file() for p in (thumb,large)):
    entry=dict(prior);skipped+=1
   else:
    with Image.open(path) as original:
     image=ImageOps.exif_transpose(original).convert('RGB')
     big=image.copy();big.thumbnail((1920,1920),Image.Resampling.LANCZOS)
     small=image.copy();small.thumbnail((600,600),Image.Resampling.LANCZOS)
     for folder,img,quality in [('thumbnails',small,80),('large',big,86)]:
      dest=stage/folder/basename;dest.parent.mkdir(exist_ok=True);img.save(dest,'WEBP',quality=quality,method=6,exif=b'',icc_profile=b'')
     entry={'id':identity,'thumbnail':thumb,'large':large,'width':big.width,'height':big.height,'thumbnailWidth':small.width,'thumbnailHeight':small.height,'importVersion':VERSION}
     generated+=1
   entry['source']=relative;entry['sha256']=digest
   # Explicit overrides win; existing credits survive reimports and filename changes.
   for key,default in [('photographer',metadata.get('defaultPhotographer')),('caption',''),('alt',f'Clearwheezin {year} event photograph')]:
    entry[key]=override.get(key,prior.get(key,default))
   entries.append(entry)
  # Validate other year manifests before changing any published gallery data.
  years=[]
  for path in (ROOT/'gallery-manifests').glob('[0-9][0-9][0-9][0-9].json'):
   if path==manifestpath:continue
   data=read(path,{})
   if data.get('images'):years.append({'year':data['year'],'manifest':f'gallery-manifests/{path.name}'})
  if entries:years.append({'year':int(year),'manifest':f'gallery-manifests/{year}.json'})
  # All source validation and processing succeeded. Publish generated assets first.
  for path in stage.rglob('*.webp'):
   dest=ROOT/'assets'/'gallery'/str(year)/path.relative_to(stage);dest.parent.mkdir(parents=True,exist_ok=True);os.replace(path,dest)
  atomic(manifestpath,{'year':int(year),'images':entries})
  atomic(ROOT/'gallery-manifests'/'index.json',{'years':sorted(years,key=lambda p:p['year'],reverse=True)})
  # Only remove importer-owned derivatives absent from the new manifest. Never sources.
  keep={p[k] for p in entries for k in ('thumbnail','large')}
  for p in old['images']:
   for k in ('thumbnail','large'):
    candidate=(ROOT/p[k]).resolve();expected=(ROOT/'assets'/'gallery'/str(year)).resolve()
    if p[k] not in keep and candidate.is_relative_to(expected) and candidate.name.startswith(f'cw{year}-') and candidate.suffix=='.webp':candidate.unlink(missing_ok=True)
  print(f'{year}: {len(entries)} unique photos; {generated} generated, {skipped} unchanged; {len(seen)} unique source hashes.')
  return {'count':len(entries),'generated':generated,'skipped':skipped}
 finally:shutil.rmtree(stage)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--year',required=True);parser.add_argument('--source');parser.add_argument('--force',action='store_true');args=parser.parse_args()
 try:run(args.year,args.source,args.force)
 except Exception as error:print(f'Import failed: {error}. No original photographs were changed.',file=sys.stderr);sys.exit(1)
