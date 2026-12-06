#!/usr/bin/env python3
"""Project-local, loopback-only, read-only research client. Never reads cookies."""
import argparse,datetime,json,os,re,urllib.request,urllib.error
from pathlib import Path

def main():
 a=argparse.ArgumentParser();a.add_argument('mode',choices=['search','profile','detail']);a.add_argument('value');a.add_argument('--run',required=True);a.add_argument('--project',type=Path,default=Path.cwd());x=a.parse_args()
 if not re.fullmatch(r'[a-zA-Z0-9_-]+',x.run):a.error('run must contain letters, numbers, - or _')
 root=x.project.resolve();private=root/'work/xhs-research-test/private/research';out=root/'outputs'/x.run/'research';os.umask(0o077);private.mkdir(parents=True,exist_ok=True,mode=0o700);out.mkdir(parents=True,exist_ok=True)
 now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds')
 if x.mode=='search':path='/feeds/search';payload={'keyword':x.value,'filters':{}};name='search-'+re.sub(r'[^\w-]','_',x.value)
 else:
  if not re.fullmatch('[0-9a-f]{24}',x.value):a.error('expected 24-character note ID')
  found=None
  for f in sorted(private.glob('*.json'),key=lambda p:p.stat().st_mtime,reverse=True):
   try:j=json.loads(f.read_text())
   except (ValueError,OSError):continue
   if not isinstance(j,dict) or not isinstance(j.get('data'),dict):continue
   for row in j['data'].get('feeds',[]):
    if row.get('id')==x.value:found=row;break
   if found:break
  if not found:raise SystemExit('Note not in private search cache; search first.')
  if x.mode=='profile':path='/user/profile';payload={'user_id':found['noteCard']['user']['userId'],'xsec_token':found['xsecToken']}
  else:path='/feeds/detail';payload={'feed_id':x.value,'xsec_token':found['xsecToken'],'load_all_comments':False}
  name=x.value+'-'+x.mode
 req=urllib.request.Request('http://127.0.0.1:18063/api/v1'+path,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=85) as r:j=json.load(r)
 except (urllib.error.URLError,TimeoutError,ValueError) as e:
  code=type(e).__name__
  if isinstance(e,urllib.error.HTTPError):
   try:code=json.loads(e.read()).get('code',code)
   except ValueError:pass
  result={'success':False,'mode':x.mode,'retrieved_at':now,'error':code};(out/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False));return
 (private/(x.run+'-'+name+'.json')).write_text(json.dumps(j,ensure_ascii=False))
 result={'success':j.get('success',False),'mode':x.mode,'retrieved_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds')}
 if x.mode=='search':
  rows=[]
  for f in j.get('data',{}).get('feeds',[]):
   c=f.get('noteCard',{});u=c.get('user',{});m=c.get('interactInfo',{});i=f.get('id','')
   if re.fullmatch('[0-9a-f]{24}',i) and c.get('displayTitle'):rows.append({'id':i,'title':c['displayTitle'],'author':u.get('nickname') or u.get('nickName'),'type':c.get('type'),'likes':m.get('likedCount'),'saves':m.get('collectedCount'),'comments':m.get('commentCount'),'url':'https://www.xiaohongshu.com/explore/'+i})
  result.update(keyword=x.value,ranking='default/comprehensive',rows=rows)
 else:
  d=j.get('data',{}).get('data',{});result['note_id']=x.value
  if x.mode=='profile':result.update(author=d.get('userBasicInfo',{}).get('nickname'),metrics=d.get('interactions',[]))
  else:
   n=d.get('note',{});m=n.get('interactInfo',{});result.update(title=n.get('title'),published_ms=n.get('time'),metrics={k:m.get(k) for k in ['likedCount','collectedCount','commentCount']},image_count=len(n.get('imageList',[])),comments_returned=len(d.get('comments',{}).get('list',[])))
 (out/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
