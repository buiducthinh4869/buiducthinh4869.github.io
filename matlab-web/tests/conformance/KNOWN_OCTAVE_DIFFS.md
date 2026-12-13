# Khác biệt đã biết giữa GNU Octave và MATLAB

Chuẩn đúng là MATLAB. Octave (bản 11.3.0) chỉ là nguồn tham chiếu thay thế. Các mục dưới đây
**không đưa vào phép so**: hoặc không viết ca thử, hoặc tag được đánh dấu `octave_diff` trong
`triage.json` (runner bỏ khỏi phép so và liệt kê riêng trong `report.md`).

## 1. Không viết ca thử (Octave và MATLAB khác nhau về thiết kế)

| Chủ đề | Lý do |
|---|---|
| Chuỗi nháy kép `"..."`, lớp `string` | Octave coi `"..."` là char và chưa có lớp `string`. |
| `classdef` nâng cao, `enumeration`, khối `arguments` | Octave hỗ trợ một phần hoặc chưa hỗ trợ. |
| Nội dung thông báo lỗi, identifier của lỗi dựng sẵn | Octave dùng `Octave:*` (vd `Octave:index-out-of-bounds`), MATLAB dùng `MATLAB:*`. Ca thử chỉ so identifier của lỗi do người dùng tự ném (`error('cf:one', ...)`). |
| Định dạng hiển thị khi không có dấu chấm phẩy | Khác nhau về khoảng trắng, tiêu đề. Ca thử chỉ dùng `emit`. |
| `containers.Map` | Octave khác về lớp và hành vi khóa. |
| `table`, `datetime`, `duration` | Octave chưa có. |
| Giá trị `rand`/`randn`/`randi` | Hai bên sinh số khác nhau. Chỉ so kích thước, lớp, tính chất (cùng `rng` cho cùng dãy trong cùng môi trường). |
| `mldivide` cho hệ thiếu hạng/thiếu phương trình (underdetermined) | MATLAB trả nghiệm cơ sở (QR có hoán vị cột), Octave trả nghiệm chuẩn nhỏ nhất. Ca thử chỉ so hệ thừa phương trình hạng đủ (nghiệm duy nhất). |
| `eig`, `qr`, `svd`, `null`, `orth` | Dấu và thứ tự véc-tơ riêng/kỳ dị không duy nhất. Ca thử so trị riêng đã sắp xếp, `A*V - V*D ≈ 0`, `A ≈ Q*R`, trị suy biến, và tính chất của `null`/`orth`. |

## 2. Tag lệch do Octave khác MATLAB (`octave_diff` trong triage.json)

| Tag | Octave 11.3.0 | MATLAB (MATLAB Web cho giống) | Nguồn |
|---|---|---|---|
| `c06_int:idv2` `idivide(int32(-7), int32(2))` | `-4` | `-3` (mặc định `'fix'`) | https://www.mathworks.com/help/matlab/ref/idivide.html: "The default rounding option is 'fix'." |
| `c06_int:bitget` `bitget(uint8(10), 1:4)` | lớp `logical` | lớp `uint8` | https://www.mathworks.com/help/matlab/ref/bitget.html: "b is the same data type as A." |
| `c14_regexp:rx_tok_once` `regexp(..., 'tokens', 'once')` | cell 2x1 | cell 1x2 | https://www.mathworks.com/help/matlab/ref/regexp.html: "When you specify the 'once' option ... the output is a 1-by-m ... cell array" |
| `c11_control:try_mexc` `MException(...)`, `throw` | lỗi `'MException' undefined` | có `MException` | Octave 11 báo "The 'MException' function is not yet implemented in Octave." |
| `c13_sorthist:histcounts`, `histcounts_n` | lỗi `'histcounts' undefined` | có `histcounts` | Octave 11 báo "The 'histcounts' function is not yet implemented in Octave." |

## 3. Nghi là khác biệt Octave/MATLAB nhưng chưa có nguồn (để NEEDS_REVIEW)

Các mục sau nằm trong `triage.json` với trạng thái `needs_review`. Không sửa runtime.
Trang doc MathWorks của `mod`, `rem`, `sum`, `prod`, `interp1`, `sprintf` trả 404 khi tra cứu (13/12/2026).

- `mod(5, Inf)`, `rem(5, Inf)`: Octave `NaN`, Web `5`. Lần rà soát 2.2.0 (`tests/review22.m`) đã chốt `mod(5,Inf) == 5`, `mod(-1,Inf) == Inf` theo MATLAB.
- `interp1(..., 'spline')` ngoài khoảng: Octave `NaN`, Web ngoại suy (MATLAB được cho là ngoại suy với `spline`/`pchip`).
- `A([1 5]) = []` trên ma trận 3x3: Octave cột 7x1, Web hàng 1x7.
- `single(0.1) == 0.1`: Octave `true`, Web `false`.
- Các mục còn lại (lớp của `sum`/`prod` số nguyên, `sprintf('%d', [])`, `interp1 'nearest'` tại điểm giữa, vòng `for` trên mảng 0xN, ma trận char) xem `report.md`, mục NEEDS_REVIEW.
- `bitshift`/`bitset` với số nguyên có dấu bị tràn bit: Web (sau rà soát) dùng mẫu bit bù hai, giống Octave (`bitshift(int8(100),1) = -56`). Tài liệu MATLAB chỉ nói "Any overflow bits are truncated"; chưa xác nhận cho lớp có dấu.
- `int64(<literal nguyên lớn>)` giữ đủ chữ số (giống Octave và `tests/ints.m` có sẵn); chưa có trích dẫn tài liệu MATLAB.

## 4. Ví dụ examples/*.m không so được trên Octave

Phần lớn ví dụ dừng sớm trên Octave 11.3.0 (không phải lỗi MATLAB Web):

- Hàm cục bộ đặt cuối script (`gioi_thieu.m`: `thongke`, `huggett_hact.m`: `solve_huggett`): MATLAB cho phép từ R2016b; Octave đòi hàm phải được định nghĩa trước lần gọi.
- Hàm riêng của MATLAB Web, MATLAB thật cũng không có sẵn: `tauchen`, `rouwenhorst` (bộ công cụ HA).
- Toolbox MATLAB mà Octave lõi không có (hoặc cần gói `optim`/`statistics`/`control`/`symbolic` chưa cài): `optimoptions`, `table`, `datetime`, `tf`, `jcitest`, `pca`, `ttest2`, `bvpinit`, `syms`.
- `chuoi_va_so_nguyen.m` dùng lớp `string` (nháy kép), Octave coi là char nên phép `+` báo sai kích thước.
