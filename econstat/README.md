# EconStat

**[English](#english) · [Tiếng Việt](#tiếng-việt)** — giao diện có hai ngôn ngữ, đổi bằng nút **VI / EN** (hoặc `?lang=en` / `?lang=vi` trên URL).

> Lệnh viết theo cú pháp do-file của Stata®, nhãn hiệu đã đăng ký của StataCorp LLC. EconStat là dự án giáo dục độc lập, không liên kết với StataCorp.
> Commands follow the do-file syntax of Stata®, a registered trademark of StataCorp LLC. EconStat is an independent educational project, not affiliated with StataCorp.

## English

EconStat runs do-files entirely in the browser (Python/Pyodide), for teaching and research: data management, descriptive statistics, regression, panel data, time series, DSGE models (dsge, dsgenl, Bayesian estimation with bayes: dsge), and causal inference (RCT, IV, DID, matching, RDD, SCM).

**Try it:** https://buiducthinh4869.github.io/econstat/?lang=en

- Open a folder on your computer (Chrome/Edge) so `use`, `save`, `graph export`, `esttab using`, `outreg2`, `log using` read and write it directly; in other browsers, drag files in and download results.
- Your data never leave your computer.
- Large files (e.g. CEPII BACI): files over 32 MB are read straight from disk when needed instead of being copied into the browser's memory; `import delimited` and `use` read them block by block. Load only what you need with `use varlist if exp using file.dta` (the `if` is applied while reading). Everything in memory is stored as double, so a year of BACI (~10 million rows) needs about 0.5 GB, and the browser allows about 2–4 GB in total.
- Eight example do-files in English (`examples/do_en`) and Vietnamese (`examples/do`), all using real data downloaded directly from GitHub. Type `help` for the list of supported commands and `help <command>` for syntax and options; the [Compatibility](https://buiducthinh4869.github.io/econstat/compat.html?lang=en) page says what was checked against published numbers and what is missing.
- **Run on this computer:** `local/econstat_local.py` runs do-files with the Python on your computer (faster, no browser memory limit).

**Important:** EconStat is an emulator for teaching and research and is not a substitute for commercial statistical software. All results are for reference only; users are responsible for checking them with official software before using them in research, theses or publications. EconStat accepts no liability for how results are used.

## Tiếng Việt

Kinh tế lượng với do-file chạy hoàn toàn trong trình duyệt (Python/Pyodide), phục vụ giảng dạy và nghiên cứu, gồm các phương pháp suy diễn nhân quả: RCT, IV, DID (TWFE, didregress, csdid, sdid), matching (psmatch2, teffects psmatch, teffects nnmatch với khoảng cách Mahalanobis/ematch/biasadj, kmatch), RDD (rdrobust, rdplot, rddensity), SCM (synth2); cùng mô hình DSGE tuyến tính và phi tuyến (dsge, dsgenl, vce(robust), estat policy/transition/stable/steady/covariance, irf, predict dynamic(), ước lượng Bayes bằng bayes: dsge với bayesstats, bayesgraph, bayesirf).
Ngoài ra có các mô hình phi tuyến poisson, nbreg, ppmlhdfe, tobit, ologit/oprobit, mlogit và các lệnh dữ liệu decode, split, tsfill, fillin, contract, winsor2.

**Chuỗi thời gian:** dfuller, pperron, kpss, zandrews, arima, arch/garch/egarch/tarch, var, svar, irf, vecrank, vec, ardl (bounds test PSS/Kripfganz–Schneider).
**Dữ liệu bảng nâng cao:** xtabond2, xtabond, xtdpdsys (GMM, Hansen/Sargan, AR(1)/AR(2), Windmeijer), xtunitroot (llc, ips, ht, breitung, fisher, hadri), xtcointtest kao, xtlogit/xtprobit/xtpoisson/xtnbreg (fe/re), xtivreg (fe/fd/be/re), xthtaylor, xtmg, xtpmg, xthreg, xtqreg, qregpd, xtgls, xtpcse, xtscc, xttest0, xttest3, xtserial, xtcsd.

**Dùng ngay:** https://buiducthinh4869.github.io/econstat/

- Mở một thư mục trên máy (Chrome/Edge) để `use`, `save`, `graph export`, `esttab using`, `outreg2`, `log using` đọc/ghi trực tiếp.
- Trình duyệt khác: kéo thả file lên, tải kết quả về (từng file hoặc .zip).
- Dữ liệu không rời khỏi máy người dùng.
- Dữ liệu lớn (ví dụ CEPII BACI): file trên 32 MB được đọc thẳng từ ổ đĩa khi cần, không chép vào bộ nhớ của trình duyệt; `import delimited` và `use` đọc từng khối. Chỉ nạp phần cần dùng bằng `use danh_sách_biến if điều_kiện using file.dta` (điều kiện `if` được áp dụng ngay khi đọc). Dữ liệu trong bộ nhớ lưu dạng double, nên một năm BACI (khoảng 10 triệu dòng) cần khoảng 0,5 GB, trong khi trình duyệt chỉ cho dùng khoảng 2–4 GB.

## Lưu ý quan trọng

Lưu ý: EconStat chỉ là công cụ mô phỏng phục vụ học tập, không thay thế được phần mềm thống kê thương mại. Mọi kết quả chỉ mang tính tham khảo; người dùng tự chịu trách nhiệm kiểm tra lại bằng phần mềm chính thức trước khi đưa vào nghiên cứu, luận văn hay công bố. EconStat không chịu trách nhiệm về việc sử dụng kết quả.

## Do-file mẫu
Tám do-file trong `examples/do` (bản tiếng Anh tương ứng trong `examples/do_en`), đều dùng dữ liệu thật tải trực tiếp từ GitHub (không cần mô phỏng hay tải file lên):

| File | Nội dung | Dữ liệu |
|---|---|---|
| `1_Co_ban_auto.do` | Các lệnh cơ bản | auto.dta |
| `2_RCT_Thornton2008_HIV.do` | RCT: cân bằng, ATE, dose-response, randomization inference | Thornton (2008, AER) |
| `3_DID_Castle_Doctrine.do` | DiD 2x2, TWFE, event study, Callaway–Sant'Anna | Cheng & Hoekstra (2013, JHR) |
| `4_IV_Card1995.do` | IV/2SLS, giai đoạn 1, Wald, kiểm định sau IV | Card (1995) |
| `5_RDD_Senate.do` | RDD: rdplot, rdrobust, băng thông, rddensity, placebo | Lee (2008); Cattaneo et al. (2015) |
| `6_SCM_California_Prop99.do` | SCM: synth2, placebo không gian/thời gian, leave-one-out | Abadie et al. (2010, JASA) |
| `7_Matching_LaLonde_PSM_MDM_DiD.do` | PSM, kernel, IPW, DR, Mahalanobis, matching + DiD | LaLonde (1986); Dehejia & Wahba (1999) |
| `8_DSGE_NewKeynesian_RBC.do` | DSGE: New Keynesian tuyến tính (dsge), RBC phi tuyến (dsgenl), ma trận chính sách, trạng thái dừng, IRF, kịch bản giả định, sai số chuẩn robust, dự báo động, ước lượng Bayes | usmacro2 (FRED); Stata [DSGE] Intro 3e |

## Độ tương thích
Trang [Độ tương thích](https://buiducthinh4869.github.io/econstat/compat.html) liệt kê từng nhóm lệnh: đã đối chiếu với số liệu công bố, chưa đối chiếu, gần đúng, hỗ trợ một phần, và những lệnh chưa có. Gõ `help <lệnh>` để xem cú pháp, tùy chọn và ví dụ ngay trong Results. Tùy chọn không được hỗ trợ sẽ báo lỗi thay vì bị bỏ qua.

- `runiform()` dùng bộ sinh mt64 như Stata 14 trở lên; `rnormal()` và các phân phối khác có thể không trùng từng số.
- Giá trị khuyết `.a`-`.z` dùng được trong phiên làm việc nhưng khi lưu hoặc đọc `.dta` sẽ thành `.`.
- Đồ thị vẽ bằng matplotlib; tệp `.gph` chỉ mở lại được trong EconStat.

## Chạy trên máy (local engine)
`local/econstat_local.py` chạy do-file bằng Python trên máy của bạn, trang web chỉ là giao diện: nhanh hơn, không bị giới hạn bộ nhớ của trình duyệt, đọc và lưu thẳng vào một thư mục.

```
pip install numpy scipy pandas matplotlib openpyxl sympy
python econstat_local.py --dir "thư_mục_dữ_liệu"
```
Sau đó bấm **Chạy trên máy** và dán mã truy cập. Chương trình chỉ nghe ở 127.0.0.1 và chỉ nhận yêu cầu có mã từ trang EconStat.

## Phát triển
- Engine: `py/stata/` (thông dịch do-file, quản lý dữ liệu, ước lượng, đồ thị). `py/rdpkg/`: phần tính toán của gói rdrobust/rddensity (GPL-3.0, Calonico, Cattaneo, Farrell, Titiunik; Cattaneo, Jansson, Ma).
- Chạy thử một do-file trên máy: `python3 tests/run_do.py examples/do/5_RDD_Senate.do /tmp/work`
- Kiểm tra với số liệu công bố: `python3 tests/reference.py`. So với log của Stata thật: `python3 tests/compare_log.py` (không tham số: hơn 200 lệnh trong `tests/stata17.do` so với log Stata/MP 17; các khác biệt đã biết ghi ở `tests/stata17_known.txt`) hoặc `python3 tests/compare_log.py file.do file.log [thư mục dữ liệu]`.
- Thêm lệnh mới: khai báo trong `py/stata/helpdb.py` (dùng cho `help` và trang Độ tương thích).
- Sau khi sửa engine hoặc do-file mẫu: `python3 tools_build.py` để tạo lại `py.zip` và `examples/manifest.json`.
- Song ngữ: chữ giao diện nằm trong `i18n.js` (mỗi khóa có bản [vi, en]); thông báo của engine dùng `stata.i18n.tr(vi, en)`.
