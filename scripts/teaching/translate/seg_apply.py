import json,sys,runpy,re
d=sys.argv[1]
s=open(f'{d}/vi.html',encoding='utf-8').read()
V=json.load(open(f'{d}/seg.json',encoding='utf-8'));E=runpy.run_path(f'{d}/en.py')['E']
assert len(V)==len(E),(len(V),len(E))
import os
if os.path.exists(f'{d}/attr.py'):
    for v,e in runpy.run_path(f'{d}/attr.py')['A']: s=s.replace(v,e)
for v,e in sorted(zip(V,E),key=lambda p:-len(p[0])):
    pat=('(?<!\\w)' if re.match(r'\w',v) else '')+re.escape(v)+('(?!\\w)' if re.search(r'\w$',v) else '')
    s=re.sub(pat,lambda m:e,s)
s=s.replace('<html lang="vi">','<html lang="en">')
s=s.replace('a.replace(/\\B(?=(\\d{3})+(?!\\d))/g,".");return (v<0?"−":"")+a+(b?","+b:"")','a.replace(/\\B(?=(\\d{3})+(?!\\d))/g,",");return (v<0?"−":"")+a+(b?"."+b:"")')
open(f'{d}/en.html','w',encoding='utf-8').write(s)
VI=set("ũĩỹŨĨăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹáàãéèíìóòõúùýĐ")
left=[(i+1,l.strip()[:120]) for i,l in enumerate(s.split('\n')) if any(c in VI for c in l)]
print('VI lines left',len(left));[print(x) for x in left[:15]]
print('comma decimals in text:');[print(i+1,m) for i,l in enumerate(s.split('\n')) for m in re.findall(r'[^\w(,\[][^<>"]{0,20}\b\d+,\d{1,2}\b(?![\d,])[^<>"]{0,15}',l) if not re.search(r'[\[\]{}:]',m)][:30]
