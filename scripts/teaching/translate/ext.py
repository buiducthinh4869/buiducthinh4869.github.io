import re,sys,json
s=open(sys.argv[1],encoding='utf-8').read()
VI=set("ũĩỹŨĨăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹáàãéèíìóòõúùýĂÂĐÊÔƠƯÁÀẢÃẠÉÈÍÌÓÒÚÙÝẤẦẨẪẬẮẰẲẴẶẾỀỂỄỆỐỒỔỖỘỚỜỞỠỢỨỪỬỮỰ")
# split on tags and JS string delimiters, keep runs containing VI chars
parts=re.split(r'(<[^>]*>|["`]|\$\{[^}]*\})',s)
seen=[];
for p in parts:
    q=p.strip()
    if q and any(c in VI for c in q) and not q.startswith('<') and q not in seen: seen.append(q)
json.dump(seen,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(seen),sum(map(len,seen)))
for i,q in enumerate(seen): print(i,q)
