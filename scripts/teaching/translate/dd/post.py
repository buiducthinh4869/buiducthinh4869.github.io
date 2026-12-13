import sys, re
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
R = [
 ('<b>hurts</b> the middle group', '<b>hurt</b> the middle group'),
 ('within <b>no</b> tracking</td>', 'within <b>untracked</b> schools</td>'),
 ('and the middle group <b>no</b>.', 'and the middle group <b>not at all</b>.'),
 ('KTC 95% <b>[−0,21; 0,21]</b>', '95% CI <b>[−0.21; 0.21]</b>'),
 ('KTC 95%:', '95% CI:'),
 ('>14,4% · 9,7%<', '>14.4% · 9.7%<'),
 ('"≈ 1,6 SD"', '"≈ 1.6 SD"'),
 ('"5.795 / 5.279"', '"5,795 / 5,279"'),
 ('"5.490 / 5.001"', '"5,490 / 5,001"'),
 ('"0,507":"0,365"', '"0.507":"0.365"'),
 ('"0,445 (0,117)"', '"0.445 (0.117)"'),
 ('"0,855 (0,278)"', '"0.855 (0.278)"'),
 ('"−0,063 (0,306)"', '"−0.063 (0.306)"'),
 ('"1,052 (0,368)"', '"1.052 (0.368)"'),
 ('"TRƯỜNG CHIA LỚP"', '"TRACKING SCHOOLS"'),
 ('"TRƯỜNG KHÔNG CHIA"', '"UNTRACKED SCHOOLS"'),
 ('"Nhóm 20-phân vị points đầu vào của chính pupils"', '"Vigintile of own baseline score"'),
 ('"Baseline score trung bình của bạn cùng lớp"', '"Mean baseline score of classmates"'),
 ('[430,"05/2005"', '[430,"May 2005"'),
 ('[1050,"11/2006"', '[1050,"Nov 2006"'),
 ('[1340,"11/2007"', '[1340,"Nov 2007"'),
 ('<b>p = 0,046</b>', '<b>p = 0.046</b>'),
 ('teaches about <em>RCT</em>?', 'teaches about <em>RCTs</em>?'),
 ('["No tracking","Upper section","Lower section"][k]', '["Untracked","Upper","Lower"][k]'),
 ('"01–03/2005"', '"Jan–Mar 2005"'),
 ('toFixed(d).replace(".",",")', 'toFixed(d)'),
]
for a, b in R:
    n = s.count(a)
    if n == 0:
        print('MISSING', a)
    s = s.replace(a, b)
# remaining p = 0,06 / SE 0,10 style strings in JS data
s = re.sub(r'"(p = |SE )(−?\d),(\d+)(\**)"', r'"\1\2.\3\4"', s)
open(p, 'w', encoding='utf-8').write(s)
