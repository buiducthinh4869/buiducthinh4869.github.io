# EconLab — tính toán số và mô hình kinh tế trên trình duyệt

Môi trường tính toán số **chạy hoàn toàn trong trình duyệt**, dành cho nghiên cứu sinh và học viên làm **mô hình lý thuyết kinh tế** (tăng trưởng, quy hoạch động, DSGE, cân bằng tổng quát, tác nhân không đồng nhất). Đi cùng [EconStat](https://buiducthinh4869.github.io/econstat/).

> **Miễn trừ trách nhiệm.** EconLab là công cụ học tập miễn phí, phi thương mại. Mọi kết quả **chỉ mang tính tham khảo**; người dùng tự chịu trách nhiệm khi đưa kết quả vào nghiên cứu, luận án hay công bố, và nên kiểm tra lại bằng phần mềm chính thức hoặc GNU Octave. Mã viết theo ngôn ngữ của MATLAB®, thương hiệu đã đăng ký của The MathWorks, Inc.; EconLab không liên kết với MathWorks.

> **English.** EconLab is a free, non-commercial numerical computing environment that runs in the browser (NumPy/SciPy via Pyodide) for teaching and learning economic theory models; results are for reference only. Open it in English with `?lang=en`. It can also run code with the Python on your own computer (`local/econlab_local.py`): faster, all your memory, large data files read straight from a folder.

## Tính năng

- **Giao diện quen thuộc:** toolstrip HOME / PLOTS / EDITOR, Current Folder, Editor nhiều thẻ (tô màu cú pháp, section `%%`, thụt lề tự động), Command Window (lịch sử lệnh, Tab gợi ý), Workspace (bảng biến, trình xem biến), Figures (dock thành thẻ hoặc tách cửa sổ nổi, xoay 3D, lưu PNG).
- **Ngôn ngữ:** ma trận, ma trận thưa (`sparse`, `spdiags`, `speye`, `eigs`, `pcg`, `S\b`), mảng struct (`s(i).f`, `[s.f]`, `struct('a',{1,2})`), chỉ số 1-based, `end`, mở rộng ngầm (implicit expansion), tự mở rộng khi gán, xóa bằng `[]`, ngữ nghĩa sao chép giá trị, cell, struct, function handle, hàm ẩn danh, hàm cục bộ trong script, tệp hàm riêng, `nargin`/`nargout`/`varargin`, nhiều output, `try/catch`, `switch`, `global`, `persistent`, `eval`, cú pháp lệnh (`hold on`, `format long`).
- **Hơn 1.000 hàm dựng sẵn**, trong đó có:
  - Tối ưu & phương trình: `fsolve`, `fzero`, `fminsearch`, `fminunc`, `fmincon`, `fminbnd`, `lsqnonlin`, `linprog`, `quadprog`
  - ODE & tích phân: `ode45`, `ode23`, `ode15s` (có `odeset`, `Events`, `deval`), `integral`, `integral2`, `trapz`
  - Đại số tuyến tính: `eig`, `qz`, `ordqz`, `schur`, `chol`, `lu`, `qr`, `svd`, `expm`, `dlyap`, `kron`
  - Nội suy: `interp1` (linear/spline/pchip/makima), `interp2`, `griddedInterpolant`
  - Thống kê: `normcdf`, `norminv`, `mvnrnd`, `histcounts`, `prctile`, …
  - Đồ thị: `plot`, `subplot`, `tiledlayout`, `surf`, `mesh`, `contour(f)`, `quiver`, `bar`, `histogram`, `scatter`, `fplot`, `fimplicit`, `xline`/`yline`, nhãn có ký hiệu TeX (`\alpha`, `k_t`, `\dot{c}`)
  - Tệp: `readmatrix`, `writematrix`, `save`/`load` (.mat chuẩn), `fopen`/`fprintf`
- **7 mô hình mẫu có chú thích tiếng Việt:** làm quen; Solow–Ramsey (sơ đồ pha, đường yên ngựa); VFI tăng trưởng ngẫu nhiên (Tauchen); RBC giải bằng QZ theo Klein (2000); tối ưu hóa & cân bằng tổng quát tĩnh; Aiyagari (1994); Huggett thời gian liên tục theo Achdou–Han–Lasry–Lions–Moll (ma trận thưa).
- Riêng tư: mã và dữ liệu không rời khỏi máy người dùng. Tệp được lưu trong trình duyệt (localStorage); trên Chrome/Edge có thể mở trực tiếp một thư mục trên máy.

## Bản 2.7.0: số ngẫu nhiên, đồ thị, kinh tế lượng, Dynare bậc 3

- **Số ngẫu nhiên**: `randn`, `randi`, `randperm` cho đúng chuỗi số chuẩn sau `rng(seed)` (vd. `rng(0); randn` = 0.5377). Các phân phối khác (gamma, t, Poisson…) vẫn chỉ khớp về mặt thống kê.
- **Đối tượng đồ thị**: đọc và gán bằng dấu chấm (`h.LineWidth = 2`, `ax = gca; ax.Title.String = '…'`, `lgd.Location`, `cb.Label.String`), `get`/`set`/`findobj` đầy đủ hơn. Đồ thị mới: `stackedplot`, `plotmatrix`, `corrplot`, `contour3`, `isosurface`, `ribbon`, `voronoi`, `triplot`, `dendrogram`, `recessionplot`.
- **Kiểu dữ liệu**: `categorical`, `dictionary`, `timetable` (`retime`, `synchronize`, `lag`, `timerange`), `stack`/`unstack`, `rowfun`; `onCleanup`, `evalc`, `memoize`; `parpool`/`parfeval`/`spmd` chạy tuần tự.
- **Kinh tế lượng**: `ssm` (NaN hoặc hàm ánh xạ tham số), `hac`, `fgls`, `regARIMA`, `msVAR` (EM), `bayeslm` (diffuse, conjugate, semiconjugate), `fitlme` (ML/REML), `mle`, `lratiotest`/`lmtest`/`waldtest`, `chowtest`, `cusumtest`, `gctest`, `vratiotest`, `collintest`, `robustfit`, `stepwiselm`.
- **Tối ưu và số học**: problem-based (`optimvar`, `optimproblem`, `eqnproblem`, `solve`), `coneprog`, `fgoalattain`, `fseminf`, `surrogateopt`, `bayesopt`, `pdepe`, `ode15i`, `graph`/`digraph`, `decomposition`, `lsqminnorm`, `pagemtimes`, `tensorprod`.
- **Tài chính và học máy**: Black–Scholes và hệ số nhạy, `Portfolio`/`portopt`, `price2ret`…; `fitctree`, `fitrtree`, `TreeBagger`, `fitcensemble`, `fitrensemble`, `fitcknn`, `fitcsvm`, `fitcnb`, `fitcdiscr`, `fitgmdist`, `linkage`, `cvpartition`, `perfcurve`; `mhsample`, `slicesample`, copula.
- **Dynare**: `stoch_simul(order=3)` (có `pruning` theo Andreasen và cộng sự), `identification`, ước lượng occbin bằng bộ lọc nghịch đảo (`occbin_setup(likelihood_inversion_filter)`).
- **Đã đối chiếu**: bộ so với GNU Octave vẫn khớp 100%; `ssm`, `regARIMA`, `hac`, `msVAR`, `fitlme` so với statsmodels; SVM, cây, k-NN so với scikit-learn; nghiệm bậc 3 so với nghiệm giải tích (Burnside, Brock–Mirman). **Chưa** đối chiếu với MATLAB thật; sai số chuẩn, giá trị mặc định và cách in của các hàm toolbox có thể khác.
- **Chưa có**: Simulink, App Designer, deep learning, GPU thật, `fitrgp`, `fitrsvm`, `factoran`, `tsVAR`, bộ lọc Kalman từng khúc (PKF), ước lượng Dynare bậc 2–3.

## Bản 2.6.0: đổi tên EconLab, chạy trên máy

- Đổi tên từ MATLAB Web thành **EconLab** (địa chỉ mới `/econlab/`; địa chỉ cũ `/matlab-web/` tự chuyển sang, giữ nguyên link chia sẻ). Thư mục ảo đổi thành `/EconLab Drive` (đường dẫn `/MATLAB Drive/...` cũ vẫn đọc được). Tệp, lịch sử và cài đặt của người dùng giữ nguyên.
- **Chạy trên máy** (nút HOME › Chạy trên máy): tải `local/econlab_local.py`, chạy `python econlab_local.py --dir thu_muc_du_lieu`; trang gửi code sang Python trên máy thay vì chạy trong trình duyệt. Nhanh hơn, dùng hết RAM và nhiều lõi (NumPy/SciPy bản gốc), không giới hạn 4 GB, đọc dữ liệu lớn thẳng từ thư mục theo tên (`readtable('du_lieu.csv')`), tệp code ghi ra cũng lưu vào thư mục đó. `input`, `keyboard`, trình gỡ lỗi, Stop (giữ Workspace), `eval`, đồ thị đều chạy như trong trình duyệt. Bộ máy chỉ nghe ở 127.0.0.1, chỉ nhận yêu cầu từ trang EconLab kèm mã truy cập (in ra khi khởi động, lưu ở `~/.econlab_token`, chỉ cần dán một lần), và chỉ đọc/ghi tệp trong thư mục `--dir`. Chrome, Edge, Firefox; Safari chưa hỗ trợ.

## Bản 2.5.0

- Bộ đối chiếu với GNU Octave (`tests/conformance`) mở rộng lên 1.403 tag trong 22 nhóm (thêm đại số tuyến tính, cellfun/arrayfun/struct/containers.Map, chuỗi và sprintf, hàm số học, tối ưu và tích phân, phép toán tập hợp và chỉ số, lớp dữ liệu, hàm và lỗi): khớp 100% trên các tag được so; các chỗ Octave khác MATLAB ghi trong `triage.json`.
- Sửa: arrayfun/cellfun trên ma trận 2 chiều (kết quả bị mất), factor trả số (không còn kiểu sym), optimget, intersect/union/setdiff/setxor trả chỉ số ia/ib và hướng kết quả như MATLAB, ismember(...,'rows'), containers.Map Count kiểu uint64, mã lỗi MATLAB (err.identifier) cho lỗi chỉ số, hàm không có, sai kích thước...
- Hàm mới: hankel, compan, invhilb, pascal, rosser, wilkinson, realpow, maxk, mink, setxor, isstrprop, validatestring.
- Dynare: bộ xử lý macro (@#define, @#for, @#if/@#ifdef/@#elseif/@#else, @#include, @#echo, @#error, @{...}, `dynare f -DN=3`).
- Link chia sẻ gửi kèm mọi tệp mà tệp đang mở dùng tới (lớp, hàm, .mod, .csv).

## Bản tiếng Anh (từ 2.4.0)

- Giao diện, thông báo, trợ giúp hàm (336 mục), hướng dẫn nhanh, phím tắt, giới thiệu và 31 tệp ví dụ (`examples/en/`) đều có bản tiếng Anh. Ngôn ngữ chọn theo `?lang=en|vi`, lựa chọn đã lưu, hoặc ngôn ngữ trình duyệt; nút **EN/VI** ở góc trên bên phải để chuyển.
- Thương hiệu: biểu tượng trang (favicon) mới, trung tính, không dùng màu hay hình của MathWorks; ghi rõ dự án không liên kết và không được MathWorks bảo trợ, MATLAB® là thương hiệu đã đăng ký của The MathWorks, Inc.; trang phi thương mại, chỉ phục vụ giảng dạy và học tập.

## Excel, Stata, gỡ lỗi nâng cao, mảng đối tượng, GMM (từ 2.3.0)

- **Excel (.xlsx) và Stata (.dta)**: readtable/readmatrix/readcell/writetable/writematrix/writecell với `'Sheet'`, `'Range'`; xlsread, xlswrite, sheetnames. Tải lên, mở từ .zip và Current Folder giữ nguyên tệp nhị phân.
- **Gỡ lỗi**: breakpoint có điều kiện (nhấp phải lề trái hoặc `dbstop in f at 12 if k == 10`), `dbstop if error`, Function Call Stack (dbup/dbdown), `dbstack`.
- **Mảng đối tượng** (`[o1 o2]`, `A(k).Prop = v`, `[A.Prop]`, `TenLop.empty`), `enumeration` trả về mảng, `isenum`.
- **Dynare `method_of_moments`** (GMM với mô men lý thuyết, hai bước, kiểm định J).
- **Gợi ý tên trường**: `s.` rồi Tab trong Editor và Command Window.
- **Tải cả thư mục về (.zip)** và **chạy offline** sau lần tải đầu (service worker lưu Pyodide và thư viện).

## Occbin, bộ công cụ HA, Live View, chia sẻ và tăng tốc (từ 2.2.0)

- **Nhanh hơn**: các phép toán trên số vô hướng và chỉ số đơn giản đi đường tắt, bỏ qua chuỗi kiểm tra kiểu (vòng lặp vô hướng nhanh hơn khoảng 2–3 lần). **`profile on` / `profile viewer`**: thời gian theo dòng và theo hàm.
- **Dynare occbin**: phương trình có nhãn `[name=..., bind=...]` / `relax`, khối `occbin_constraints`, `shocks(surprise)`, `occbin_setup`, `occbin_solver`, `occbin_graph`, `occbin_write_regimes` (tuyến tính từng khúc, Guerrieri–Iacoviello). **Sai số đo lường** trong ước lượng, `model_diagnostics`, tùy chọn `irf_shocks`.
- **Bộ công cụ HA** (hàm bổ sung): `tauchen`, `rouwenhorst`, `markov_stationary`, `young_transition` (ma trận chuyển thưa theo Young 2010), `markov_simulate`; ví dụ `aiyagari_egm.m` (EGM + phân phối dừng + Gini).
- **Ngôn ngữ**: khối `arguments` (kích thước, lớp, `mustBe*`, mặc định, tên-giá trị), **hàm lồng nhau** dùng chung biến với hàm cha (kể cả handle trả ra ngoài), kiểu **`single`**, lớp **`enumeration`**, `cd` thật (thư mục hiện tại được tìm trước).
- **Giao diện**: **Live View** (chạy script, hiện chú thích, kết quả, đồ thị và công thức LaTeX `$...$` xen kẽ code), **Command History**, sửa trực tiếp ô số trong Variables, **giao diện tối**.
- **Nhập và chia sẻ**: **Chia sẻ link** (code nén trong đường link, không qua máy chủ), **Mở từ GitHub** (kho công khai), **Mở tệp .zip** (gói nhân rộng kết quả).

## Chạy tương tác, trình gỡ lỗi, kiểu string và số nguyên, Control System (từ 2.1.0)

- **Kênh đồng bộ** (`sw.js`, service worker): cho phép `input`, `keyboard`, `pause(t)` thật và `pause` chờ Enter; nút **Stop** dừng ở vòng lặp hoặc lời gọi hàm kế tiếp mà **không xóa Workspace** (nếu bộ máy kẹt quá 4 giây mới khởi động lại).
- **Trình gỡ lỗi**: bấm lề trái editor để đặt breakpoint (chấm đỏ); khi dừng, editor tô xanh dòng hiện tại, dấu nhắc thành `K>>` (xem/sửa biến của hàm đang dừng), nút Continue/Step/Step In/Step Out/Quit (F5, F10, F11, Shift+F11, Shift+F5); lệnh `dbstop in f at N`, `dbclear all`, `dbstatus`, `dbcont`, `dbstep`, `dbquit`. Mã chỉ chạy chế độ gỡ lỗi khi có breakpoint.
- **Kiểu `string`** (nháy kép), **số nguyên** `int8`…`uint64` (làm tròn, bão hòa, không trộn lớp), **`[s.f] = deal(...)`**, `[c{:}] = deal(...)`.
- **Control System**: `tf`, `zpk`, `ss`, đại số hệ, `feedback`, `step`, `impulse`, `lsim`, `initial`, `bode`, `nyquist`, `margin`, `rlocus`, `damp`, `stepinfo`, `c2d`, `d2c`, `lqr`, `dlqr`, `care`, `dare`, `place`, `acker`, `ctrb`, `obsv`.
- **Curve Fitting**: `fit`, `fittype`, `confint`, `predint`, `coeffvalues`, `plot(f, x, y)`.
- Thêm: `dde23`, `laplace`/`ilaplace`/`fourier`/`ztrans`/`laplacian`, `xcorr`, `periodogram`, `pwelch`, `crosscorr`, `conv2`, `filter2`, `besselj`…, `legendre`, `dec2bin`…, `rat`, `strtok`, `mat2cell`, `textscan`, `dir`, `copyfile`, `movefile`, `delete`, `animatedline`/`addpoints`, `polarplot`, `bar3`, `boxchart`, `swarmchart`, `bubblechart`, `imshow`, `fsurf`, `findgroups`, `splitapply`, `histcounts2`, `mustBe*`, `eomday`, `calendar`.
- Ví dụ mới: `go_loi.m`, `chuoi_va_so_nguyen.m`, `dieu_khien_toi_uu.m`.

## Lập trình hướng đối tượng, chính sách tối ưu, kinh tế lượng và học máy (từ 2.0.0)

- **classdef**: lớp giá trị và lớp `handle`; `properties` (giá trị mặc định, `Dependent` với `get.`/`set.`, `Constant`), `methods` (thường, `Static`), hàm tạo, kế thừa (`< LopCha`, `obj@LopCha(...)`, `phuongThuc@LopCha(obj)`), nạp chồng toán tử (`plus`, `mtimes`, `eq`, `disp`...), gọi phương thức kiểu `obj.f(x)` hoặc `f(obj, x)`; `isa`, `properties`, `methods`, `isprop`, `ismethod`; `inputParser`. Chưa có: mảng đối tượng, `events`, `enumeration`, kiểm soát truy cập.
- **Dynare-mini**: `planner_objective` + `ramsey_model`/`ramsey_policy` (tự lập Lagrangian, nhân tử `MULT_i`), `discretionary_policy` (mô hình tuyến tính, tổn thất bậc hai), `osr` (`optim_weights`, `osr_params`, `osr_params_bounds`), `stoch_simul(conditional_variance_decomposition=[...], forecast=H)`.
- **Kinh tế lượng**: `gjr`, `egarch`; `jcitest` (Johansen, mô hình H2/H1*/H1/H*), `egcitest`, `vecm` (estimate, summarize, forecast, simulate); `bkfilter`, `cffilter`, `hfilter`; `dtmc` (asymptotics, simulate, redistribute, isergodic, isreducible, mcmix). Giá trị tới hạn đồng liên kết lấy từ Monte Carlo với seed cố định.
- **Học máy và dữ liệu**: `pca`, `kmeans`, `gscatter`, `lasso` (CV), `ridge`, `mvregress`, `fillmissing`, `smoothdata`, `perms`, `randsample`, `datasample`, `ecdf`, `mvncdf`, `issorted`, `jsonencode`/`jsondecode`, `readcell`/`writecell`, `timeit`, `yyaxis`.
- Kiểm định `ttest`, `ztest`, `vartest`, `jbtest`, `lillietest` chạy theo từng cột khi đầu vào là ma trận; `lbqtest` nhận véc-tơ `Lags`.
- Ví dụ mới: `lap_trinh_doi_tuong.m` (+ `MoHinhSolow.m`), `chinh_sach_toi_uu.m` (+ `nk_ramsey.mod`, `nk_discretion.mod`), `dong_lien_ket.m`, `hoc_may.m`.

## Kiểm định, GARCH, bộ làm trơn Kalman và publish (từ 1.9.0)

- Kiểm định thống kê: `ttest`, `ttest2` (Welch), `ztest`, `vartest`, `vartest2`, `signrank`, `ranksum`, `anova1`, `kruskalwallis`, `kstest`, `kstest2`, `jbtest`, `lillietest`, `chi2gof`, `crosstab`, `grpstats`; `[rho, pval] = corr(x, y, 'Type', ...)`.
- Hồi quy phi tuyến và bootstrap: `nlinfit`, `nlparci`, `fitnlm` (+ `predict`), `bootstrp`, `bootci` (BCa, percentile, normal), `jackknife`. Đồ thị: `boxplot`, `qqplot`, `normplot`, `histfit`.
- Chuỗi thời gian: `adftest`, `pptest` (giá trị p và giá trị tới hạn Dickey–Fuller bằng Monte Carlo 20.000 lần, seed cố định, nên có thể lệch chút so với bảng của MATLAB), `kpsstest` (bảng KPSS), `lbqtest`, `archtest`; mô hình `garch(P,Q)` với `estimate`, `summarize`, `infer`, `forecast`, `simulate`.
- Dynare-mini: `calib_smoother(datafile=...)` và sau `estimation` có `oo_.SmoothedVariables`, `oo_.SmoothedShocks` (bộ làm trơn RTS); `shock_decomposition` vẽ biểu đồ cột chồng, `oo_.shock_decomposition` (biến × (cú sốc + giá trị ban đầu + biến làm trơn) × thời gian).
- `publish('script.m')`: chạy từng section `%%`, xuất `html/script.html` (mục lục, chú thích có định dạng `*đậm*`, `|code|`, danh sách, code, kết quả, hình).
- Ví dụ mới: `kiem_dinh.m`.
- Giới hạn: `garch` chưa hỗ trợ cố định một phần tham số khi `estimate`; `bootci` chỉ có kiểu `bca`, `percentile`, `normal`; với `prefilter=1` biến làm trơn trả về dạng đã trừ trung bình.

## Dynare bậc 2 và thêm toolbox (từ 1.8.0)

- **Dynare-mini `stoch_simul(order=2)`**: lời giải bậc hai (Schmitt-Grohé–Uribe) với đạo hàm bậc hai chính xác; `oo_.dr.ghx/ghu/ghxx/ghxu/ghuu/ghs2`; bảng hàm chính sách có các số hạng bậc hai; trung bình hiệu chỉnh rủi ro (`oo_.mean`, theo xấp xỉ có pruning); IRF tổng quát (`replic`); mô phỏng bậc hai, tùy chọn `pruning`. Ví dụ: `examples/rbc_bac2.mod`.
- **Tối ưu toàn cục**: `ga` (tiến hóa vi phân của SciPy, cùng giao diện), `particleswarm`, `patternsearch`, `simulannealbnd`, `MultiStart`/`GlobalSearch` + `createOptimProblem` + `run`.
- **Tối ưu khác**: `intlinprog`, `lsqlin`, `lsqnonneg`, `fminimax`; sửa lỗi `quadprog`.
- **Bài toán biên**: `bvp4c`, `bvp5c`, `bvpinit`, `deval`. Ví dụ: `examples/ramsey_bvp.m` (đường yên ngựa Ramsey thời gian liên tục).
- **Nội suy**: `interpn`, `interp3`, `scatteredInterpolant`, `makima`, dạng pp (`spline`/`pchip` không có điểm hỏi, `ppval`, `mkpp`, `unmkpp`).
- **Khác**: `fft`, `ifft`, `fft2`, `ifft2`, `filtfilt`, `containers.Map`, `parfor` (chạy tuần tự).

## Chuỗi thời gian và ước lượng Bayes (từ 1.7.0)

- **Ngày tháng**: `datetime` (từ số, chuỗi, `InputFormat`, `ConvertFrom` datenum/excel/posixtime), `duration` (`days`, `hours`, …), lịch (`calmonths`, `calquarters`, `calyears`, giữ đúng cuối tháng), dãy `t1:calquarters(1):t2`, so sánh, `year`/`month`/`day`/`quarter`/`weekday`, `dateshift`, `between`, cột ngày trong `table`, `readtable` tự nhận cột ngày, `plot(t, y)` với trục thời gian.
- **Mô hình chuỗi thời gian**: `lagmatrix`; `varm` + `estimate` (ML), `summarize`, `irf` (trực giao hóa hoặc tổng quát), `forecast` (kèm MSE), `simulate`, `infer`; `arima(p,d,q)` + `estimate` (MLE chính xác bằng bộ lọc Kalman), `summarize`, `forecast` (kèm MSE, tự tích phân khi d > 0), `simulate`, `irf`. Ví dụ: `examples/chuoi_thoi_gian.m`.
- **Dynare-mini: ước lượng Bayes**: `varobs`, `estimated_params` (tham số và độ lệch chuẩn cú sốc; tiên nghiệm beta, gamma, normal, uniform, inv_gamma, inv_gamma2), `estimation(datafile=...)`: hàm hợp lý Kalman (khởi tạo phân phối dừng, chuyển sang bộ lọc dừng khi hội tụ, chấp nhận dữ liệu thiếu), mode hậu nghiệm, độ lệch chuẩn từ Hessian, mật độ dữ liệu Laplace, Metropolis–Hastings, trung bình hậu nghiệm, khoảng HPD, trung bình điều hòa hiệu chỉnh (Geweke), đồ thị tiên nghiệm/hậu nghiệm. Ví dụ: `examples/uoc_luong_bayes.m`. Chưa có sai số đo lường, ước lượng tương quan cú sốc, `order=2`.

## Bảng dữ liệu và perfect foresight (từ 1.6.0)

- **`table`**: `table` (tên cột lấy từ tên biến), `array2table`, `cell2table`, `struct2table`, `table2array`/`table2cell`/`table2struct`, `readtable`/`writetable` (CSV/TXT), truy cập `T.x`, `T(hàng, cột)` (số, logic, tên, `:`), `T{hàng, cột}`, gán và xóa hàng/cột, `T.Properties.VariableNames`, ghép `[T1; T2]`, `head`, `tail`, `sortrows`, `summary`, `groupsummary`, `varfun`, `addvars`, `removevars`, `renamevars`, `rmmissing`, `innerjoin`, `outerjoin`, `join`. Trình xem biến hiển thị tên cột. Ví dụ: `examples/bang_du_lieu.m`.
- **`fitlm`/`fitglm` với table và công thức Wilkinson**: `fitlm(T, 'y ~ x1*x2 + x3^2 + nhom - 1')`; biến chữ tự tạo biến giả (nhóm đầu theo thứ tự chữ cái là nhóm gốc), `predict(mdl, T_moi)`.
- **Dynare-mini: mô phỏng perfect foresight**: `initval`/`endval` + `steady`, cú sốc định trước (`var e; periods 1:4; values 0.1;`), cú sốc vĩnh viễn qua `endval`, `histval`, lead của biến ngoại sinh `a(+1)`, `perfect_foresight_setup(periods=T)` + `perfect_foresight_solver` (hoặc `simul(periods=T)`), `rplot`. Giải bằng Newton trên hệ xếp chồng với Jacobian thưa; kết quả `oo_.endo_simul`, `oo_.exo_simul`. Ví dụ: `examples/ramsey_pf.mod`.

## Dynare-mini (từ 1.5.0)

Chạy tệp `.mod` theo cú pháp Dynare: mở tệp và bấm Run, hoặc gõ `dynare ten_mo_hinh`. Ví dụ: `examples/rbc_dynare.mod`, `examples/nk_dynare.mod`.

- Khai báo `var`, `varexo`, `parameters`; gán tham số (kể cả theo tham số khác); khối `model;` và `model(linear);` với biến cục bộ `#`, nhãn phương trình, lead/lag bất kỳ (tự thêm biến phụ như Dynare), cú sốc có độ trễ.
- `initval` (trạng thái dừng giải số bằng Newton) hoặc `steady_state_model` (công thức đóng, có kiểm tra phần dư); `shocks` với `stderr`, phương sai, hiệp phương sai, `corr`.
- Lệnh `steady`, `check` (trị riêng, điều kiện Blanchard–Kahn), `stoch_simul(order=1, irf, periods, drop, ar, nograph, noprint, nomoments, nocorr)` kèm danh sách biến: bảng hàm chính sách, mô men lý thuyết, phân rã phương sai, tương quan, tự tương quan, IRF theo cú sốc trực giao hóa (Cholesky), mô phỏng.
- Kết quả trong `oo_` (`steady_state`, `dr.ghx`, `dr.ghu`, `dr.eigval`, `irfs`, `var`, `endo_simul`), `M_`, `options_`.
- Khác Dynare: chỉ xấp xỉ bậc 1; `oo_.dr.ghx` là ma trận n×n theo thứ tự khai báo (Dynare dùng thứ tự DR và chỉ các biến trạng thái); chưa có `estimation`, `perfect_foresight`, `order=2`, `histval`. Đạo hàm lấy chính xác bằng SymPy, nghiệm bằng QZ (Klein 2000).

## Symbolic Math, thống kê và Code Analyzer (từ 1.4.0)

- **Symbolic Math** (SymPy, tải tự động khi code có `syms`/`sym`): `syms` (kể cả `real`, `positive`, `y(t)`), phép toán và so sánh trên biểu thức, `diff`, `int`, `solve`, `vpasolve`, `dsolve`, `jacobian`, `hessian`, `gradient`, `taylor`, `limit`, `symsum`, `subs`, `simplify`, `expand`, `factor`, `collect`, `numden`, `coeffs`, `sym2poly`, `poly2sym`, `vpa`, `double`, `matlabFunction`, `latex`, `pretty`, `isAlways`, `det`/`inv`/`eig` trên ma trận biểu tượng. Ví dụ: `examples/symbolic_growth.m`.
- **Thống kê và kinh tế lượng**: `fitlm`, `predict`, `coefCI`, `regress`, `lscov`, `glmfit`/`glmval`/`fitglm` (logit, probit, Poisson), `makedist`/`fitdist`/`pdf`/`cdf`/`icdf`/`random`, thêm nhiều phân phối và hàm sinh số ngẫu nhiên (`exprnd`, `gamrnd`, `betarnd`, `lognrnd`, `binornd`, `poissrnd`, `trnd`, `chi2rnd`, `mvnrnd`…), `skewness`, `kurtosis`, `zscore`, `normalize`, `iqr`, `mad`, `range`, `movmean`/`movsum`/`movmedian`/`movstd`, `detrend`, `autocorr`, `parcorr`, `hpfilter`, `ksdensity`, `tabulate`. Chưa hỗ trợ `table`.
- **Code Analyzer**: gạch chân đỏ lỗi cú pháp và cam các cảnh báo thường gặp (biến gán mà không dùng, giá trị trả về chưa gán, tham số không dùng, mảng tăng kích thước trong vòng lặp, thiếu `;` trong hàm, biến trùng tên hàm). Ô màu ở góc trên Editor đếm số vấn đề; bấm vào để nhảy tới vấn đề kế tiếp.

## Trình soạn thảo (từ 1.3.0)

- Tô màu cú pháp: từ khóa xanh dương, chú thích xanh lá (tiêu đề `%%` in đậm, khối `%{ … %}`), chuỗi tím, chuỗi chưa đóng nâu đỏ, đối số dạng lệnh (`hold on`, `format long`) tím; phân biệt `'` chuyển vị với `'` mở chuỗi.
- Gợi ý hoàn thành (tự hiện khi gõ từ 2 ký tự, hoặc Tab / Ctrl+Space): biến trong Workspace, hàm trong các tệp của bạn, từ khóa và hàm dựng sẵn, kèm cú pháp và mô tả. ↑/↓ để chọn, Enter/Tab để chèn, Esc để đóng. Có trong cả Editor lẫn Command Window.
- Gợi ý tham số: khi gõ trong `fsolve(…`, ô gợi ý hiện cú pháp và in đậm tham số đang nhập; với hàm của bạn, lấy từ dòng `function` và dòng chú thích H1.

## Thư mục code và path (từ 1.2.0)

- **HOME → Tải thư mục lên…**: tải cả một thư mục (vd. CompEcon, code từ File Exchange), giữ nguyên thư mục con. Current Folder hiện dạng cây; chuột phải vào thư mục để `addpath`/`rmpath`.
- Hỗ trợ `addpath` (kể cả `'-end'`), `rmpath`, `genpath`, `path`, `restoredefaultpath`, `which`, `exist(...,'dir')`, `isfolder`. Hàm nằm trong thư mục chưa có trên path sẽ báo lỗi như MATLAB, kèm gợi ý `addpath`.
- Tệp dữ liệu trong thư mục con đọc bằng đường dẫn tương đối: `readmatrix('data/x.csv')`.
- Chưa hỗ trợ: thư mục package `+pkg`, lớp `@class`, thư mục `private`.

## Kiến trúc

```
Mã .m       ──►  js/transpiler.js  ──►  Python  ──►  py/mlrt*.py (ngữ nghĩa ngôn ngữ)
                  lexer · parser · codegen           trên NumPy / SciPy (Pyodide, WebAssembly, Web Worker)
                                                                  │
                         js/app.js (giao diện)  ◄── output, Workspace, figure JSON ──┘
                         js/figures.js (Plotly)
```

Phần cú pháp và ngữ nghĩa do dự án tự viết. Mọi thuật toán số được giao cho các thư viện đã được kiểm chứng: MINPACK (`fsolve`), LAPACK (đại số tuyến tính, QZ), Dormand–Prince (`ode45`), Brent (`fzero`), Nelder–Mead với simplex khởi đầu như MATLAB (`fminsearch`), SLSQP (`fmincon`), QUADPACK (`integral`).

| Thư mục | Nội dung |
|---|---|
| `index.html`, `css/`, `js/app.js` | Giao diện |
| `js/transpiler.js` | Bộ dịch .m → Python (chạy được cả trong Node) |
| `js/worker.js` | Web Worker tải Pyodide + NumPy + SciPy và chạy mã |
| `js/figures.js` | Vẽ figure bằng Plotly |
| `js/helpdata.js` | Trợ giúp tiếng Việt cho các hàm (`help fsolve`) |
| `py/mlrt.py`, `py/mlrt_lib.py`, `py/mlrt_plot.py`, `py/mlrt_ext.py` | Runtime: kiểu dữ liệu, chỉ số, hiển thị, thư viện hàm, đồ thị; mảng struct và ma trận thưa |
| `examples/` | Mô hình mẫu |
| `tests/` | Bộ kiểm thử (chạy bằng CPython + Node) |

## Khác biệt đã biết so với phần mềm thương mại

- `rand`, `randn`, `randi`, `randperm` cho chuỗi số chuẩn sau `rng(seed)`; `gamrnd`, `trnd`, `poissrnd`… chỉ khớp về mặt thống kê.
- Ma trận thưa: các hàm chưa hỗ trợ trực tiếp dạng thưa sẽ tự chuyển sang ma trận đầy đủ (chỉ khi ma trận không quá lớn); `sum`/`max` của ma trận thưa trả về kết quả hợp lệ nhưng có thể khác MATLAB về việc giữ dạng thưa.
- Chưa hỗ trợ: mảng đối tượng, ma trận ký tự nhiều hàng, `events`/`enumeration`, Simulink, App Designer, Live Editor. Hàm thống kê trên số nguyên trả về double trừ nhóm sum/min/max/sort/abs/mod/round. Symbolic Math và Dynare chỉ có phần con (xem các mục ở trên).
- `fminsearch` với `'Display','iter'` chưa in bảng từng vòng lặp.
- Vòng lặp vô hướng chậm hơn phần mềm có JIT: hãy vector hóa (xem `examples/vfi_growth.m`).
- Nút **Stop** khởi động lại bộ máy, nên Workspace bị xóa.
- `fsolve`/`fmincon` dùng thuật toán của SciPy nên số vòng lặp và chữ số cuối có thể khác phần mềm thương mại.

## Kiểm thử

Cần Node.js và Python 3 có NumPy/SciPy:

```bash
python3 tests/runm.py tests/semantics.m     # ~250 assert về ngữ nghĩa: phải in ALL SEMANTICS TESTS PASSED
python3 tests/runm.py tests/regressions.m   # các lỗi từng phát hiện: phải in R2 OK
python3 tests/runm.py tests/structarrays.m  # mảng struct: STRUCT ARRAYS OK
python3 tests/runm.py tests/sparse.m        # ma trận thưa: SPARSE OK
python3 tests/runm.py tests/htests.m        # kiểm định, GARCH: HTESTS OK
python3 tests/smoother_test.py               # bộ làm trơn Kalman, shock_decomposition: SMOOTHER OK
python3 tests/oop_test.py                    # classdef: OOP OK
python3 tests/policy_test.py                 # Ramsey, discretion, osr: POLICY OK
python3 tests/runm.py tests/econ2.m          # đồng liên kết, EGARCH/GJR, dtmc, bộ lọc: ECON2 OK
python3 tests/runm.py tests/data2.m          # học máy, dữ liệu, inputParser: DATA2 OK
python3 tests/debug_test.py                  # gỡ lỗi, input, Stop: DEBUG OK
python3 tests/runm.py tests/strings.m        # kiểu string: STRINGS OK (ints.m, cslist.m, control.m, tb3.m, symtr.m tương tự)
python3 tests/excel_test.py                  # Excel và Stata: EXCEL OK (debug2_test, objarr_test, mom_test tương tự)
python3 tests/occbin_test.py                 # ZLB: nghiệm từng khúc thỏa đúng mô hình phi tuyến: OCCBIN OK
python3 tests/measerr_test.py                # sai số đo lường: MEASERR LL OK
python3 tests/profile_test.py                # profiler: PROFILE OK (enum_test.py, cwd_test.py tương tự)
python3 tests/runm.py tests/ha.m             # bộ công cụ HA: HA OK (single.m, argsblk.m, nested.m tương tự)
python3 tests/runm.py tests/upgrade27.m      # bản 2.7: UPGRADE27 OK
python3 tests/dyn3_test.py                   # Dynare bậc 3, identification, occbin: DYN3 OK
python3 tests/runm.py examples/rbc_klein.m  # chạy một ví dụ
python3 tests/runm.py file.m --py           # xem mã Python được sinh ra
```

## Chạy cục bộ

Đây là trang tĩnh, nên chỉ cần một web server bất kỳ: `python3 -m http.server`, rồi mở `http://localhost:8000`. Lần đầu trình duyệt tải khoảng 30 MB (Pyodide, NumPy, SciPy) từ jsDelivr; sau đó được cache.
