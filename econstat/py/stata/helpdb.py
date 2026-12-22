"""Help database: one line per command. Also feeds the compatibility page (tools_build.py writes compat.json).

Fields: names | syntax | Vietnamese | English | example | status | what is missing or different (vi / en)
Status: S = output checked against published numbers (Stata manuals or papers) or a Stata 17 log (LOG17, tests/stata17.log); C = follows the documented formulas, not yet compared
with real Stata; A = approximate (another algorithm, small differences expected); P = only part of the command is available."""

DB = """
# Dữ liệu / Data
use|use [varlist] [if] [in] using file [, clear]|Mở dữ liệu .dta (tệp, đường dẫn hoặc URL)|Load a .dta file (file, path or URL)|use price mpg if foreign==1 using auto.dta, clear|C|Giá trị khuyết mở rộng .a-.z trong tệp .dta đọc thành . / extended missing values .a-.z in .dta files are read as .
save saveold|save [file] [, replace]|Lưu dữ liệu .dta|Save data as .dta|save mydata, replace|C|.a-.z lưu thành . / .a-.z are saved as .
sysuse webuse|sysuse auto [, clear]|Mở dữ liệu mẫu|Load example data|sysuse auto, clear|P|auto.dta lấy từ GitHub; các tệp khác của stata-press.com bị trình duyệt chặn, cần tải tay (chạy trên máy thì tải được) / auto.dta comes from GitHub; browsers block other stata-press.com files, download them by hand (works with the local engine)
import insheet|import delimited|excel file [, clear]|Nhập csv, Excel|Import csv or Excel|import excel "data.xlsx", sheet("S1") firstrow clear|C|
export outsheet|export delimited|excel file [, replace]|Xuất csv, Excel|Export csv or Excel|export delimited using out.csv, replace|C|
infile infix|infix spec using file; infile vars using file|Đọc văn bản tự do hoặc cột cố định, từ điển .dct|Read free or fixed-column text, .dct dictionaries|infix id 1-4 str name 5-20 using raw.txt, clear|C|
input|input varlist ... end|Gõ dữ liệu trực tiếp|Type data in|input x str5 s|C|
merge|merge 1:1|m:1|1:m varlist using file [, keep() nogen]|Ghép ngang|Merge datasets|merge m:1 id using hh.dta, keep(3) nogen|C|
append|append using files|Ghép dọc|Append datasets|append using y2020 y2021|C|
joinby cross|joinby [varlist] using file [, unmatched()]|Ghép mọi cặp trong nhóm|All pairwise combinations within groups|joinby hhid using members.dta|C|
reshape|reshape wide|long stubs, i() j()|Chuyển rộng - dài|Wide - long|reshape long inc, i(id) j(year)|C|
collapse|collapse (stat) varlist [, by()]|Gộp dữ liệu theo nhóm|Aggregate by group|collapse (mean) wage (count) n=id, by(year)|C|
contract expand expandcl fillin|contract varlist; expand exp|Bảng tần suất, nhân bản, lấp đầy tổ hợp|Frequencies, duplication, filling|expand 3 if foreign|C|
stack xpose separate|separate var, by(g)|Xếp chồng, chuyển vị, tách biến|Stack, transpose, split a variable|separate mpg, by(foreign)|C|
drawnorm corr2data|drawnorm varlist [, n() means() corr() cov()]|Tạo dữ liệu chuẩn nhiều chiều|Multivariate normal data|drawnorm x y, n(500) corr(1 .5\\.5 1)|A|Phân phối đúng, từng số không trùng Stata / right distribution, draws differ from Stata
sample bsample|sample # [, count by()]|Lấy mẫu ngẫu nhiên|Random sampling|sample 10|A|Quan sát được chọn khác Stata dù cùng seed / selected rows differ from Stata even with the same seed
preserve restore|preserve ... restore|Cất và khôi phục dữ liệu|Keep and bring back the data|preserve|C|
frame frames cwf pwf frlink frget|frame create|change|put|copy|drop name; frame name: cmd|Nhiều bảng dữ liệu cùng lúc|Several datasets in memory|frame copy default sub|C|
sort gsort order|gsort [+|-]var ...|Sắp xếp|Sorting and ordering|gsort -price mpg|C|
describe codebook ds lookfor inspect|describe [varlist]|Thông tin dữ liệu|Describe the data|codebook rep78|C|
list browse|list [varlist] [if] [in]|Liệt kê|List observations|list make price in 1/5, clean noobs|C|
duplicates isid distinct unique|duplicates report|drop|tag varlist|Kiểm tra trùng, khóa|Duplicates and keys|duplicates report id year|C|
misstable mdesc mvencode mvdecode|misstable summarize|Giá trị khuyết|Missing values|mdesc|C|
datasignature|datasignature [set|confirm]|Chữ ký dữ liệu|Data signature|datasignature set|A|Chuỗi chữ ký khác Stata / the signature string differs from Stata

# Biến / Variables
generate replace|generate [type] newvar = exp [if]|Tạo và sửa biến|Create and change variables|gen lw = ln(wage) if wage>0|C|
egen|egen newvar = fcn(args) [, by()]|Biến theo nhóm, theo hàng|Group and row functions|egen mw = mean(wage), by(occ)|C|
rename drop keep clonevar|rename old new|Đổi tên, bỏ, giữ biến|Rename, drop, keep|rename (a b) (x y)|C|
recode encode decode destring tostring|recode var (rule) ..., gen()|Mã hóa, đổi kiểu|Recode and convert types|destring s, gen(x) ignore(",")|C|
label labmask notes char|label define|values|variable ...|Nhãn|Labels|label define yn 0 "no" 1 "yes"|C|
split format|split strvar, parse()|Tách chuỗi, định dạng|Split strings, formats|split name, parse(" ")|C|
xtile _pctile pctile centile cumul|xtile new = var, nq()|Phân vị|Quantiles|xtile q = wage, nq(5)|C|
winsor2|winsor2 vars, cuts(1 99) [replace]|Cắt ngoại lai|Winsorise|winsor2 price, cuts(1 99)|C|
ipolate mkspline|ipolate y x, gen(); mkspline|Nội suy, spline|Interpolation, splines|mkspline a 20 b = mpg|C|
rangestat|rangestat (stat) var, interval(key lo hi) [by()]|Thống kê cửa sổ trượt|Rolling-window statistics|rangestat (mean) x, interval(year -2 0) by(id)|C|Chưa có (reg) và (corr) / no (reg) or (corr)
date clock|date(s,"DMY"); clock(s,"DMYhms"); datediff(); age()|Hàm ngày giờ %td %tm %tq %tc|Date-time functions|gen d = date(s,"DMY")|C|%tC (giây nhuận) xử lý như %tc / %tC (leap seconds) is treated as %tc

# Mô tả và kiểm định / Descriptive statistics and tests
summarize tabstat|summarize [varlist] [, detail]|Thống kê mô tả|Summary statistics|tabstat price mpg, by(foreign) stat(mean sd n)|S|
tabulate tab1 tab2 tabi fre|tabulate a [b] [, chi2 row col exact]|Bảng tần suất|Frequency tables|tab rep78 foreign, chi2 row|C|
table dtable collect|table (rows) (cols) [, statistic()]|Bảng kiểu Stata 17|Stata 17 tables|table (rep78) (foreign), statistic(mean price)|P|Chưa có chiều thứ ba, command(), collect style/layout / no third dimension, command() or collect style/layout
correlate pwcorr spearman ktau|pwcorr vars [, sig star()]|Tương quan|Correlations|pwcorr price mpg weight, star(.05)|C|
ttest ttesti mean prtest prtesti|ttest var, by(g); ttest a == b|Kiểm định t, tỷ lệ|t and proportion tests|ttest price, by(foreign)|S|
sdtest sdtesti robvar oneway loneway median|oneway y g [, tabulate]|Phương sai, một nhân tố, trung vị|Variances, one-way ANOVA, medians|robvar price, by(foreign)|C|
ranksum signrank kwallis ksmirnov bitest bitesti|ranksum var, by(g)|Phi tham số|Nonparametric tests|ranksum mpg, by(foreign)|C|
swilk sfrancia sktest|swilk varlist|Phân phối chuẩn|Normality|swilk price|C|
proportion ratio total ci cii|proportion var|Tỷ lệ, tổng, khoảng tin cậy|Proportions, totals, intervals|proportion rep78|C|
power sampsi|power twomeans m1 m2 [, sd() n() power() k() m() rho()]|Cỡ mẫu, lực kiểm định, MDE, thiết kế cụm|Sample size, power, MDE, cluster designs|power twomeans 0 .3, sd(1)|C|Có onemean, twomeans, pairedmeans, oneproportion, twoproportions, onecorrelation / onemean, twomeans, pairedmeans, oneproportion, twoproportions, onecorrelation only
pca factor rotate screeplot loadingplot scoreplot|pca vars [, comp()]; factor vars [, pcf ipf]|Thành phần chính, nhân tố|Principal components, factors|pca price mpg weight|C|factor, ml chưa có / no factor, ml
alpha|alpha vars [, std item gen()]|Cronbach alpha|Cronbach's alpha|alpha q1-q5, item|C|
cluster canon hotelling manova|cluster wards vars; cluster gen g=groups(3)|Phân cụm, đa biến|Clustering, multivariate tests|cluster kmeans x y, k(3)|C|
stem dotplot|stem var|Đồ thị thân lá|Stem-and-leaf|stem mpg|C|

# Hồi quy / Regression
regress|regress y x [if] [weight] [, vce(robust|hc2|hc3|cluster a b)]|Hồi quy tuyến tính, cụm một hoặc nhiều chiều|OLS, one- or multiway clustering|regress price mpg i.foreign, vce(cluster rep78)|S|
areg reghdfe|reghdfe y x, absorb(a b#c d##c.x) [vce(cluster a b)]|Hiệu ứng cố định nhiều chiều|High-dimensional fixed effects|reghdfe y x, absorb(id year) vce(cluster id)|C|
ivregress ivreg2 ivreghdfe weakivtest|ivregress 2sls|liml|gmm y ex (en = z)|Biến công cụ|Instrumental variables|ivregress 2sls lwage exper (educ = nearc4), first|S|ivreg2: chưa có gmm2s, cue, kiểm định thừa biến / ivreg2: no gmm2s, cue or redundancy tests
qreg sqreg bsqreg iqreg|qreg y x [, quantile(.25) vce(robust)]|Hồi quy phân vị|Quantile regression|qreg price weight length foreign|S|sqreg dùng bootstrap, sai số chuẩn khác Stata do số ngẫu nhiên / sqreg standard errors depend on the random draws
glm|glm y x, family() link() [vce()]|Mô hình tuyến tính tổng quát|Generalised linear models|glm foreign mpg weight, family(binomial) link(probit)|S|
nl gmm mlexp ml|nl (y = {b0}+{b1}*exp({b2}*x))|Phi tuyến, GMM, ML tự viết|Nonlinear LS, GMM, your own likelihood|gmm (y-{b0}-{xb:x1 x2}), instruments(z1 z2 x1)|C|gmm: chưa có chương trình moment evaluator / gmm: no moment-evaluator programs
sureg reg3 mvreg|sureg (y1 x1) (y2 x2) [, corr]|Hệ phương trình|Systems of equations|sureg (price foreign mpg displ) (weight foreign length), corr|S|
anova|anova y a##b c.x|Phân tích phương sai|Analysis of variance|anova price rep78##foreign|C|Chưa có thiết kế lồng và repeated() / no nested designs or repeated()
cnsreg eivreg rreg boxcox|cnsreg y x, constraints(1)|Ràng buộc, sai số đo, bền vững, Box-Cox|Constrained, errors-in-variables, robust, Box-Cox|rreg mpg foreign weight|A|rreg: hệ số khớp Stata 17, sai số chuẩn nhỏ hơn khoảng 0,3%; boxcox chỉ có model(lhsonly) / rreg differs from the manual by about 0.01%; boxcox has model(lhsonly) only
truncreg intreg tobit churdle|tobit y x, ll(0)|Cắt cụt, kiểm duyệt|Truncated and censored|tobit hours age kids, ll(0)|C|
newey prais|newey y x, lag(4)|Sai số HAC, AR(1)|HAC errors, AR(1)|newey y x, lag(4)|C|
frontier|frontier y x [, distribution(hnormal)]|Biên ngẫu nhiên|Stochastic frontier|frontier lny lnk lnl|C|
stepwise nestreg fp|stepwise, pr(.2): regress y x1-x9|Chọn biến, khối lồng nhau, đa thức phân số|Variable selection, nested blocks, fractional polynomials|nestreg: regress y (x1) (x2 x3)|C|
lasso elasticnet dsregress poregress xporegress|lasso linear y x1-x50; dsregress y d, controls()|Lasso và suy luận sau lasso|Lasso and inference after lasso|dsregress lwage educ, controls(c.(x1-x20))|A|Chỉ mô hình tuyến tính; lambda có thể lệch nhẹ so với Stata / linear models only; lambda can differ slightly from Stata
sem|sem (y <- x) (L -> a b c) [, standardized]|Mô hình phương trình cấu trúc (quan sát và tiềm ẩn)|Structural equations with observed and latent variables|sem (m <- x) (y <- m x)|C|Chưa có group(), constraints(), ADF, gsem / no group(), constraints(), ADF or gsem
lowess lpoly|lpoly y x [, degree(1) ci gen()]|Làm trơn phi tham số|Nonparametric smoothing|lpoly price mpg, ci|C|

# Sau ước lượng / Postestimation
predict|predict newvar [, xb residuals pr ...]|Dự báo, phần dư, chẩn đoán|Predictions, residuals, diagnostics|predict r, residuals|C|
margins marginsplot|margins [vars] [, dydx() at() over() atmeans post]|Hiệu ứng biên|Marginal effects|margins, dydx(*) at(x=(0 1))|C|
test testparm lincom nlcom testnl lrtest|test x1 = x2|Kiểm định hệ số|Tests on coefficients|nlcom _b[x1]/_b[x2]|C|
contrast pwcompare|pwcompare g, effects mcompare(bonferroni)|So sánh mức|Comparisons of levels|contrast r.rep78|C|
estat|estat hettest|vif|ovtest|ic|gof|classification ...|Kiểm định sau mô hình|Post-model tests|estat hettest|C|
hausman suest linktest lroc|hausman fe re|So sánh mô hình|Model comparison|hausman fe re, sigmamore|C|
rvfplot rvpplot avplot avplots cprplot acprplot lvr2plot dfbeta|avplots|Đồ thị chẩn đoán|Diagnostic plots|rvfplot, yline(0)|C|
estimates|estimates store|restore|table|stats|Lưu mô hình|Store results|estimates table a b, se|C|
bootstrap jackknife permute simulate statsby rolling|bootstrap b=_b[x], reps(500): regress y x|Lấy mẫu lại, mô phỏng|Resampling and simulation|simulate b=_b[x], reps(200): mysim|C|Cùng seed cho runiform() giống Stata; thứ tự lấy mẫu của bootstrap chưa chắc trùng / runiform() follows Stata's generator; bootstrap draws may not match

# Biến rời rạc, đếm, chọn mẫu / Discrete, count and selection models
logit logistic probit cloglog|logit y x [, or vce()]|Nhị phân|Binary outcomes|logit foreign weight mpg|S|
ologit oprobit mlogit clogit|mlogit y x, baseoutcome(1) rrr|Thứ bậc, đa thức, có điều kiện|Ordered, multinomial, conditional|ologit rep78 mpg|C|
poisson nbreg gnbreg zip zinb tpoisson ppmlhdfe|ppmlhdfe y x, absorb(i j t)|Biến đếm, trọng lực|Counts and gravity|poisson n x, irr exposure(pop)|C|
fracreg betareg|fracreg logit y x|Tỷ lệ|Fractional outcomes|fracreg logit share x|C|
hetprobit hetregress biprobit heckprobit|biprobit y1 y2 x|Phương sai thay đổi, hai phương trình|Heteroskedastic and bivariate|biprobit work kid age|C|
heckman etregress ivprobit ivtobit|heckman y x, select(d = z x) [twostep]|Chọn mẫu, nội sinh|Selection and endogeneity|heckman lw educ, select(kids educ)|C|
mixed melogit meprobit mepoisson|mixed y x || school: z, cov(un)|Mô hình đa cấp|Multilevel models|mixed y x || id:|A|melogit/meprobit/mepoisson: chỉ hệ số chặn ngẫu nhiên một cấp / one level with a random intercept for me* commands

# Dữ liệu bảng / Panel data
xtset xtdescribe xtsum xttab xttrans xtline|xtset id t|Khai báo, mô tả bảng|Declare and describe panels|xtset id year|C|
xtreg|xtreg y x, fe|re|be|mle [vce()]|Hiệu ứng cố định, ngẫu nhiên|Fixed and random effects|xtreg y x, fe vce(cluster id)|C|
xtabond2 xtabond xtdpdsys|xtabond2 y l.y x, gmm() iv() [twostep robust]|GMM bảng động|Dynamic panel GMM|xtabond2 n l.n w, gmm(l.n) iv(w) twostep robust|C|xtdpdsys một bước không robust có thể lệch nhẹ / one-step non-robust xtdpdsys may differ slightly
xtlogit xtprobit xtpoisson xtnbreg|xtlogit y x, fe|re|Bảng phi tuyến|Nonlinear panels|xtlogit y x, fe|C|
xtivreg xthtaylor|xtivreg y (en = z) x, fe|IV cho bảng|Panel IV|xtivreg y (x=z), fe|C|
xtgls xtpcse xtscc xttest0 xttest3 xtserial xtcsd|xtscc y x, fe|Tương quan chéo, kiểm định|Cross-sectional dependence, tests|xtscc y x, fe|C|
xtunitroot xtcointtest|xtunitroot ips y|Nghiệm đơn vị, đồng liên kết|Unit roots, cointegration|xtunitroot llc y|P|xtcointtest chỉ có kao / xtcointtest kao only
xtmg xtpmg xthreg xtqreg qregpd|xtpmg d.y d.x, lr(l.y x) ec(ec) pmg|Dị biệt, ngưỡng, phân vị|Heterogeneous slopes, thresholds, quantiles|xtmg y x, cce|A|

# Chuỗi thời gian / Time series
tsset tsappend tsline tsfilter corrgram ac pac|tsset t|Khai báo, đồ thị, lọc|Declare, plot, filter|tsline gdp|C|
dfuller dfgls pperron kpss zandrews wntestq|dfuller y, lags(4) trend|Nghiệm đơn vị|Unit roots|dfuller y, lags(4) trend|C|
arima arch|arima y, arima(1,1,1)|ARIMA, GARCH|ARIMA, GARCH|arch r, arch(1) garch(1)|C|
var svar vec vecrank varsoc vargranger varstable varlmar irf|var y1 y2, lags(1/2)|VAR, SVAR, VECM|VAR, SVAR, VECM|var dln_inv dln_inc, lags(1/2)|C|
ardl|ardl y x, lags(1 2) ec|ARDL và bounds test|ARDL and bounds test|ardl y x, aic ec|C|
dsge dsgenl bayes|dsge (eq) (eq)|DSGE tuyến tính, phi tuyến, Bayes|DSGE models|dsge (p = {beta}*F.p + {k}*y) ...|S|

# Suy diễn nhân quả / Causal inference
teffects tebalance|teffects ra|ipw|ipwra|aipw|psmatch|nnmatch (y x) (d z)|Hiệu ứng can thiệp|Treatment effects|teffects ipwra (bweight mage) (mbsmoke mage medu)|S|Chỉ can thiệp nhị phân; psmatch dùng sai số AI (2006) / binary treatment only; psmatch uses AI (2006) errors
psmatch2 pstest psgraph kmatch cem ebalance|psmatch2 d x, out(y) n(1)|Ghép cặp, cân bằng entropy|Matching, entropy balancing|ebalance d x1 x2, targets(2)|A|kmatch coi trọng số là cố định; cem dùng quy tắc Sturges cho điểm cắt / kmatch treats weights as fixed; cem uses Sturges cutpoints
didregress xtdidregress|didregress (y) (d), group(g) time(t)|DID chuẩn|Standard DID|didregress (y) (d), group(state) time(year)|C|
csdid drdid|csdid y [x], ivar() time() gvar() [notyet]|Callaway và Sant'Anna|Callaway and Sant'Anna|csdid y, ivar(id) time(t) gvar(g)|C|drdid chỉ cho dữ liệu bảng hai kỳ / drdid: two-period panels only
did_imputation|did_imputation y i t Ei [, horizons() pretrends()]|Borusyak, Jaravel, Spiess|Borusyak, Jaravel, Spiess|did_imputation y id t gi, horizons(0/5) autosample|C|Chưa có leaveout, avgeffectsby() tùy chọn / no leaveout or custom avgeffectsby()
did_multiplegt_dyn|did_multiplegt_dyn y g t d [, effects() placebo()]|de Chaisemartin, D'Haultfoeuille|de Chaisemartin, D'Haultfoeuille|did_multiplegt_dyn y id t d, effects(3) placebo(2)|A|Sai số chuẩn bằng bootstrap theo nhóm, bản gốc dùng công thức giải tích / group-bootstrap errors, the original uses analytic formulas
eventstudyinteract jwdid bacondecomp|jwdid y, ivar() tvar() gvar()|Sun-Abraham, Wooldridge, Goodman-Bacon|Sun-Abraham, Wooldridge, Goodman-Bacon|bacondecomp y d|C|jwdid, bacondecomp chưa có biến kiểm soát / no covariates in jwdid and bacondecomp
sdid synth synth2|synth2 y x..., trunit() trperiod()|Đối chứng tổng hợp|Synthetic control|sdid y id t d, vce(placebo)|A|synth2 tối ưu V bằng Nelder-Mead / synth2 optimises V by Nelder-Mead
rdrobust rdbwselect rdplot rddensity|rdrobust y x, c(0)|RDD|RDD|rdrobust vote margin, c(0)|S|
ritest boottest|boottest x = 0, reps(999)|Hoán vị, wild bootstrap|Randomisation inference, wild bootstrap|boottest x, reps(999)|C|boottest: sau regress, areg, reghdfe, một ràng buộc / after regress, areg, reghdfe; one restriction
psacalc oaxaca|psacalc delta x, rmax(.9)|Oster, Oaxaca-Blinder|Oster, Oaxaca-Blinder|oaxaca lw educ exp, by(female)|C|

# Khảo sát, dữ liệu khuyết, sống sót / Survey, missing data, survival
svyset svy|svyset psu [pw=w], strata(s); svy: cmd|Khảo sát phức hợp|Complex surveys|svy, subpop(female): mean wage|C|Tuyến tính hóa, một giai đoạn; chưa có BRR, jackknife / linearisation, one stage; no BRR or jackknife
mi|mi set; mi register imputed; mi impute chained; mi estimate:|Gán bội dữ liệu khuyết|Multiple imputation|mi impute chained (pmm, knn(5)) x = z, add(20)|A|mvn được xấp xỉ bằng chuỗi hồi quy tuyến tính; số ngẫu nhiên khác Stata / mvn is approximated by chained linear regressions; draws differ
stset sts stcox streg stsum|stset t, failure(d); stcox x|Phân tích sống sót|Survival analysis|sts graph, by(drug)|C|Một bản ghi mỗi đối tượng; chưa có stcrreg / one record per subject; no stcrreg

# Bảng và báo cáo / Tables and reports
eststo esttab estout estpost|esttab a b using t.tex, se star(* .1 ** .05 *** .01)|Bảng kết quả|Regression tables|esttab using t.rtf, replace|C|
outreg2 asdoc etable|outreg2 using t.doc, replace|Bảng Word, Excel|Word and Excel tables|outreg2 using t.doc, replace|P|asdoc: sum và lệnh ước lượng / asdoc: sum and estimation commands
putexcel putdocx|putexcel set f.xlsx; putexcel A1=("text")|Ghi Excel, Word|Write Excel and Word|putdocx table t = etable|P|Chưa có putpdf, ảnh trong putexcel / no putpdf or images in putexcel

# Đồ thị / Graphs
twoway scatter line connected histogram kdensity|twoway (scatter y x) (lfit y x) [, by()]|Đồ thị hai chiều (hơn 40 kiểu)|Two-way graphs (over 40 types)|twoway (scatter price mpg) (lfitci price mpg)|C|Hình vẽ bằng matplotlib, không giống từng điểm ảnh / drawn by matplotlib, not pixel-identical
graph|graph bar|hbar|box|dot|pie|matrix|combine|export|save|use|Đồ thị khác, xuất tệp|Other graphs, export|graph export f.png, replace|C|.gph chỉ mở lại được trong EconStat / .gph files reopen only in EconStat
coefplot event_plot|coefplot a b, drop(_cons)|Đồ thị hệ số|Coefficient plots|event_plot, stub_lag(tau#) stub_lead(pre#)|C|
binscatter heatplot vioplot|binscatter y x, controls(z) absorb(id)|Phân nhóm, nhiệt, violin|Binned, heat and violin plots|binscatter wage age, controls(educ)|C|Chưa có binsreg / no binsreg
quantile qnorm pnorm qqplot symplot|qnorm x|Phân phối|Distribution plots|qnorm price|C|

# Lập trình / Programming
local global scalar matrix mata|local x = 3; matrix B = inv(A)|Macro, ma trận, Mata|Macros, matrices, Mata|mata: st_matrix("B", A'*A)|P|Mata: chưa có struct, class, con trỏ / Mata: no structures, classes or pointers
foreach forvalues while if|foreach v of varlist x* { ... }|Vòng lặp, điều kiện|Loops and conditions|forvalues i = 1/10 { ... }|C|
program syntax args return ereturn|program define name, rclass|Viết lệnh mới, tệp .ado|New commands, .ado files|program mysim, rclass|C|Không chạy tệp .ado dùng thư viện Mata đã biên dịch / .ado files that need compiled Mata libraries do not run
by bysort quietly capture noisily|bysort g (t): cmd|Tiền tố|Prefixes|bysort id (year): gen n = _n|C|
tempvar tempfile postfile file log|tempfile f|Tệp tạm, ghi tệp, log|Temporary files, text files, logs|log using a.log, replace|C|
python|python: ... end|Chạy Python trong do-file|Python inside do-files|python: print(1+1)|C|
"""

# commands whose whole output matches the log of Stata/MP 17 in tests/stata17.log (at the options used there), and those that match up to
# the stopping rule of the optimiser or random draws (tests/stata17_known.txt)
LOG17 = set("""sysuse generate replace egen collapse reshape expand xtile table tabulate summarize tabstat pwcorr spearman ktau ttest sdtest oneway
ranksum kwallis swilk sktest power pca factor alpha centile regress areg reghdfe ivregress ivreg2 qreg sureg reg3 newey prais intreg fracreg
margins testparm lincom nlcom estat hausman lroc estimates logit probit cloglog poisson heckman xtset xtsum xtreg xtabond xtabond2 xtlogit xtivreg
xtgls xtpcse xttest0 xtunitroot tsset corrgram dfuller dfgls pperron var vec vecrank varsoc vargranger varstable varlmar teffects tebalance psmatch2
csdid rdrobust oaxaca stset sts stcox stsum matrix mata""".split())
CLOSE17 = set("""glm nl rreg truncreg boxcox ologit oprobit mlogit nbreg xtpoisson ppmlhdfe mixed bacondecomp did_imputation arima arch streg sem anova
tobit""".split())

MISSING = """
gsem irt fmm lca|Mô hình tiềm ẩn tổng quát, IRT, hỗn hợp hữu hạn|Generalised latent models, IRT, finite mixtures
spregress spivregress spxtregress|Hồi quy không gian|Spatial regression
npregress asclogit cmclogit cmmixlogit mprobit nlogit|Hồi quy phi tham số nhiều biến, mô hình lựa chọn|Multivariate nonparametric regression, choice models
bayesmh bayes: (ngoài / other than dsge)|Bayes tổng quát|General Bayesian estimation
stcrreg stintreg|Rủi ro cạnh tranh, kiểm duyệt khoảng|Competing risks, interval-censored survival
meta metan|Phân tích gộp|Meta-analysis
honestdid did2s stackedev|Độ nhạy xu hướng song song, DID hai bước|Parallel-trend sensitivity, two-stage DID
mswitch ucm sspace dfactor mgarch|Markov switching, không gian trạng thái, GARCH đa biến|Markov switching, state space, multivariate GARCH
rwolf wyoung xtoverid ivreg2h|Kiểm định bội, công cụ phụ|Multiple testing, generated instruments
binsreg grstyle schemepack|binsreg, giao diện đồ thị|binsreg, graph schemes
dyndoc markdown putpdf|Tài liệu động, PDF|Dynamic documents, PDF
"""


def entries():
    out, grp = [], ('', '')
    for ln in DB.strip().split('\n'):
        ln = ln.strip()
        if not ln:
            continue
        if ln.startswith('# '):
            grp = tuple(x.strip() for x in ln[2:].split(' / '))
            continue
        # syntax and example may contain | (as in Stata's own notation): split from both ends around the status field
        f = ln.split('|')
        k = next(i for i in range(len(f) - 1, 0, -1) if f[i] in ('S', 'C', 'A', 'P'))
        note = '|'.join(f[k + 1:])
        nv, _, ne = note.partition(' / ')
        head, body = f[0], f[1:k]
        # body = syntax..., vi, en, example...; the Vietnamese field is the first one with a Vietnamese description
        j = _desc(body)
        nm = head.split()
        ok, cl = [n for n in nm if n in LOG17], [n for n in nm if n in CLOSE17]
        if (ok or cl) and f[k] == 'C' and len(ok) == len(nm):
            f[k] = 'S'
        if ok or cl:
            j_ = ', '.join
            nv = '; '.join(x for x in (nv.strip(), 'khớp log Stata 17: ' + j_(ok) if ok else '', 'khớp đến chữ số thứ 4-7: ' + j_(cl) if cl else '') if x)
            ne = '; '.join(x for x in (ne.strip(), 'matches a Stata 17 log: ' + j_(ok) if ok else '', 'matches to the 4th-7th digit: ' + j_(cl) if cl else '') if x)
        out.append({'group': grp, 'names': nm, 'syntax': '|'.join(body[:j]), 'vi': body[j], 'en': body[j + 1], 'ex': '|'.join(body[j + 2:]), 'status': f[k], 'note': (nv.strip(), ne.strip())})
    return out


_VI = set('ăâđêôơưáàảãạấầẩẫậắằẳẵặéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ')
_PLAIN = {'ARIMA, GARCH', 'Ghi Excel, Word', 'VAR, SVAR, VECM', 'Cronbach alpha', 'RDD', "Callaway và Sant'Anna", 'Borusyak, Jaravel, Spiess', "de Chaisemartin, D'Haultfoeuille", 'Sun-Abraham, Wooldridge, Goodman-Bacon', 'Oster, Oaxaca-Blinder', 'Macro, ma trận, Mata'}


def _desc(body):
    for j in range(1, len(body)):
        if body[j] in _PLAIN or any(c in _VI for c in body[j].lower()):
            return j
    raise ValueError(body)


def find(name):
    return next((e for e in entries() if name in e['names']), None)


def missing():
    return [dict(zip(('names', 'vi', 'en'), ln.split('|'))) for ln in MISSING.strip().split('\n')]
