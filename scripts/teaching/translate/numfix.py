import re,sys
p=sys.argv[1];s=open(p,encoding='utf-8').read()
i=s.index('<script');h,t=s[:i],s[i:]
def conv(m):
    x=m.group(1)
    x=re.sub(r'(\d)\.(\d{3})',r'\1§\2',x);x=re.sub(r'(\d),(\d)',r'\1.\2',x);x=x.replace('§',',')
    return '>'+x+'<'
h2=re.sub(r'>([−\-+\s\d.,()%$|]*\d[−\-+\s\d.,()%$|]*)<',conv,h)
n=sum(1 for a,b in zip(re.findall(r'>[^<]*<',h),re.findall(r'>[^<]*<',h2)) if a!=b)
for a,b in sys.argv[2:] and [] or []: pass
open(p,'w',encoding='utf-8').write(h2+t);print('numeric nodes changed',n)
