*============================================================================
* DOI CHIEU ECONSTAT VOI STATA THAT  (Stata 17 tro len)
* Cach chay: mo file nay roi bam Execute (do) mot lan. Can Internet lan dau.
*  - Tu cai cac package con thieu tu SSC
*  - Tu ghi log: doi_chieu_econstat.log, trong thu muc lam viec hien tai
*    (la thu muc chua file nay neu ban mo file bang cach nhap dup)
*  - Lenh nao loi thi ghi loi vao log roi chay tiep
*  - Neu thu muc khong ghi duoc, log chuyen sang thu muc Home cua ban
* LUU Y: file nay xoa du lieu dang mo trong Stata (clear all)
*============================================================================
version 17
clear all
macro drop _all
set more off
capture log close _all

*---------------------------------------------------------------- 1. Cai package
global thieu ""
local pk require ftools reghdfe ppmlhdfe estout ranktest ivreg2 xtabond2
local pk `pk' boottest rdrobust drdid csdid did_imputation bacondecomp
local pk `pk' psmatch2 winsor2 oaxaca coefplot
foreach p of local pk {
    capture which `p'
    if _rc {
        display as text "Dang cai `p' ..."
        capture noisily ssc install `p', replace
        capture which `p'
        if _rc global thieu "$thieu `p'"
    }
}

*---------------------------------------------------------------- 2. Mo log
capture log using "doi_chieu_econstat.log", replace text
if _rc {
    cd ~
    log using "doi_chieu_econstat.log", replace text
}
set linesize 120
display "Stata version: " c(stata_version)
display "Package khong cai duoc: $thieu"

*---------------------------------------------------------------- 3. Du lieu auto
capture noisily sysuse auto, clear
capture noisily summarize price mpg weight, detail
capture noisily tabstat price mpg, by(foreign) statistics(n mean sd p50 iqr)
capture noisily tabulate rep78 foreign, chi2 exact V gamma
capture noisily tabulate foreign, summarize(price)
capture noisily table (rep78) (foreign), statistic(mean price)
capture noisily pwcorr price mpg weight, sig
capture noisily spearman price mpg
capture noisily ktau price mpg
capture noisily ttest price, by(foreign) unequal
capture noisily sdtest price, by(foreign)
capture noisily ranksum price, by(foreign)
capture noisily kwallis price, by(rep78)
capture noisily swilk price mpg
capture noisily sktest price mpg
capture noisily oneway price rep78, tabulate bonferroni
capture noisily pca price mpg weight length
capture noisily factor price mpg weight length, pcf
capture noisily alpha price mpg weight length, std
capture noisily centile price, centile(10 50 90)
capture noisily power twomeans 0 0.3, sd(1)

*---------------------------------------------------------------- 4. Hoi quy
capture noisily regress price mpg weight i.foreign
capture noisily estat hettest
capture noisily estat ovtest
capture noisily estat vif
capture noisily estat ic
capture noisily estat imtest
capture noisily regress price mpg weight, vce(hc3)
capture noisily regress price mpg weight, vce(cluster rep78)
capture noisily regress price c.mpg##i.foreign weight, vce(robust)
capture noisily margins foreign, at(mpg=(15 25))
capture noisily margins, dydx(*)
capture noisily lincom mpg + weight
capture noisily nlcom _b[mpg]/_b[weight]
capture noisily testparm i.foreign#c.mpg
capture noisily qreg price mpg weight
capture noisily qreg price mpg weight, quantile(.25) vce(robust)
capture noisily glm price mpg weight, family(gamma) link(log)
capture noisily nl (price = {b0} + {b1}*exp({b2=-.1}*mpg))
capture noisily rreg price mpg weight
capture noisily sureg (price mpg weight) (length mpg weight), corr
capture noisily reg3 (price mpg weight) (length mpg turn)
capture noisily anova price rep78 foreign
capture noisily truncreg price mpg weight, ll(4000)
capture noisily tobit price mpg weight, ll(4000)
capture noisily intreg price price mpg weight
capture noisily boxcox price mpg weight, model(lhsonly)
capture noisily ivregress 2sls price weight (mpg = length turn), first
capture noisily estat firststage
capture noisily estat overid
capture noisily estat endogenous
capture noisily ivregress liml price weight (mpg = length turn)
capture noisily ivregress gmm price weight (mpg = length turn)
capture noisily ivreg2 price weight (mpg = length turn), robust

*---------------------------------------------------------------- 5. Roi rac, dem
capture noisily logit foreign mpg weight
capture noisily estat gof, group(10)
capture noisily estat classification
capture noisily lroc, nograph
capture noisily margins, dydx(mpg) atmeans
capture noisily logit foreign mpg weight, or vce(robust)
capture noisily probit foreign mpg weight
capture noisily margins, dydx(*)
capture noisily cloglog foreign mpg weight
capture noisily ologit rep78 mpg weight
capture noisily oprobit rep78 mpg weight
capture noisily mlogit rep78 mpg if rep78>=3, baseoutcome(3)
capture noisily poisson rep78 mpg weight, irr
capture noisily nbreg trunk mpg weight
generate double share = gear_ratio/5
capture noisily fracreg logit share mpg weight
capture noisily heckman price mpg, select(foreign = weight length) twostep

*---------------------------------------------------------------- 6. Nhan qua
capture noisily teffects ra (price mpg weight) (foreign)
capture noisily teffects ipw (price) (foreign mpg)
capture noisily teffects ipwra (price mpg) (foreign mpg)
capture noisily teffects aipw (price mpg) (foreign mpg)
capture noisily tebalance summarize
capture noisily teffects nnmatch (price mpg weight) (foreign)
capture noisily teffects psmatch (price) (foreign mpg)
capture noisily psmatch2 foreign mpg weight, outcome(price) neighbor(1)
capture noisily oaxaca price mpg weight, by(foreign) pooled

*---------------------------------------------------------------- 7. Bang mo phong
* 60 don vi, 12 ky; xu ly bat dau ky 5 hoac ky 8; chi dung runiform()
clear
set seed 12345
set obs 60
generate id = _n
generate double a = invnormal(runiform())
generate g = cond(id<=20, 0, cond(id<=40, 5, 8))
expand 12
bysort id: generate t = _n
sort id t
generate double x = invnormal(runiform()) + .5*a
generate double z = invnormal(runiform()) + .3*x
generate byte d = g>0 & t>=g
generate double y = 1 + a + .1*t + .5*x + 1.5*d + invnormal(runiform())
generate double w = 1 + z + .5*x + invnormal(runiform())
generate int k = floor(exp(.2 + .3*x + .2*a)*2*runiform())
xtset id t
capture noisily summarize y x z d k
capture noisily xtsum y x
capture noisily xtreg y x d, fe
capture noisily estimates store fe
capture noisily xtreg y x d, re
capture noisily estimates store re
capture noisily hausman fe re
capture noisily xttest0
capture noisily xtreg y x d, fe vce(cluster id)
capture noisily xtreg y x d, be
capture noisily xtivreg y x (w = z), fe
capture noisily xtlogit d x, fe
capture noisily xtpoisson k x, re
capture noisily xtgls y x d, panels(heteroskedastic) corr(ar1)
capture noisily xtpcse y x d
capture noisily xtunitroot ips y
capture noisily xtunitroot llc y
capture noisily areg y x d, absorb(id) vce(cluster id)
capture noisily reghdfe y x d, absorb(id t) vce(cluster id)
capture noisily reghdfe y x d, absorb(id t) vce(cluster id t)
capture noisily ppmlhdfe k x, absorb(id t) vce(cluster id)
capture noisily xtabond y x, lags(1)
capture noisily xtabond y x, lags(1) twostep vce(robust)
capture noisily estat abond
capture noisily xtabond2 y L.y x, gmm(L.y, lag(1 3)) iv(x) twostep robust
capture noisily mixed y x d || id:
capture noisily mixed y x d || id: x, covariance(unstructured) reml
capture noisily regress y x d i.t, vce(cluster id)
capture noisily boottest d, reps(999) seed(1) nograph
capture noisily bacondecomp y d, ddetail
generate double ei = g if g>0
capture noisily did_imputation y id t ei, autosample
capture noisily csdid y, ivar(id) time(t) gvar(g) method(reg)
capture noisily estat simple
capture noisily estat event
capture noisily bootstrap b=_b[x], reps(50) seed(1) nodots: regress y x

*---------------------------------------------------------------- 8. RDD
capture noisily rdrobust y x, c(0)
capture noisily rdrobust y x, c(0) all bwselect(msetwo)

*---------------------------------------------------------------- 9. Chuoi thoi gian
clear
set seed 2024
set obs 200
generate t = tq(1970q1) + _n - 1
format t %tq
tsset t
generate double e1 = invnormal(runiform())
generate double e2 = invnormal(runiform())
generate double y1 = e1 in 1
generate double y2 = e2 in 1
replace y1 = .5*y1[_n-1] + e1 in 2/l
replace y2 = .2*y1[_n-1] + .6*y2[_n-1] + .4*e1 + e2 in 2/l
generate double s1 = sum(e1)
generate double s2 = s1 + y2
capture noisily dfuller s1, lags(2) regress
capture noisily pperron y1
capture noisily dfgls s1, maxlag(4)
capture noisily corrgram y1, lags(8)
capture noisily regress y1 y2
capture noisily estat bgodfrey, lags(2)
capture noisily estat archlm, lags(2)
capture noisily estat dwatson
capture noisily newey y1 y2, lag(4)
capture noisily prais y1 y2
capture noisily arima y1, ar(1) ma(1)
capture noisily arch y1, arch(1) garch(1)
capture noisily varsoc y1 y2
capture noisily var y1 y2, lags(1/2)
capture noisily vargranger
capture noisily varlmar
capture noisily varstable
capture noisily vecrank s1 s2, lags(2)
capture noisily vec s1 s2, lags(2) rank(1)

*---------------------------------------------------------------- 10. Song sot, sem
clear
set seed 99
set obs 300
generate double x = invnormal(runiform())
generate byte tr = runiform()>.5
generate double u = -ln(runiform())/(.1*exp(.5*x - .4*tr))
generate byte fail = u<15
replace u = min(u, 15)
generate double f = invnormal(runiform())
forvalues i = 1/4 {
    generate double m`i' = f + .8*invnormal(runiform())
}
stset u, failure(fail)
capture noisily stsum, by(tr)
capture noisily sts test tr
capture noisily stcox x tr
capture noisily stcox x tr, nohr efron
capture noisily streg x tr, distribution(weibull)
capture noisily sem (F -> m1 m2 m3 m4)
capture noisily estat gof, stats(all)

*---------------------------------------------------------------- 11. Du lieu, ham
clear
set seed 7
set obs 12
generate g = ceil(_n/4)
bysort g: generate j = _n
generate double v = round(runiform(), .001)
egen double mg = mean(v), by(g)
egen double sg = sd(v), by(g)
egen r = rank(v)
xtile q = v, nquantiles(3)
capture noisily list, sepby(g)
preserve
collapse (mean) mv=v (sd) sv=v (count) n=v (p50) med=v, by(g)
capture noisily list
restore
keep g j v
reshape wide v, i(g) j(j)
capture noisily list
display %12.8f runiform() %12.8f rnormal() %12.8f rgamma(2,1) %6.0f rpoisson(4)
display %td date("22/12/2026","DMY") "  " mdy(12,22,2026) "  " dow(mdy(12,22,2026))
display invttail(20,.025) "  " chi2tail(3,7.8) "  " Ftail(2,30,4) "  " normal(1.96)
matrix A = (4,1\1,3)
matrix B = invsym(A)
matrix list B
matrix symeigen X L = A
matrix list L
mata: invsym((4,1\1,3))*(1\2)

clear
set obs 5
generate double c = 1
replace c = .5*c[_n-1] + 1 in 2/l
capture noisily list

*---------------------------------------------------------------- 12. Ket thuc
display "HET. Package khong cai duoc: $thieu"
display "Log nam o: " c(pwd)
log close
