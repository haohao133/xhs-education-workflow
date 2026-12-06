#!/usr/bin/env python3
"""Check observable delivery properties, not grammar or visual quality."""
from pathlib import Path
import argparse,json,re,struct
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);x=p.parse_args();d=x.directory;issues=[];pages=[]
for f in sorted(d.glob('[0-9][0-9].png')):
 b=f.read_bytes()
 if b[:8]!=b'\x89PNG\r\n\x1a\n':issues.append(f.name+': not PNG');continue
 w,h=struct.unpack('>II',b[16:24]);pages.append({'file':f.name,'width':w,'height':h})
 if w*4!=h*3:issues.append(f.name+': not exact 3:4')
if not pages:issues.append('No numbered PNG pages')
for name in ['图文预览.html','内容底稿.txt','发布文案.txt']:
 if not (d/name).is_file():issues.append('Missing '+name)
for f in d.rglob('*'):
 if f.is_file() and f.suffix in ['.html','.json','.txt','.md']:
  s=f.read_text(errors='replace')
  if re.search(r'"(?:xsecToken|xsec_token|access_token|refresh_token)"\s*:\s*"[^"\s]+"',s):issues.append('Credential-like value in '+str(f.relative_to(d)))
 if f.is_file() and f.name.lower() in ['cookies.json','.env']:issues.append('Credential file '+str(f.relative_to(d)))
print(json.dumps({'ok':not issues,'pages':pages,'issues':issues},ensure_ascii=False,indent=2));raise SystemExit(bool(issues))
