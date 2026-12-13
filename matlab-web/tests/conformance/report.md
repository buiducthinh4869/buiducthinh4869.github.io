# Bao cao doi chieu MATLAB Web vs GNU Octave

- Octave: 11.3.0
- So tep case: 14; tong tag: 925; thoi gian: 65 s
- Khop: 901; lech chua phan loai: 0; Octave khac MATLAB (loai khoi phep so): 6; NEEDS_REVIEW: 18; chi co o Octave: 0; chi co o Web: 0
- Ty le khop tren cac tag duoc so (khop / (khop + lech)): 100.0%

## Theo chu de

| Case | Khop | Lech | Octave diff | NEEDS_REVIEW | Chi Octave | Chi Web | t Octave (s) | t Web (s) |
|---|---|---|---|---|---|---|---|---|
| c01_arith | 75 | 0 | 0 | 2 | 0 | 0 | 1.4 | 5.1 |
| c02_logic | 68 | 0 | 0 | 0 | 0 | 0 | 1.4 | 4.2 |
| c03_index | 62 | 0 | 0 | 2 | 0 | 0 | 1.4 | 4.3 |
| c04_linalg | 64 | 0 | 0 | 0 | 0 | 0 | 1.4 | 5.2 |
| c05_stats | 60 | 0 | 0 | 1 | 0 | 0 | 1.8 | 6.5 |
| c06_int | 75 | 0 | 2 | 2 | 0 | 0 | 1.7 | 4.0 |
| c07_single | 48 | 0 | 0 | 1 | 0 | 0 | 1.2 | 3.6 |
| c08_strings | 75 | 0 | 0 | 6 | 0 | 0 | 1.1 | 3.6 |
| c09_struct | 102 | 0 | 0 | 0 | 0 | 0 | 1.3 | 4.0 |
| c10_numeric | 69 | 0 | 0 | 2 | 0 | 0 | 2.2 | 6.6 |
| c11_control | 57 | 0 | 1 | 2 | 0 | 0 | 3.6 | 4.1 |
| c12_random | 33 | 0 | 0 | 0 | 0 | 0 | 1.5 | 3.5 |
| c13_sorthist | 43 | 0 | 2 | 0 | 0 | 0 | 2.8 | 3.4 |
| c14_regexp | 70 | 0 | 1 | 0 | 0 | 0 | 1.2 | 3.3 |

## Lech chua phan loai

(khong co)

## Tag chi co o mot ben (loi chay)

  - loi Web, c08_strings/section `charmat`: `` Character matrices are not supported in this simulator; keep text in a cell array.
  - loi Octave, c13_sorthist/section `histcounts`: `Octave:undefined-function` 'histcounts' undefined near line 45, column 20  The ‘histcounts’ function is not yet implemented in Octave.  Please read <https://www.octave.org/missing.html> to learn how you can contribute missing f
(khong co)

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
- `c11_control:for_e03`: for k = zeros(0,3): Octave lap 3 lan, Web 0 lan. Doc for chi noi 'toi da n lan, n = so cot'.
  - Octave: `double 1x1: 3` | Web: `double 1x1: 0`
- `c11_control:for_noiter_var`: Bien lap sau for k = 1:0: Octave 1x0, Web giu gia tri cu. Doc for khong noi.
  - Octave: `double 1x2: 1 0` | Web: `double 1x2: 1 1`

## Octave khac MATLAB (loai khoi phep so; xem KNOWN_OCTAVE_DIFFS.md)

- `c06_int:idv2`: idivide mac dinh 'fix' trong MATLAB (doc idivide: "The default rounding option is 'fix'."); Octave 11 cho -4.
  - Octave: `int32 1x1: -4` | Web: `int32 1x1: -3`
- `c06_int:bitget`: MATLAB: "b is the same data type as A" (doc bitget); Octave tra logical.
  - Octave: `logical 1x4: 0 1 0 1` | Web: `uint8 1x4: 0 1 0 1`
- `c11_control:try_mexc`: Octave 11 chua co MException ('MException' undefined).
  - Octave: `char 1x25: Octave:undefined-function` | Web: `char 1x5: cf:me`
- `c13_sorthist:histcounts`: Octave 11 chua co histcounts.
  - Octave: `(khong co)` | Web: `double 1x4: 1 2 1 1`
- `c13_sorthist:histcounts_n`: Octave 11 chua co histcounts.
  - Octave: `(khong co)` | Web: `double 1x2: 3 2`
- `c14_regexp:rx_tok_once`: MATLAB 'once': "the output is a 1-by-m ... cell array" (doc regexp); Octave tra 2x1.
  - Octave: `cell 2x1: ` | Web: `cell 1x2: `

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
| lap_trinh_doi_tuong | 6 | 0 | 2 | - | - |
| ramsey_bvp | 0 | 0 | 2 | error: 'bvpinit' undefined near line 14, column 11 | - |
| rbc_klein | 0 | 0 | 5 | error: 'optimoptions' undefined near line 11, column 8 | - |
| solow_ramsey | 2 | 0 | 3 | error: 'optimoptions' undefined near line 48, column 8 | - |
| symbolic_growth | 0 | 0 | 4 | error: 'syms' undefined near line 7, column 1 | - |
| vfi_growth | 0 | 0 | 4 | error: 'tauchen' undefined near line 12, column 14 | - |

