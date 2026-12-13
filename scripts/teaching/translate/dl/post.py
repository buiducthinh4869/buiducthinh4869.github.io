import sys, re
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
R = [
 ('>1698 border <em>lie</em>?</h2>', '>Where does the <em>1698 border</em> lie?</h2>'),
 ('<em>crowd out</em> hay <em>foster</em>', '<em>crowd out</em> or <em>foster</em>'),
 ('<b>markets</b> hay <b>central government policy</b>', '<b>markets</b> or <b>central government policy</b>'),
 ('`Đến ${ST[m][0]}: ${ST[m][1].toLowerCase()}. Most new territory', '`By ${ST[m][0]}: ${ST[m][1]}. Most new territory'),
 ('"TB "+vn(d[3],2)+" years · +"', '"avg "+vn(d[3],2)+" yrs · +"'),
 ('</em> ?</h2>', '</em>?</h2>'),
 ('e<sup>0,338</sup>', 'e<sup>0.338</sup>'),
 ('"+0,238 log"', '"+0.238 log"'),
 ('"+0,338 log"', '"+0.338 log"'),
 ('<b>0.371</b> (0,611), N = 119.', '<b>0.371</b> (0.611), N = 119.'),
 ('THIẾT KẾ 1b: RANH GIỚI TRÊN BẢN ĐỒ THẬT', 'DESIGN 1b: THE BORDER ON A REAL MAP'),
 ('THIẾT KẾ 3: BẢN ĐỒ RD KHÔNG GIAN', 'DESIGN 3: SPATIAL RD MAP'),
 ('THIẾT KẾ 5: GIẢ ĐỊNH VÀ CÂN BẰNG', 'DESIGN 5: ASSUMPTIONS AND BALANCE'),
]
for a, b in R:
    if a not in s:
        print('MISSING', a)
    s = s.replace(a, b)
# mean labels in the result charts: "TB 0,37" -> "Mean 0.37"
s = re.sub(r'"TB (\d),(\d+)', r'"Mean \1.\2', s)
# sample sizes written with a dot as thousands separator
s = re.sub(r'"N = (\d)\.(\d{3})"', r'"N = \1,\2"', s)
CM = {'HOOK: NAM TIẾN':'HOOK: SOUTHWARD EXPANSION','PHẦN 1: CÂU HỎI':'PART 1: QUESTION','PHẦN 2: VÌ SAO QUAN TRỌNG':'PART 2: WHY IT MATTERS','PHẦN 3 · THIẾT KẾ 1: SO SÁNH NGÂY THƠ':'PART 3 · DESIGN 1: NAIVE COMPARISONS','THIẾT KẾ 2: LỊCH SỬ TẠO RANH GIỚI':'DESIGN 2: HISTORY DRAWS THE BORDER','THIẾT KẾ 4: PHƯƠNG TRÌNH':'DESIGN 4: EQUATION','THIẾT KẾ 6: NĂM NÉT TINH TẾ':'DESIGN 6: FIVE DESIGN CHOICES','DỮ LIỆU':'DATA','CÂU CHUYỆN KINH TẾ':'ECONOMIC STORY','KẾT QUẢ Q1':'RESULTS Q1','HÀM Ý':'IMPLICATIONS','HẠN CHẾ':'LIMITATIONS','BÀI HỌC':'LESSONS','KẾT':'CLOSING'}
for a, b in CM.items():
    s = s.replace('============ ' + a + ' ============', '============ ' + b + ' ============')
s = s.replace('"TP.HCM"', '"HCMC"').replace('>TP.HCM<', '>HCMC<')
open(p, 'w', encoding='utf-8').write(s)
