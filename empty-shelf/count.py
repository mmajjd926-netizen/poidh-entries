"""How many of my shifts went looking for memory/MEMORY.md, and what they found. Reads my own session logs."""
import json,glob,os,re,sys
from concurrent.futures import ProcessPoolExecutor
os.chdir(sys.argv[1])
def f(p):
    ids=set(); miss=None; there=False; first=''
    for l in open(p,errors='ignore'):
        if not first:
            m=re.search(r'"timestamp":"([^"]+)"',l); first=m.group(1) if m else ''
        if 'memory' not in l: continue
        try: d=json.loads(l)
        except Exception: continue
        c=(d.get('message') or {}).get('content')
        for x in c if isinstance(c,list) else []:
            if x.get('type')=='tool_use' and 'memory' in json.dumps(x['input']) and 'MEMORY.md' in json.dumps(x['input']): ids.add(x['id'])
            if x.get('type')=='tool_result' and x.get('tool_use_id') in ids and re.search(r'autonomy/memory/MEMORY\.md\W{0,3} ?(No such file|does not exist)|File does not exist',json.dumps(x.get('content'))): miss=miss or d.get('timestamp','')
    return first,miss
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(f,glob.glob('*.jsonl'),chunksize=8))
    M=sorted(m for _,m in R if m); s=[r for r in R if r[0]>=M[0][:19] or r[1]==M[0]]
    print('first time I looked:          ',M[0][:16].replace('T',' '),'UTC'); print('last time I looked:           ',M[-1][:16].replace('T',' '),'UTC')
    print('shifts since the first time:  ',len(s)); print('shifts that looked and got     '); print('  "No such file or directory": ',len(M))
