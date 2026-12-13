# Bao cao doi chieu MATLAB Web vs GNU Octave

- Octave: 8.4.0
- So tep case: 22; tong tag: 1403; thoi gian: 42 s
- Khop: 1360; lech chua phan loai: 0; Octave khac MATLAB (loai khoi phep so): 14; NEEDS_REVIEW: 18; chi co o Octave: 0; chi co o Web: 11
- Ty le khop tren cac tag duoc so (khop / (khop + lech)): 100.0%

## Theo chu de

| Case | Khop | Lech | Octave diff | NEEDS_REVIEW | Chi Octave | Chi Web | t Octave (s) | t Web (s) |
|---|---|---|---|---|---|---|---|---|
| c01_arith | 75 | 0 | 0 | 2 | 0 | 0 | 0.1 | 1.1 |
| c02_logic | 68 | 0 | 0 | 0 | 0 | 0 | 0.1 | 0.9 |
| c03_index | 62 | 0 | 0 | 2 | 0 | 0 | 0.1 | 1.0 |
| c04_linalg | 64 | 0 | 0 | 0 | 0 | 0 | 0.1 | 1.2 |
| c05_stats | 50 | 0 | 1 | 1 | 0 | 9 | 0.1 | 1.5 |
| c06_int | 75 | 0 | 2 | 2 | 0 | 0 | 0.1 | 1.0 |
| c07_single | 48 | 0 | 0 | 1 | 0 | 0 | 0.1 | 0.9 |
| c08_strings | 75 | 0 | 0 | 6 | 0 | 0 | 0.1 | 0.9 |
| c09_struct | 102 | 0 | 0 | 0 | 0 | 0 | 0.1 | 1.0 |
| c10_numeric | 69 | 0 | 0 | 2 | 0 | 0 | 0.2 | 1.5 |
| c11_control | 58 | 0 | 1 | 1 | 0 | 0 | 0.2 | 0.9 |
| c12_random | 33 | 0 | 0 | 0 | 0 | 0 | 0.1 | 0.9 |
| c13_sorthist | 42 | 0 | 3 | 0 | 0 | 0 | 0.2 | 1.0 |
| c14_regexp | 70 | 0 | 1 | 0 | 0 | 0 | 0.1 | 1.0 |
| c15_linalg2 | 45 | 0 | 0 | 0 | 0 | 0 | 0.1 | 1.1 |
| c16_cellfun | 92 | 0 | 0 | 0 | 0 | 0 | 0.1 | 0.9 |
| c17_strings2 | 71 | 0 | 1 | 0 | 0 | 0 | 0.1 | 0.9 |
| c18_numeric2 | 71 | 0 | 0 | 0 | 0 | 0 | 0.1 | 1.5 |
| c19_opt | 27 | 0 | 0 | 0 | 0 | 0 | 0.1 | 1.2 |
| c20_setops | 65 | 0 | 1 | 0 | 0 | 0 | 0.1 | 1.0 |
| c21_classes | 64 | 0 | 1 | 0 | 0 | 0 | 0.1 | 1.0 |
| c22_funcs | 34 | 0 | 3 | 1 | 0 | 2 | 0.2 | 0.9 |

## Lech chua phan loai

(khong co)

## Tag chi co o mot ben (loi chay)

- `c05_stats:sum_omit` (chi Web): Octave `(khong co)` | Web `double 1x3: 5 5 3`
- `c05_stats:mean_omit` (chi Web): Octave `(khong co)` | Web `double 1x3: 2.5 5 3`
- `c05_stats:mean_omit2` (chi Web): Octave `(khong co)` | Web `double 2x1: 2 4.5`
- `c05_stats:median_omit` (chi Web): Octave `(khong co)` | Web `double 1x3: 2.5 5 3`
- `c05_stats:max_omit` (chi Web): Octave `(khong co)` | Web `double 2x1: 3 5`
- `c05_stats:std_omit_tol` (chi Web): Octave `(khong co)` | Web `double 1x1: 2`
- `c05_stats:var_omit_tol` (chi Web): Octave `(khong co)` | Web `double 1x1: 4`
- `c05_stats:sum_includenan` (chi Web): Octave `(khong co)` | Web `double 1x3: 5 NaN NaN`
- `c05_stats:median_nan` (chi Web): Octave `(khong co)` | Web `double 1x1: NaN`
  - loi Octave, c05_stats/section `omitnan`: `` sum: unrecognized type argument 'omitnan'
  - loi Web, c08_strings/section `charmat`: `` Character matrices are not supported in this simulator; keep text in a cell array.
  - loi Octave, c13_sorthist/section `histcounts`: `Octave:undefined-function` 'histcounts' undefined near line 45, column 20  The 'histcounts' function is not yet implemented in Octave.  Please read <https://www.octave.org/missing.html> to learn how you can contribute missing f
- `c22_funcs:mex_msg` (chi Web): Octave `(khong co)` | Web `char 1x5: msg 3`
- `c22_funcs:lasterr_like` (chi Web): Octave `(khong co)` | Web `logical 1x1: 1`
  - loi Octave, c22_funcs/section `errors`: `Octave:undefined-function` 'MException' undefined near line 60, column 6  The 'MException' function is not yet implemented in Octave.  Please read <https://www.octave.org/missing.html> to learn how you can contribute missing fu

## NEEDS_REVIEW (khong sua)

- `c01_arith:modinf`: mod(5,Inf): Octave NaN, Web 5. Khong doc duoc trang doc mod (404).
  - Octave: `double 1x1: NaN` | Web: `double 1x1: 5`
- `c01_arith:reminf`: rem(5,Inf): Octave NaN, Web 5. Khong doc duoc trang doc rem (404).
  - Octave: `double 1x1: NaN` | Web: `double 1x1: 5`
- `c03_index:dellin`: A([1 5]) = [] tren ma tran: Web 1x7 (theo kinh nghiem MATLAB ra hang), Octave 7x1. Trang doc khong neu.
  - Octave: `double 7x1: 3 4 1 9 6 7 2` | Web: `double 1x7: 3 4 1 9 6 7 2`
- `c03_index:emptygrow_class`: K = []; K(3) = true: lop ket qua (Web logical, Octave double) chua xac minh.
  - Octave: `char 1x6: double` | Web: `char 1x7: logical`
- `c05_stats:sum_int`: sum(int8) mac dinh: Web giu int8 (bao hoa), Octave double. Khong doc duoc doc sum (404); nhieu kha nang MATLAB tra double -> can kiem tra tren MATLAB.
  - Octave: `double 1x1: 200` | Web: `int8 1x1: 127`
- `c06_int:int_sum_cls`: Nhu c05_stats:sum_int.
  - Octave: `char 1x6: double` | Web: `char 1x5: int16`
- `c06_int:int_prod`: prod(int8) mac dinh: Web int8, Octave double. Khong doc duoc doc prod (404).
  - Octave: `double 1x1: 200` | Web: `int8 1x1: 127`
- `c07_single:cmp`: single(0.1) == 0.1: Web 0, Octave 1. Doc MathWorks khong noi ro phep so sanh single/double.
  - Octave: `logical 1x1: 1` | Web: `logical 1x1: 0`
- `c08_strings:sp_empty`: sprintf('%d', []): Web 0x0, Octave 1x0. Khong doc duoc doc sprintf (404).
  - Octave: `char 1x0: ` | Web: `char 0x0: `
- `c08_strings:char_cell`: Gioi han thiet ke cua MATLAB Web: khong ho tro ma tran char nhieu hang.
  - Octave: `char 2x3: ab c d` | Web: `(khong co)`
- `c08_strings:cellstr`: Gioi han thiet ke: ma tran char nhieu hang.
  - Octave: `cell 2x1: ` | Web: `(khong co)`
- `c08_strings:cellstr{1}`: Gioi han thiet ke: ma tran char nhieu hang.
  - Octave: `char 1x2: ab` | Web: `(khong co)`
- `c08_strings:cellstr{2}`: Gioi han thiet ke: ma tran char nhieu hang.
  - Octave: `char 1x2: cd` | Web: `(khong co)`
- `c08_strings:num2str_mat`: Gioi han thiet ke: num2str cua ma tran tra ma tran char.
  - Octave: `char 2x4: 13    24` | Web: `(khong co)`
- `c10_numeric:i1_nearest`: interp1 'nearest' tai diem giua (2.5): Web lay diem trai, Octave diem phai. Khong doc duoc doc interp1 (404).
  - Octave: `double 1x4: 0 1 9 25` | Web: `double 1x4: 0 1 4 25`
- `c10_numeric:i1_spline_ex_tol`: interp1 'spline' ngoai khoang: Web ngoai suy, Octave NaN. Nhieu kha nang MATLAB ngoai suy (Octave khac), nhung khong doc duoc doc (404).
  - Octave: `double 1x1: NaN` | Web: `double 1x1: 0.34086914764591625`
- `c11_control:for_noiter_var`: Bien lap sau for k = 1:0: Octave 1x0, Web giu gia tri cu. Doc for khong noi.
  - Octave: `double 1x2: 1 0` | Web: `double 1x2: 1 1`
- `c22_funcs:func2str`: MATLAB re-prints the anonymous function body; exact spacing not confirmed without MATLAB.
  - Octave: `char 1x15: @(x) x .^ 2 + 1` | Web: `char 1x12: @(x)x.^2 + 1`

## Octave khac MATLAB (loai khoi phep so; xem KNOWN_OCTAVE_DIFFS.md)

- `c05_stats:cov_tol`: cov(x,y) in MATLAB returns the 2x2 covariance matrix (doc cov: "C = cov(A,B) returns the covariance between two random variables A and B" as a 2-by-2 matrix); Octave 8 returns a scalar (Octave 11 follows MATLAB).
  - Octave: `double 1x1: 1.5` | Web: `double 2x2: 2.5 1.5 1.5 1.5`
- `c06_int:idv2`: idivide mac dinh 'fix' trong MATLAB (doc idivide: "The default rounding option is 'fix'."); Octave 11 cho -4.
  - Octave: `int32 1x1: -4` | Web: `int32 1x1: -3`
- `c06_int:bitget`: MATLAB: "b is the same data type as A" (doc bitget); Octave tra logical.
  - Octave: `logical 1x4: 0 1 0 1` | Web: `uint8 1x4: 0 1 0 1`
- `c11_control:try_mexc`: Octave 11 chua co MException ('MException' undefined).
  - Octave: `char 1x25: Octave:undefined-function` | Web: `char 1x5: cf:me`
- `c13_sorthist:uniqs_ic`: Octave 8 returns an empty third output of unique with 'stable'; MATLAB returns ic (Octave 11 does too).
  - Octave: `double 0x0: ` | Web: `double 5x1: 1 2 3 2 1`
- `c13_sorthist:histcounts`: Octave 11 chua co histcounts.
  - Octave: `(khong co)` | Web: `double 1x4: 1 2 1 1`
- `c13_sorthist:histcounts_n`: Octave 11 chua co histcounts.
  - Octave: `(khong co)` | Web: `double 1x2: 3 2`
- `c14_regexp:rx_tok_once`: MATLAB 'once': "the output is a 1-by-m ... cell array" (doc regexp); Octave tra 2x1.
  - Octave: `cell 2x1: ` | Web: `cell 1x2: `
- `c17_strings2:sprintf_dfrac`: MATLAB: a non-integer value with %d is printed with %e (doc sprintf: "If you specify a conversion that does not fit the data ... MATLAB overrides the specified conversion, and uses %e"); Octave prints 1.5.
  - Octave: `char 1x3: 1.5` | Web: `char 1x12: 1.500000e+00`
- `c20_setops:ism_loc`: MATLAB: "Locb contains the lowest index in B for each value in A" (doc ismember); Octave 8 returns the highest.
  - Octave: `double 1x4: 3 0 1 0` | Web: `double 1x4: 2 0 1 0`
- `c21_classes:cast_char`: MATLAB char is UTF-16, so char(256) keeps code 256; Octave char is 8-bit.
  - Octave: `double 1x1: 0` | Web: `double 1x1: 256`
- `c22_funcs:err_idx_id`: MATLAB identifier for an index beyond the array (Octave uses Octave:index-out-of-bounds).
  - Octave: `char 1x26: Octave:index-out-of-bounds` | Web: `char 1x19: MATLAB:badsubscript`
- `c22_funcs:err_undef_id`: MATLAB identifier for an unknown function (Octave: Octave:undefined-function).
  - Octave: `char 1x25: Octave:undefined-function` | Web: `char 1x24: MATLAB:UndefinedFunction`
- `c22_funcs:err_dim_id`: MATLAB identifier for mtimes size mismatch (Octave: Octave:nonconformant-args).
  - Octave: `char 1x25: Octave:nonconformant-args` | Web: `char 1x15: MATLAB:innerdim`

## Vi du examples/*.m

So cac dong in ra co nhan chu va so (fprintf), ghep theo khuon chu (so thay bang #), lay lan in cuoi;
sai so tuong doi 1e-4. Chi ghi lai khac biet, khong sua vi du. Bo qua tep can input, dynare, classdef.

| Vi du | Dong khop | Dong khac | Khuon chi o mot ben | Loi Octave | Loi Web |
|---|---|---|---|---|---|
| aiyagari | 0 | 0 | 4 | error: 'tauchen' undefined near line 11, column 11 | - |
| aiyagari_egm | 0 | 0 | 4 | error: 'rouwenhorst' undefined near line 10, column 11 | - |
| bang_du_lieu | 0 | 0 | 34 | error: 'table' undefined near line 15, column 5 | - |
| chuoi_thoi_gian | 0 | 0 | 19 | error: 'datetime' undefined near line 6, column 8 | - |
| chuoi_va_so_nguyen | 0 | 0 | 8 | error: operator +: nonconformant arguments (op1 is 1x27, op2 is 1x2) | - |
| consumer_ge | 0 | 0 | 7 | error: 'optimoptions' undefined near line 8, column 8 | - |
| dieu_khien_toi_uu | 0 | 0 | 11 | error: 'tf' undefined near line 6, column 5 | - |
| dong_lien_ket | 0 | 0 | 23 | error: 'jcitest' undefined near line 12, column 29 | - |
| gioi_thieu | 4 | 0 | 7 | error: 'thongke' undefined near line 44, column 10 | - |
| hoc_may | 0 | 0 | 3 | error: 'pca' undefined near line 7, column 35 | - |
| huggett_hact | 0 | 0 | 4 | error: 'solve_huggett' undefined near line 29, column 24 | - |
| kiem_dinh | 0 | 0 | 26 | error: 'ttest2' undefined near line 11, column 18 | - |
| lap_trinh_doi_tuong | 2 | 0 | 13 | error: no graphics toolkits are available! | - |
| ramsey_bvp | 0 | 0 | 2 | error: 'bvpinit' undefined near line 14, column 11 | - |
| rbc_klein | 0 | 0 | 5 | error: 'optimoptions' undefined near line 11, column 8 | - |
| solow_ramsey | 1 | 0 | 5 | error: no graphics toolkits are available! | - |
| symbolic_growth | 0 | 0 | 4 | error: 'syms' undefined near line 7, column 1 | - |
| vfi_growth | 0 | 0 | 4 | error: 'tauchen' undefined near line 12, column 14 | - |

