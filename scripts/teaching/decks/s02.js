window.DECK = {
n: 2, accent: "#5e4a8c", accentL: "#ddd5ec", accentXL: "#efebf6", accent2: "#d9b25e",
title: { vi: "Tổng quan các phương pháp đánh giá tác động", en: "A map of impact evaluation methods" },
lead: { vi: "Bảy phương pháp, mỗi phương pháp một giả định nhận dạng: OLS, RCT, khuyến khích ngẫu nhiên và biến công cụ, ghép cặp, khác biệt kép, đối chứng tổng hợp, hồi quy gián đoạn. Buổi này so sánh chúng và đưa ra cây quyết định để chọn phương pháp cho đề tài.",
  en: "Seven methods, each resting on one identification assumption: OLS, RCTs, random encouragement and instruments, matching, difference-in-differences, synthetic control and regression discontinuity. This session compares them and gives a decision tree for choosing a design." },
slides: [
{ type: "title", chap: "" },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Khởi động · tình huống", en: "Warm-up · a case" },
  h: { vi: "Kết luận được gì từ <em>hồi quy này</em>?", en: "What can <em>this regression</em> tell us?" },
  lead: { vi: "Một nghiên cứu hồi quy lương theo việc tham gia khóa đào tạo: ln(lương<sub>i</sub>) = α + β·đào tạo<sub>i</sub> + γ·X<sub>i</sub> + ε<sub>i</sub>, kết quả β̂ = 0,18 (sai số chuẩn 0,04).", en: "A study regresses wages on training participation: ln(wage<sub>i</sub>) = α + β·training<sub>i</sub> + γ·X<sub>i</sub> + ε<sub>i</sub>, with β̂ = 0.18 (standard error 0.04)." },
  pts: [
    { vi: "Có thể kết luận khóa đào tạo làm lương tăng khoảng 18% không?", en: "Can one conclude that training raises wages by about 18%?" },
    { vi: "Những cơ chế nào có thể làm β̂ lệch khỏi tác động thật?", en: "Which mechanisms could push β̂ away from the true effect?" },
    { vi: "Nếu được thiết kế lại từ đầu, anh chị sẽ làm gì khác?", en: "If the study could be redesigned from scratch, what would change?" }] },

{ type: "table", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Phân loại theo nguồn kịch bản phản chứng", en: "Classified by the source of the counterfactual" },
  h: { vi: "Ba <em>nhóm</em> phương pháp", en: "Three <em>families</em> of methods" },
  cols: [{ vi: "Nhóm", en: "Family" }, { vi: "Phương pháp", en: "Methods" }, { vi: "Kịch bản phản chứng đến từ đâu", en: "Where the counterfactual comes from" }],
  rows: [[{ vi: "Thử nghiệm", en: "Experimental" }, { vi: "RCT; khuyến khích ngẫu nhiên", en: "RCT; random encouragement" }, { vi: "Thiết kế: người nghiên cứu tự bốc thăm", en: "Design: the researcher draws the lottery" }],
    [{ vi: "Dựa trên đặc điểm quan sát được", en: "Selection on observables" }, { vi: "OLS có biến kiểm soát; ghép cặp điểm xu hướng (PSM)", en: "OLS with controls; propensity score matching (PSM)" }, { vi: "Giả định: đã đo đủ mọi biến gây nhiễu", en: "Assumption: every confounder is measured" }],
    [{ vi: "Giả thử nghiệm", en: "Quasi-experimental" }, { vi: "IV; DiD; SCM; RDD", en: "IV; DiD; SCM; RDD" }, { vi: "Cú sốc hoặc quy tắc của chính sách tạo ra biến thiên giống như ngẫu nhiên", en: "A shock or policy rule creates as-good-as-random variation" }]],
  note: { vi: "Mọi phương pháp nên được so với OLS: chênh lệch giữa hai ước lượng cho biết độ lớn của thiên lệch.", en: "Compare every method with OLS: the gap between the two estimates measures the size of the bias." } },

{ type: "sec", dark: true, chap: { vi: "Phần 1 · OLS", en: "Part 1 · OLS" },
  kick: { vi: "Phần 1", en: "Part 1" }, h: { vi: "Hồi quy OLS: <em>điểm xuất phát</em>", en: "OLS regression: the <em>starting point</em>" },
  lead: { vi: "Y<sub>i</sub> = α + β·D<sub>i</sub> + γ·X<sub>i</sub> + ε<sub>i</sub>. Giả định để β̂ là tác động nhân quả: E[ε | D, X] = 0, tức sau khi kiểm soát X không còn yếu tố nào vừa ảnh hưởng D vừa ảnh hưởng Y.", en: "Y<sub>i</sub> = α + β·D<sub>i</sub> + γ·X<sub>i</sub> + ε<sub>i</sub>. For β̂ to be causal: E[ε | D, X] = 0, meaning no factor left after controlling for X drives both D and Y." } },

{ type: "text", chap: { vi: "Phần 1 · OLS", en: "Part 1 · OLS" }, fig: "ovb",
  kick: { vi: "Thiên lệch do biến bị bỏ sót", en: "Omitted variable bias" },
  h: { vi: "Đoán <em>dấu</em> của thiên lệch trước khi chạy", en: "Sign the <em>bias</em> before running anything" },
  pts: [
    { vi: "Mô hình đúng có thêm U (như năng lực) không đo được: β̂<sub>OLS</sub> ≈ β + δ·cov(D, U) / var(D).", en: "If the true model includes an unmeasured U (such as ability): β̂<sub>OLS</sub> ≈ β + δ·cov(D, U) / var(D)." },
    { vi: "Bấm vào hai câu hỏi bên phải để xem hướng thiên lệch.", en: "Use the two switches on the right to see the direction of the bias." },
    { vi: "Kiểm tra độ nhạy: Oster (2019) đo biến không quan sát phải mạnh tới đâu so với biến quan sát thì mới xóa được tác động (lệnh psacalc).", en: "Sensitivity: Oster (2019) asks how strong unobservables must be, relative to observables, to erase the effect (command psacalc)." }] },

{ type: "table", chap: { vi: "Phần 1 · OLS", en: "Part 1 · OLS" },
  kick: { vi: "Năm tình huống", en: "Five situations" },
  h: { vi: "Khi nào OLS <em>không đủ</em>?", en: "When is OLS <em>not enough</em>?" },
  cols: [{ vi: "Tình huống", en: "Situation" }, { vi: "Ví dụ", en: "Example" }],
  rows: [[{ vi: "Biến gây nhiễu không đo được", en: "Unmeasured confounder" }, { vi: "Năng lực, động lực, quan hệ của chủ doanh nghiệp", en: "An owner's ability, drive, connections" }],
    [{ vi: "Tự chọn vào chương trình", en: "Self-selection" }, { vi: "Hộ chủ động vay vốn là hộ có dự án làm ăn tốt hơn", en: "Households that seek loans have better projects" }],
    [{ vi: "Nhân quả ngược", en: "Reverse causality" }, { vi: "Tỉnh tăng trưởng nhanh được rót thêm vốn đầu tư công", en: "Fast-growing provinces receive more public investment" }],
    [{ vi: "Sai số đo tương quan với D", en: "Measurement error correlated with D" }, { vi: "Hộ được hỗ trợ khai thu nhập thấp hơn để giữ diện hỗ trợ", en: "Supported households under-report income to stay eligible" }],
    [{ vi: "Lan tỏa giữa các đơn vị", en: "Spillovers" }, { vi: "Hỗ trợ ở xã A làm thay đổi giá nông sản ở xã B", en: "Support in commune A shifts crop prices in commune B" }]] },

{ type: "sec", dark: true, chap: { vi: "Phần 2 · RCT", en: "Part 2 · RCT" },
  kick: { vi: "Phần 2", en: "Part 2" }, h: { vi: "Bốc thăm làm thiên lệch chọn <em>bằng 0</em>", en: "A lottery sets selection bias <em>to zero</em>" },
  lead: { vi: "Việc được can thiệp không liên quan tới đặc điểm nào của đơn vị, nên E[Y(0) | D=1] = E[Y(0) | D=0]. Kiểm tra bằng bảng cân bằng ở dữ liệu nền.", en: "Treatment is unrelated to any trait of the unit, so E[Y(0) | D=1] = E[Y(0) | D=0]. Check with a baseline balance table." } },

{ type: "text", chap: { vi: "Phần 2 · RCT", en: "Part 2 · RCT" }, fig: "itt",
  kick: { vi: "Ba ước lượng khi tuân thủ không đầy đủ", en: "Three estimands under imperfect compliance" },
  h: { vi: "ITT, ToT và <em>LATE</em>", en: "ITT, ToT and <em>LATE</em>" },
  pts: [
    { vi: "<b>ITT</b>: tác động của việc được mời, dù có tham gia hay không.", en: "<b>ITT</b>: the effect of being offered, whether or not one takes part." },
    { vi: "<b>ToT</b>: ITT chia cho chênh lệch tỷ lệ tham gia giữa hai nhóm.", en: "<b>ToT</b>: ITT divided by the difference in take-up between the two groups." },
    { vi: "<b>LATE</b>: ước lượng IV, dùng việc được mời làm biến công cụ; tác động lên nhóm tuân thủ (Buổi 4).", en: "<b>LATE</b>: the IV estimate with the offer as instrument; the effect on compliers (Session 4)." },
    { vi: "Thiết kế RCT thường gặp: đơn giản, theo cụm, phân tầng, theo đợt (Buổi 3).", en: "Common RCT designs: simple, cluster, stratified, phase-in (Session 3)." }] },

{ type: "table", chap: { vi: "Phần 2 · RCT", en: "Part 2 · RCT" },
  kick: { vi: "Nghiên cứu tiêu biểu", en: "Two reference studies" },
  h: { vi: "RCT ở <em>Kenya</em> và ở <em>Việt Nam</em>", en: "RCTs in <em>Kenya</em> and in <em>Vietnam</em>" },
  cols: ["", "Duflo, Dupas & Kremer (2011), AER", "Bulte, Lensink & Vu (2017), Management Science"],
  rows: [[{ vi: "Can thiệp", en: "Intervention" }, { vi: "Chia lớp theo năng lực ở tiểu học Kenya", en: "Ability tracking in Kenyan primary schools" }, { vi: "Đào tạo kinh doanh và về giới cho phụ nữ vay vốn vi mô của tổ chức TYM, miền Bắc Việt Nam", en: "Business and gender training for TYM microfinance clients in northern Vietnam" }],
    [{ vi: "Bốc thăm", en: "Randomization" }, { vi: "121 trường: một nửa chia lớp theo điểm, một nửa chia ngẫu nhiên", en: "121 schools: half track by score, half split at random" }, { vi: "Bốc thăm khách hàng được mời học; một nhánh mời cả chồng", en: "Clients drawn for invitations; one arm also invites husbands" }],
    [{ vi: "Kết quả", en: "Result" }, { vi: "Sau 18 tháng điểm thi cao hơn khoảng 0,14 SD; cả học sinh giỏi lẫn yếu được lợi", en: "After 18 months scores about 0.14 SD higher; strong and weak pupils both gain" }, { vi: "Cải thiện kiến thức, cách làm, kết quả kinh doanh, rõ ở trung hạn; mời chồng không tạo khác biệt", en: "Better knowledge, practices and business outcomes, visible in the medium run; inviting husbands made no difference" }]] },

{ type: "sec", dark: true, chap: { vi: "Phần 3 · Biến công cụ", en: "Part 3 · Instruments" },
  kick: { vi: "Phần 3", en: "Part 3" }, h: { vi: "Không bốc thăm được chính sách: bốc thăm <em>sự khuyến khích</em>", en: "Cannot randomize the policy? Randomize the <em>encouragement</em>" },
  lead: { vi: "Z (được khuyến khích) → D (thực sự tham gia) → Y. Khuyến khích làm thay đổi xác suất tham gia nhưng tự nó không tác động tới kết quả.", en: "Z (encouraged) → D (takes part) → Y. Encouragement shifts take-up but does not affect the outcome by itself." } },

{ type: "table", chap: { vi: "Phần 3 · Biến công cụ", en: "Part 3 · Instruments" },
  kick: { vi: "Ba điều kiện và các ví dụ", en: "Three conditions and classic examples" },
  h: { vi: "Một biến công cụ hợp lệ cần <em>ba điều kiện</em>", en: "A valid instrument needs <em>three conditions</em>" },
  cols: [{ vi: "Điều kiện", en: "Condition" }, { vi: "Nội dung", en: "Content" }, { vi: "Kiểm tra", en: "Check" }],
  rows: [[{ vi: "Liên quan", en: "Relevance" }, { vi: "Z thực sự làm thay đổi D", en: "Z moves D" }, { vi: "Thống kê F ở giai đoạn đầu; F nhỏ là công cụ yếu", en: "First-stage F; a small F means a weak instrument" }],
    [{ vi: "Ngoại sinh", en: "Exogeneity" }, { vi: "Z không tương quan với yếu tố ẩn ảnh hưởng Y", en: "Z is unrelated to hidden drivers of Y" }, { vi: "Không kiểm định được; lập luận vì sao Z rơi xuống như may rủi", en: "Untestable; argue why Z falls as if by chance" }],
    [{ vi: "Loại trừ", en: "Exclusion" }, { vi: "Z chỉ tác động lên Y qua D", en: "Z affects Y only through D" }, { vi: "Kiểm định giả; quá xác định khi có nhiều công cụ", en: "Placebo tests; overidentification with several instruments" }],
    [{ vi: "Ví dụ", en: "Examples" }, { vi: "Angrist (1990): số bốc thăm quân dịch → từng đi lính → thu nhập. Angrist và Krueger (1991): quý sinh → số năm đi học", en: "Angrist (1990): draft lottery number → veteran status → earnings. Angrist and Krueger (1991): quarter of birth → schooling" }, { vi: "Shift-share; công cụ người xét duyệt (judge design)", en: "Shift-share; judge designs" }]],
  hl: [3],
  note: { vi: "IV ước lượng LATE, tác động trên nhóm tuân thủ. Công cụ yếu kéo ước lượng về phía OLS và làm khoảng tin cậy sai: dùng khoảng Anderson-Rubin.", en: "IV estimates a LATE, the effect on compliers. A weak instrument pulls the estimate toward OLS and distorts confidence intervals: report Anderson-Rubin intervals." } },

{ type: "sec", dark: true, chap: { vi: "Phần 4 · Ghép cặp", en: "Part 4 · Matching" },
  kick: { vi: "Phần 4", en: "Part 4" }, h: { vi: "Ghép mỗi đơn vị được can thiệp với một đơn vị <em>có khả năng tham gia tương tự</em>", en: "Pair each treated unit with one <em>equally likely to take part</em>" } },

{ type: "table", chap: { vi: "Phần 4 · Ghép cặp", en: "Part 4 · Matching" },
  kick: { vi: "Bốn bước và một ví dụ Việt Nam", en: "Four steps and a Vietnamese example" },
  h: { vi: "Ghép cặp theo <em>điểm xu hướng</em>", en: "Propensity score <em>matching</em>" },
  cols: [{ vi: "Bước", en: "Step" }, { vi: "Việc làm", en: "Task" }],
  rows: [["1", { vi: "Ước lượng p(X) = P(D=1 | X) bằng logit hoặc probit, chỉ dùng biến có trước can thiệp", en: "Estimate p(X) = P(D=1 | X) by logit or probit, using pre-treatment variables only" }],
    ["2", { vi: "Chọn cách ghép: láng giềng gần nhất, trong bán kính (caliper), theo hàm nhân, cân bằng entropy", en: "Choose a matching rule: nearest neighbor, caliper, kernel, entropy balancing" }],
    ["3", { vi: "Kiểm tra vùng chồng lấn và cân bằng: chênh lệch chuẩn hóa mỗi biến dưới 0,1", en: "Check overlap and balance: standardized differences below 0.1" }],
    ["4", { vi: "Ước lượng ATT; báo cáo kết quả với nhiều cách ghép", en: "Estimate the ATT; report several matching rules" }]],
  note: { vi: "<b>Wagstaff (2010), Health Economics</b>: Quỹ khám chữa bệnh cho người nghèo (từ 2002). Không thấy tác động lên mức sử dụng dịch vụ, nhưng chi tiêu y tế tự trả giảm. Bản working paper 2007 từng kết luận ngược lại: kết luận phụ thuộc phương pháp, nên trích bản đăng tạp chí.", en: "<b>Wagstaff (2010), Health Economics</b>: Vietnam's Health Care Fund for the Poor (from 2002). No effect on utilization, but lower out-of-pocket spending. A 2007 working paper on the same program had concluded the opposite: conclusions depend on method, so cite the published version." } },

{ type: "sec", dark: true, chap: { vi: "Phần 5 · Khác biệt kép", en: "Part 5 · DiD" },
  kick: { vi: "Phần 5", en: "Part 5" }, h: { vi: "Khác biệt kép: trừ <em>hai lần</em>", en: "Difference-in-differences: subtract <em>twice</em>" } },

{ type: "text", chap: { vi: "Phần 5 · Khác biệt kép", en: "Part 5 · DiD" }, fig: "did",
  kick: { vi: "Khung 2 × 2", en: "The 2 × 2 table" },
  h: { vi: "Xu hướng <em>song song</em> là giả định trung tâm", en: "<em>Parallel trends</em> is the central assumption" },
  pts: [
    { vi: "Thay đổi của nhóm can thiệp = tác động + xu hướng chung; thay đổi của nhóm so sánh chỉ có xu hướng chung.", en: "The treated group's change = effect + common trend; the comparison group's change = common trend only." },
    { vi: "Dạng hồi quy: Y<sub>it</sub> = α + β₁·Nhóm<sub>i</sub> + β₂·Sau<sub>t</sub> + β·(Nhóm<sub>i</sub> × Sau<sub>t</sub>) + ε<sub>it</sub>.", en: "Regression form: Y<sub>it</sub> = α + β₁·Group<sub>i</sub> + β₂·Post<sub>t</sub> + β·(Group<sub>i</sub> × Post<sub>t</sub>) + ε<sub>it</sub>." },
    { vi: "Kiểm tra: hệ số trước chính sách trong nghiên cứu sự kiện gần 0; kiểm định giả; độ nhạy Rambachan và Roth (2023); cảnh giác cú sụt Ashenfelter.", en: "Checks: pre-period event-study coefficients near zero; placebos; Rambachan and Roth (2023) sensitivity; watch for an Ashenfelter dip." },
    { vi: "Triển khai so le: TWFE có thể lệch, thậm chí đổi dấu. Dùng Callaway–Sant'Anna, Sun–Abraham, Borusyak–Jaravel–Spiess (Buổi 5).", en: "Staggered rollout: TWFE can be biased, even sign-reversed. Use Callaway–Sant'Anna, Sun–Abraham, Borusyak–Jaravel–Spiess (Session 5)." }],
  src: { vi: "Ví dụ Việt Nam: McCaig và Pavcnik (2018), AER. Hiệp định thương mại Việt Nam–Hoa Kỳ (cuối 2001) làm tỷ trọng lao động chế biến chế tạo khu vực chính thức tăng khoảng 5 điểm phần trăm.", en: "Vietnam example: McCaig and Pavcnik (2018), AER. The US–Vietnam trade agreement (late 2001) raised the formal manufacturing employment share by about 5 percentage points." } },

{ type: "text", chap: { vi: "Phần 6 · Đối chứng tổng hợp", en: "Part 6 · Synthetic control" },
  kick: { vi: "Phần 6 · Abadie, Diamond và Hainmueller (2010)", en: "Part 6 · Abadie, Diamond and Hainmueller (2010)" },
  h: { vi: "Khi chỉ có <em>một</em> đơn vị được can thiệp", en: "When only <em>one</em> unit is treated" },
  cols: [{ vi: "Giả định", en: "Assumption" }, { vi: "Kiểm tra", en: "Check" }],
  rows: [[{ vi: "Khớp tốt trước chính sách", en: "Close pre-policy fit" }, { vi: "Sai số bình phương trung bình trước chính sách nhỏ", en: "Small pre-period mean squared prediction error" }],
    [{ vi: "Nhóm cho không bị chính sách tác động", en: "Donors are untouched by the policy" }, { vi: "Lập luận về lan tỏa", en: "Argue against spillovers" }],
    [{ vi: "Không phản ứng trước hiệu lực", en: "No anticipation" }, { vi: "Kiểm định giả theo thời gian", en: "In-time placebo" }]],
  table: true,
  pts: [
    { vi: "Dựng đơn vị tổng hợp bằng bình quân có trọng số của các đơn vị chưa bị tác động, khớp với đơn vị được can thiệp trước chính sách. Tác động là khoảng cách sau chính sách.", en: "Build a synthetic unit as a weighted average of untreated units that matches the treated unit before the policy. The effect is the gap afterwards." },
    { vi: "California 1988 (Proposition 99): tiêu thụ thuốc lá giảm mạnh hơn California tổng hợp; phép hoán vị cho thấy chênh lệch này hiếm gặp ở các bang giả (Buổi 7).", en: "California 1988 (Proposition 99): cigarette sales fell more than in synthetic California; permutations show such a gap is rare among placebo states (Session 7)." },
    { vi: "Sun (2024), Economics Bulletin: xuất khẩu lao động theo cơ chế thị trường của Việt Nam từ 1991.", en: "Sun (2024), Economics Bulletin: Vietnam's market-based labor export policy from 1991." }] },

{ type: "text", chap: { vi: "Phần 7 · Hồi quy gián đoạn", en: "Part 7 · Regression discontinuity" }, fig: "rd",
  kick: { vi: "Phần 7 · Khai thác ngưỡng của chính sách", en: "Part 7 · Exploit a policy threshold" },
  h: { vi: "Tác động là <em>bước nhảy</em> tại ngưỡng", en: "The effect is the <em>jump</em> at the cut-off" },
  pts: [
    { vi: "Đơn vị sát hai bên ngưỡng gần như giống nhau ở mọi mặt khác, nên so sánh hai bên giống như bốc thăm.", en: "Units just either side of the cut-off are alike in every other way, so comparing them resembles a lottery." },
    { vi: "<b>Sắc</b>: xác suất can thiệp nhảy từ 0 lên 1. <b>Mờ</b>: nhảy nhưng chưa tới 1, ước lượng bằng IV với vượt ngưỡng làm Z, tham số là LATE tại ngưỡng.", en: "<b>Sharp</b>: treatment probability jumps from 0 to 1. <b>Fuzzy</b>: it jumps by less, estimated by IV with crossing as Z; the parameter is a LATE at the cut-off." },
    { vi: "Kiểm tra bắt buộc: mật độ biến chạy không dồn bất thường quanh ngưỡng; biến xác định trước không nhảy.", en: "Required checks: no bunching of the running variable at the cut-off; predetermined variables do not jump." },
    { vi: "Palmer và cộng sự (2015): thẻ BHYT trẻ dưới 6 tuổi làm khám ngoại trú tăng khoảng 21,7%, nội trú khoảng 6,8%.", en: "Palmer et al. (2015): free health insurance for under-6s raised outpatient visits by about 21.7% and inpatient care by about 6.8%." }] },

{ type: "table", chap: { vi: "Phần 8 · Chọn phương pháp", en: "Part 8 · Choosing" },
  kick: { vi: "So sánh", en: "Comparison" },
  h: { vi: "Bảy phương pháp trên <em>một trang</em>", en: "Seven methods on <em>one page</em>" },
  cols: [{ vi: "Phương pháp", en: "Method" }, { vi: "Giả định trung tâm", en: "Central assumption" }, { vi: "Dữ liệu cần có", en: "Data needed" }, { vi: "Ước lượng được", en: "Estimand" }, { vi: "Lệnh Stata", en: "Stata" }],
  rows: [[{ vi: "OLS có kiểm soát", en: "OLS with controls" }, { vi: "Gây nhiễu chỉ qua X", en: "Confounding only via X" }, { vi: "Một kỳ", en: "One period" }, { vi: "ATE, nếu giả định đúng", en: "ATE, if the assumption holds" }, "reghdfe, psacalc"],
    ["RCT", { vi: "Bốc thăm làm đúng", en: "Lottery done right" }, { vi: "Kỳ nền và kỳ sau", en: "Baseline and endline" }, "ATE, ITT", "regress, ritest"],
    [{ vi: "Khuyến khích, IV", en: "Encouragement, IV" }, { vi: "Z hợp lệ: ba điều kiện", en: "Valid Z: three conditions" }, { vi: "Có biến Z", en: "An instrument Z" }, "LATE", "ivreg2"],
    [{ vi: "Ghép cặp", en: "Matching" }, { vi: "Gây nhiễu chỉ qua X", en: "Confounding only via X" }, { vi: "Nhiều biến trước", en: "Rich pre-treatment data" }, "ATT", "teffects psmatch"],
    [{ vi: "Khác biệt kép", en: "DiD" }, { vi: "Xu hướng song song", en: "Parallel trends" }, { vi: "Nhiều kỳ", en: "Several periods" }, "ATT", "csdid, did_imputation"],
    [{ vi: "Đối chứng tổng hợp", en: "Synthetic control" }, { vi: "Khớp tốt trước", en: "Good pre-fit" }, { vi: "Chuỗi dài", en: "Long series" }, { vi: "Tác động lên đơn vị đó", en: "Effect on that unit" }, "synth, synth_runner"],
    [{ vi: "Hồi quy gián đoạn", en: "RDD" }, { vi: "Không lách được ngưỡng", en: "No manipulation of the cut-off" }, { vi: "Đông quanh ngưỡng", en: "Mass near the cut-off" }, { vi: "Tác động tại ngưỡng", en: "Effect at the cut-off" }, "rdrobust, rddensity"]],
  tcls: "sm" },

{ type: "text", chap: { vi: "Phần 8 · Chọn phương pháp", en: "Part 8 · Choosing" }, fig: "tree",
  kick: { vi: "Cây quyết định", en: "Decision tree" },
  h: { vi: "Chọn phương pháp theo <em>bối cảnh</em>", en: "Choose the method from the <em>setting</em>" },
  pts: [
    { vi: "Trả lời lần lượt từng câu hỏi bên phải bằng đề tài của chính mình.", en: "Answer the questions on the right for your own project." },
    { vi: "Dừng ở bước nào thì phương pháp ở bước ấy là lựa chọn mặc định; các bước sau dùng làm kiểm tra độ vững.", en: "The step where you stop gives the default design; later steps can serve as robustness checks." }] },

{ type: "take", dark: true, chap: { vi: "Khép lại", en: "Wrap-up" },
  kick: { vi: "Câu hỏi thảo luận", en: "Discussion questions" }, h: { vi: "Áp dụng vào đề tài của mình", en: "Apply to your own project" },
  items: [
    { vi: "Đề tài trả lời câu hỏi chính sách nào? Đi theo cây quyết định, dừng ở phương pháp nào, vì sao?", en: "Which policy question does the project answer? Following the tree, where does it stop, and why?" },
    { vi: "Biến thiên của biến can thiệp đến từ đâu? Vì sao nó không liên quan tới kết quả tiềm năng?", en: "Where does variation in treatment come from? Why is it unrelated to potential outcomes?" },
    { vi: "Nếu dùng khác biệt kép: chính sách đến các nơi cùng lúc hay so le? Nếu so le, vì sao không nên dùng TWFE?", en: "If DiD: does the policy arrive at once or staggered? If staggered, why avoid TWFE?" },
    { vi: "Nêu ba ngưỡng trong chính sách Việt Nam có thể dùng cho hồi quy gián đoạn: biến chạy là gì, kết quả là gì?", en: "Name three thresholds in Vietnamese policy usable for RDD: what is the running variable, what is the outcome?" },
    { vi: "Ghép cặp kết hợp khác biệt kép có phải lúc nào cũng tốt hơn từng phương pháp riêng không?", en: "Is matching combined with DiD always better than either alone?" }] },

{ type: "end", dark: true, chap: { vi: "Chuẩn bị", en: "Preparation" },
  kick: { vi: "Chuẩn bị cho Buổi 3", en: "Preparing for Session 3" },
  h: { vi: "Nộp kế hoạch phân tích trước 2 trang", en: "Submit the two-page pre-analysis plan" },
  lead: { vi: "Đọc Duflo, Dupas và Kremer (2011), phần thiết kế và bảng kết quả chính; Gertler và cộng sự (2016), chương 4. Tải bộ dữ liệu của bài để thực hành ở Buổi 3.", en: "Read Duflo, Dupas and Kremer (2011), design and main tables; Gertler et al. (2016), chapter 4. Download the paper's data for the Session 3 lab." },
  links: [["buoi-03.html", { vi: "Buổi 3 →", en: "Session 3 →" }], [{ vi: "../papers/duflo-dupas-kremer-2011.html", en: "../papers/duflo-dupas-kremer-2011-en.html" }, { vi: "Bài trình bày Duflo, Dupas và Kremer (2011) →", en: "Duflo, Dupas and Kremer (2011) presentation →" }]] }
]};

window.FIGINIT = function(){
const { T, F, SG, el, tx, clear, C, h, svgIn, arrowDefs, bars, hbars, forest, seg } = H;

FIG.ovb = (box, sc) => { const c = C(); const st = { d: 1, cv: 1 }; const msg = sc.querySelector("[data-msg]");
  const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px;display:flex;flex-direction:column;gap:10px";
  const s = svgIn(box, "0 0 720 470"); s.style.height = "74%";
  const draw = () => { clear(s); const X0 = 200, Y0 = 70, W = 250, Hh = 160;
    tx(s, X0 + W / 2, 40, T({ vi: "U làm tăng Y (δ > 0)", en: "U raises Y (δ > 0)" }), { "text-anchor": "middle", "font-size": 17, fill: c.ink, "font-weight": 600 });
    tx(s, X0 + W * 1.5, 40, T({ vi: "U làm giảm Y (δ < 0)", en: "U lowers Y (δ < 0)" }), { "text-anchor": "middle", "font-size": 17, fill: c.ink, "font-weight": 600 });
    tx(s, X0 - 12, Y0 + Hh / 2 + 6, T({ vi: "cov(D,U) > 0", en: "cov(D,U) > 0" }), { "text-anchor": "end", "font-size": 17, fill: c.ink, "font-weight": 600 });
    tx(s, X0 - 12, Y0 + Hh * 1.5 + 6, T({ vi: "cov(D,U) < 0", en: "cov(D,U) < 0" }), { "text-anchor": "end", "font-size": 17, fill: c.ink, "font-weight": 600 });
    [[1, 1], [-1, 1], [1, -1], [-1, -1]].forEach(([d, cv]) => { const col = d > 0 ? 0 : 1, row = cv > 0 ? 0 : 1, on = d === st.d && cv === st.cv, up = d * cv > 0;
      const x = X0 + col * W, y = Y0 + row * Hh;
      el("rect", { x: x + 4, y: y + 4, width: W - 8, height: Hh - 8, rx: 12, fill: on ? (up ? "#f4ddd7" : "#dbe8df") : "#fff", stroke: on ? c.ink : "rgba(35,39,43,.15)", "stroke-width": on ? 3 : 1.5 }, s);
      tx(s, x + W / 2, y + Hh / 2 - 4, up ? T({ vi: "Phóng đại", en: "Overstates" }) : T({ vi: "Đánh giá thấp", en: "Understates" }), { "text-anchor": "middle", "font-size": 22, "font-weight": 700, fill: up ? c.no : c.ok });
      tx(s, x + W / 2, y + Hh / 2 + 24, up ? "β̂ > β" : "β̂ < β", { "text-anchor": "middle", "font-size": 18, fill: c.ink2, "font-family": "Newsreader, serif" }); });
    if (msg) msg.innerHTML = st.d > 0 && st.cv > 0 ? T({ vi: "Ví dụ đào tạo: người năng lực cao vừa hay đi đào tạo vừa có lương cao, nên β̂ = 0,18 nhiều khả năng phóng đại.", en: "Training example: able workers both train more and earn more, so β̂ = 0.18 likely overstates the effect." }) : T({ vi: "Dấu của thiên lệch = dấu của δ × dấu của cov(D, U).", en: "Sign of the bias = sign of δ × sign of cov(D, U)." }); };
  const r1 = h("div", "", null, ctl), r2 = h("div", "", null, ctl);
  seg(r1, [["1", { vi: "U làm tăng Y", en: "U raises Y" }], ["-1", { vi: "U làm giảm Y", en: "U lowers Y" }]], k => { st.d = +k; draw(); }, "1");
  seg(r2, [["1", { vi: "U đi cùng D", en: "U moves with D" }], ["-1", { vi: "U ngược chiều D", en: "U moves against D" }]], k => { st.cv = +k; draw(); }, "1");
  draw(); };

FIG.itt = (box, sc) => { const c = C(); const st = { itt: 2, p1: .6, p0: .1 }; const msg = sc.querySelector("[data-msg]");
  const ctl = h("div", "", null, box); ctl.style.cssText = "padding:4px 10px";
  const mk = (k, lab, mn, mx, stp, fm) => { const row = h("label", "ctl ix", `<span style="width:290px">${T(lab)}</span><input type="range" min="${mn}" max="${mx}" step="${stp}" value="${st[k]}"><span class="v"></span>`, ctl);
    const inp = row.querySelector("input"), v = row.querySelector(".v"); const up = () => { st[k] = +inp.value; v.textContent = fm(st[k]); draw(); }; inp.oninput = up; v.textContent = fm(st[k]); };
  mk("itt", { vi: "ITT (triệu đồng)", en: "ITT (million VND)" }, 0, 5, .1, v => F(v, 1)); mk("p1", { vi: "Tỷ lệ tham gia, nhóm được mời", en: "Take-up, offered group" }, 0, 1, .01, v => F(v * 100, 0) + "%"); mk("p0", { vi: "Tỷ lệ tham gia, nhóm không được mời", en: "Take-up, not offered" }, 0, 1, .01, v => F(v * 100, 0) + "%");
  const s = svgIn(box, "0 0 720 420"); s.style.height = "64%";
  function draw() { clear(s); const fs = st.p1 - st.p0; const tot = fs > .005 ? st.itt / fs : NaN;
    const L = 40, R = 680, Y = 110, X = v => L + v * (R - L);
    tx(s, 20, 40, T({ vi: "Thành phần nhóm được mời", en: "Composition of the offered group" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
    const seg3 = [[0, Math.min(st.p0, st.p1), "#55606a", T({ vi: "luôn tham gia", en: "always-takers" })], [Math.min(st.p0, st.p1), Math.max(fs, 0) + Math.min(st.p0, st.p1), c.ac, T({ vi: "tuân thủ", en: "compliers" })], [Math.max(st.p1, st.p0), 1, "#c7c0b0", T({ vi: "không bao giờ", en: "never-takers" })]];
    seg3.forEach(([a, b, col, lab]) => { if (b - a > .001) { el("rect", { x: X(a), y: Y - 30, width: X(b) - X(a), height: 60, fill: col }, s); tx(s, (X(a) + X(b)) / 2, b - a > .16 ? Y + 6 : Y + 56, lab, { "text-anchor": "middle", "font-size": 15, fill: b - a > .16 ? "#fff" : col, "font-weight": 700 }); } });
    const g = el("g", {}, s); el("rect", { x: 20, y: 190, width: 680, height: 200, rx: 12, fill: "#1d2328" }, g);
    [[T({ vi: "ITT (dạng rút gọn)", en: "ITT (reduced form)" }), F(st.itt, 2)], [T({ vi: "Chênh lệch tỷ lệ tham gia", en: "Take-up difference" }), F(fs, 2)], ["ToT = ITT / " + T({ vi: "chênh lệch", en: "difference" }), isNaN(tot) ? "—" : F(tot, 2)]].forEach((r, i) => {
      tx(g, 44, 240 + i * 52, r[0], { "font-size": 20, fill: "#f1ede3" }); tx(g, 676, 240 + i * 52, r[1], { "text-anchor": "end", "font-size": 24, fill: i === 2 ? "#d9b25e" : "#f1ede3", "font-weight": 700 }); });
    if (msg) msg.innerHTML = T({ vi: "Ví dụ bài giảng: ITT = 2 triệu, tham gia 60% và 10%, ToT = 2 / 0,5 = 4 triệu. Tỷ lệ tham gia càng gần nhau, phép chia càng khuếch đại nhiễu.", en: "Lecture example: ITT = 2 million, take-up 60% and 10%, ToT = 2 / 0.5 = 4 million. The closer the take-up rates, the more the division amplifies noise." }); }
  draw(); };

FIG.did = (box) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const draw = m => { clear(s); arrowDefs(s, "dd2", c.ok);
    const L = 90, R = 680, T0 = 60, B = 420, X = k => k ? 560 : 210, Y = v => B - (v - 6) / 12 * (B - T0);
    H.hgrid(s, Y, [6, 9, 12, 15, 18], L, R, v => F(v, 0));
    tx(s, X(0), B + 30, T({ vi: "Trước", en: "Before" }), { "text-anchor": "middle", "font-size": 18, fill: c.ink2 }); tx(s, X(1), B + 30, T({ vi: "Sau", en: "After" }), { "text-anchor": "middle", "font-size": 18, fill: c.ink2 });
    const line = (a, b, col, dash) => el("path", { d: `M${X(0)} ${Y(a)} L${X(1)} ${Y(b)}`, stroke: col, "stroke-width": 5, fill: "none", "stroke-dasharray": dash || "" }, s);
    line(9, 12, "#55606a"); line(10, 16, c.ac);
    [[0, 9, "#55606a"], [1, 12, "#55606a"], [0, 10, c.ac], [1, 16, c.ac]].forEach(([k, v, col]) => { el("circle", { cx: X(k), cy: Y(v), r: 9, fill: "#fff", stroke: col, "stroke-width": 4 }, s); tx(s, X(k) + (k ? 16 : -16), Y(v) + 6, F(v, 0), { "text-anchor": k ? "start" : "end", "font-size": 19, fill: col, "font-weight": 700 }); });
    tx(s, R, Y(16) - 14, T({ vi: "nhóm can thiệp", en: "treated" }), { "text-anchor": "end", "font-size": 16, fill: c.ac, "font-weight": 700 });
    tx(s, R, Y(12) + 26, T({ vi: "nhóm so sánh", en: "comparison" }), { "text-anchor": "end", "font-size": 16, fill: "#55606a", "font-weight": 700 });
    if (m === "did") { line(10, 13, c.ac, "10 8"); el("circle", { cx: X(1), cy: Y(13), r: 7, fill: "#fff", stroke: c.ac, "stroke-width": 3, "stroke-dasharray": "3 3" }, s);
      tx(s, X(1) - 16, Y(13) + 6, T({ vi: "phản chứng 13", en: "counterfactual 13" }), { "text-anchor": "end", "font-size": 15, fill: c.ac });
      el("path", { d: `M${X(1) + 50} ${Y(13) - 8} L${X(1) + 50} ${Y(16) + 12}`, stroke: c.ok, "stroke-width": 4, "marker-end": "url(#dd2)" }, s);
      tx(s, X(1) + 60, (Y(13) + Y(16)) / 2 + 6, "+3", { "font-size": 22, fill: c.ok, "font-weight": 700 }); }
    el("rect", { x: 20, y: 470, width: 680, height: 70, rx: 12, fill: "#1d2328" }, s);
    tx(s, 360, 513, m === "did" ? T({ vi: "Khác biệt kép = (16 − 10) − (12 − 9) = 6 − 3 = 3", en: "DiD = (16 − 10) − (12 − 9) = 6 − 3 = 3" }) : T({ vi: "Trước–sau ở nhóm can thiệp: +6 (lẫn xu hướng chung +3)", en: "Treated before–after: +6 (includes the common trend of +3)" }), { "text-anchor": "middle", "font-size": 20, fill: "#d9b25e", "font-weight": 700 }); };
  seg(ctl, [["ba", { vi: "Trước–sau", en: "Before–after" }], ["did", { vi: "Khác biệt kép", en: "DiD" }]], draw, "ba"); draw("ba"); };

FIG.rd = (box) => { const c = C(), s = svgIn(box, "0 0 720 640"); const L = 70, R = 690, T0 = 50, B = 520, X = v => L + v / 100 * (R - L), Y = v => B - v / 100 * (B - T0);
  tx(s, 10, 28, T({ vi: "Minh họa: kết quả theo biến chạy, ngưỡng c = 50", en: "Illustration: outcome against the running variable, cut-off c = 50" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
  H.hgrid(s, Y, [0, 25, 50, 75, 100], L, R, v => ""); el("line", { x1: X(50), x2: X(50), y1: T0, y2: B, stroke: c.ink, "stroke-width": 2, "stroke-dasharray": "6 6" }, s);
  let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (let i = 0; i < 160; i++) { const x = rnd() * 100, y = 20 + .45 * x + (x >= 50 ? 18 : 0) + (rnd() - .5) * 16; el("circle", { cx: X(x), cy: Y(y), r: 4.5, fill: x >= 50 ? c.ac : "#9a8f7c", opacity: .65 }, s); }
  el("path", { d: `M${X(0)} ${Y(20)} L${X(50)} ${Y(42.5)}`, stroke: "#55606a", "stroke-width": 4 }, s); el("path", { d: `M${X(50)} ${Y(60.5)} L${X(100)} ${Y(83)}`, stroke: c.ac, "stroke-width": 4 }, s);
  arrowDefs(s, "rdA", c.ok); el("path", { d: `M${X(50) + 18} ${Y(43.5)} L${X(50) + 18} ${Y(59.5)}`, stroke: c.ok, "stroke-width": 4, "marker-end": "url(#rdA)" }, s);
  tx(s, X(50) + 30, Y(51) + 6, T({ vi: "tác động tại ngưỡng", en: "effect at the cut-off" }), { "font-size": 17, fill: c.ok, "font-weight": 700 });
  tx(s, (L + R) / 2, B + 36, T({ vi: "biến chạy (điểm thi, tuổi, thu nhập…)", en: "running variable (test score, age, income…)" }), { "text-anchor": "middle", "font-size": 16, fill: c.ink3 });
  tx(s, (L + R) / 2, B + 70, T({ vi: "Dữ liệu mô phỏng để minh họa.", en: "Simulated data for illustration." }), { "text-anchor": "middle", "font-size": 14, fill: c.ink3 }); };

FIG.tree = (box, sc) => { const c = C(); const msg = sc.querySelector("[data-msg]");
  const Q = [[{ vi: "Bốc thăm được chính sách?", en: "Can the policy be randomized?" }, { vi: "RCT", en: "RCT" }],
    [{ vi: "Bốc thăm được lời mời tham gia?", en: "Can the invitation be randomized?" }, { vi: "Khuyến khích ngẫu nhiên", en: "Random encouragement" }],
    [{ vi: "Chính sách xét theo một ngưỡng rõ?", en: "Is eligibility set by a clear threshold?" }, { vi: "Hồi quy gián đoạn", en: "Regression discontinuity" }],
    [{ vi: "Có biến ngoại sinh đẩy việc tham gia?", en: "Is there an exogenous shifter of take-up?" }, { vi: "Biến công cụ", en: "Instrumental variables" }],
    [{ vi: "Có dữ liệu trước và sau chính sách?", en: "Are there data before and after the policy?" }, { vi: "Nhiều đơn vị: khác biệt kép. Một đơn vị: đối chứng tổng hợp", en: "Many units: DiD. One unit: synthetic control" }]];
  let step = 0, end = null; const s = svgIn(box, "0 0 720 640");
  const draw = () => { clear(s);
    Q.forEach((q, i) => { const y = 30 + i * 102, act = i === step && !end, done = i < step || (end && i <= step);
      el("rect", { x: 20, y, width: 470, height: 80, rx: 12, fill: act ? c.ac : done ? c.acl : "#fff", stroke: c.ac, "stroke-width": 2, opacity: i > step && !end ? .45 : 1 }, s);
      tx(s, 40, y + 47, `${i + 1}. ${T(q[0])}`, { "font-size": 19, fill: act ? "#fff" : c.ink, "font-weight": 700 });
      if (act) { [["yes", T({ vi: "Có", en: "Yes" }), 520], ["no", T({ vi: "Không", en: "No" }), 610]].forEach(([k, lab, x]) => { const g = el("g", { class: "ix" }, s);
          el("rect", { x, y: y + 16, width: 80, height: 48, rx: 24, fill: k === "yes" ? c.ok : "#55606a" }, g); tx(g, x + 40, y + 47, lab, { "text-anchor": "middle", "font-size": 18, fill: "#fff", "font-weight": 700 });
          g.onclick = e => { e.stopPropagation(); if (k === "yes") end = T(q[1]); else if (step < 4) step++; else end = T({ vi: "Ghép cặp hoặc OLS, kèm phân tích độ nhạy", en: "Matching or OLS, with sensitivity analysis" }); draw(); }; }); } });
    if (end) { el("rect", { x: 20, y: 545, width: 680, height: 80, rx: 12, fill: "#1d2328" }, s); tx(s, 40, 578, T({ vi: "Phương pháp gợi ý", en: "Suggested design" }), { "font-size": 15, fill: "#d9b25e", "font-weight": 700 }); tx(s, 40, 608, end, { "font-size": 19, fill: "#f1ede3", "font-weight": 600 });
      const g = el("g", { class: "ix" }, s); el("rect", { x: 590, y: 560, width: 96, height: 44, rx: 22, fill: "#d9b25e" }, g); tx(g, 638, 588, T({ vi: "Làm lại", en: "Restart" }), { "text-anchor": "middle", "font-size": 16, fill: "#1d2328", "font-weight": 700 }); g.onclick = e => { e.stopPropagation(); step = 0; end = null; draw(); }; }
    if (msg) msg.innerHTML = end ? T({ vi: "Mỗi lựa chọn kéo theo một giả định cần biện luận trong kế hoạch phân tích trước.", en: "Each choice brings an assumption to defend in the pre-analysis plan." }) : ""; };
  draw(); };
};
