"""python3 scripts/check_item.py C235 C237 ...  Checks single items without the full build. Read only."""
import sys,json,tempfile,os; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[R,R+'/explainers']
from lib.items import load_all; import validate
I={d['id']:d for d in load_all()}; O={'Before first launch':0,'First 90 days':1,'First year':2}; bad=0
for k in sys.argv[1:]:
    d=I[k]; e=dict(d['explainer']); e['nid']=d['number']; e['name']=d['name']; errs=[]
    f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); json.dump(e,f); f.close()
    try: errs+=validate.check(f.name)
    except Exception as x: errs.append(f'explainer shape: {x!r}')
    os.unlink(f.name); s=json.dumps({q:v for q,v in d.items() if not q.startswith('_')},ensure_ascii=False)
    if 'TODO' in s: errs.append('TODO left')
    if '\u2014' in s: errs.append('em dash')
    for st in e.get('how',{}).get('steps',[]):
        if len(st['title'])>18: errs.append('step title over 18: '+st['title'])
        if len(st['detail'])>34: errs.append('step detail over 34: '+st['detail'])
    p=d['practice']
    for q,lo,hi in (('anti_patterns',2,5),('key_questions',1,4),('signs',1,4)):
        if not lo<=len(p[q])<=hi: errs.append(f'practice.{q} count {len(p[q])}')
    for x in p['depends_on']:
        if I[x]['lifecycle']['status']!='active': errs.append(f'depends on inactive {x}')
        elif O[I[x]['needed_by']]>O[d['needed_by']]: errs.append(f'depends on {x} {I[x]["name"]}, due later')
    if set(d['card'])-{'examples'}!={'story','description','common','open_source','decision'}: errs.append(f'card keys {list(d["card"])}')
    try: w=sum(len(validate.MARK.sub(lambda m:m.group(2),x).split()) for x in validate.body_strings(e))
    except Exception: w='?'
    print(k,d['number'],d['name'],'words',w,'OK' if not errs else '\n  '+'\n  '.join(errs)); bad+=bool(errs)
sys.exit(bad>0)
