window.DECK = {
n: 3, accent: "#a8462b", accentL: "#f0d6cc", accentXL: "#f8ece6", accent2: "#e3a35a",
title: { vi: "Thử nghiệm đối chứng ngẫu nhiên", en: "Randomized controlled trials" },
lead: { vi: "Một câu hỏi của phụ huynh ở miền Tây Kenya, lớp chọn hay lớp trộn, trở thành thử nghiệm trên 121 trường. Câu chuyện ấy dẫn qua toàn bộ quy trình của một RCT: thiết kế, cỡ mẫu, rủi ro thực địa, suy luận và giới hạn.",
  en: "A parent's question in western Kenya, tracked or mixed classes, became a trial in 121 schools. The story runs through every step of an RCT: design, sample size, field risks, inference and limits." },
slides: [
{ type: "title", chap: "" },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" }, fig: "advice",
  kick: { vi: "Mở đầu · Câu chuyện ở miền Tây Kenya", en: "Opening · A story from western Kenya" },
  h: { vi: "Lớp chọn hay lớp <em>trộn</em>?", en: "Tracked or <em>mixed</em> classes?" },
  pts: [
    { vi: "Kenya bỏ học phí tiểu học năm 2003. Lớp một ở hai huyện Bungoma và Butere/Mumias có bình quân khoảng <b>90 học sinh</b> với một giáo viên.", en: "Kenya abolished primary school fees in 2003. Grade 1 in Bungoma and Butere/Mumias averaged about <b>90 pupils</b> per teacher." },
    { vi: "Từ tháng 5/2005, 140 trường được cấp tiền thuê thêm một giáo viên hợp đồng. Ở 121 trường chỉ có một lớp 1, lớp ấy được tách đôi.", en: "From May 2005, 140 schools received funds for one extra contract teacher. In the 121 schools with a single grade 1 class, that class was split in two." },
    { vi: "Câu hỏi chính sách: tách ngẫu nhiên, hay xếp nửa điểm cao vào một lớp và nửa điểm thấp vào lớp kia?", en: "The policy question: split at random, or put the top half by score in one class and the bottom half in the other?" }],
  src: { vi: "Duflo, Dupas và Kremer (2011), American Economic Review 101(5), mục II và Bảng 1.", en: "Duflo, Dupas and Kremer (2011), American Economic Review 101(5), Section II and Table 1." } },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" }, fig: "design",
  kick: { vi: "Thiết kế", en: "Design" },
  h: { vi: "Để máy tính <em>bốc thăm</em> hai lần", en: "Two <em>lotteries</em> drawn by computer" },
  pts: [
    { vi: "Lần 1, bốc thăm trường: 60 trường chia lớp theo điểm học kỳ I, 61 trường chia ngẫu nhiên.", en: "Lottery 1, schools: 60 schools split classes by first-term scores, 61 split at random." },
    { vi: "Lần 2, bốc thăm giáo viên: trong mỗi trường, lớp nào do giáo viên hợp đồng dạy cũng do bốc thăm.", en: "Lottery 2, teachers: within each school, which class the contract teacher took was also drawn at random." },
    { vi: "Sau 18 tháng, mỗi trường rút ngẫu nhiên 60 em làm bài kiểm tra chuẩn hóa, chấm mù. Em vắng được tìm tận nhà; hao hụt vẫn là 18%.", en: "After 18 months, 60 randomly drawn pupils per school sat a standardized test, graded blind. Absent pupils were traced at home; attrition was still 18%." },
    { vi: "Kiểm tra lại tháng 11/2007, một năm sau khi chương trình kết thúc.", en: "A second test in November 2007, one year after the program ended." }] },

{ type: "poll", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Bỏ phiếu trước khi xem dữ liệu", en: "Vote before seeing the data" },
  h: { vi: "Anh chị dự đoán thế nào?", en: "What is your prediction?" },
  q: { vi: "Sau 18 tháng, so với trường chia lớp ngẫu nhiên, học sinh ở trường chia lớp theo điểm (nửa trên / nửa dưới) sẽ:", en: "After 18 months, compared with schools that split at random, pupils in tracking schools (top half / bottom half) will be:" },
  opts: [["A", { vi: "Nửa trên được lợi, nửa dưới bị thiệt", en: "Top half gains, bottom half loses" }], ["B", { vi: "Cả hai nửa đều được lợi", en: "Both halves gain" }], ["C", { vi: "Không nửa nào khác biệt", en: "No difference for either half" }], ["D", { vi: "Nửa trên bị thiệt, nửa dưới được lợi", en: "Top half loses, bottom half gains" }]],
  ans: "B",
  reveal: { vi: "<b>Đáp án B.</b> Ở gần như mọi mức điểm đầu vào, học sinh trường chia theo điểm có điểm cuối kỳ cao hơn, kể cả em bị xếp vào lớp dưới. Kết quả chi tiết ở phần kết quả.", en: "<b>Answer B.</b> At almost every level of baseline score, pupils in tracking schools scored higher at endline, including pupils placed in the lower class. Details in the results section." } },

{ type: "sec", dark: true, chap: { vi: "Phần 1 · Vì sao bốc thăm", en: "Part 1 · Why randomize" },
  kick: { vi: "Phần 1", en: "Part 1" }, h: { vi: "Bốc thăm loại bỏ thiên lệch chọn nhờ <em>thiết kế</em>", en: "Randomization removes selection bias <em>by design</em>" },
  lead: { vi: "Bằng chứng cũ so học sinh lớp chọn với học sinh lớp thường. Phép so sánh ấy trộn tác động với khác biệt sẵn có giữa hai nhóm.", en: "Earlier evidence compared pupils in tracked classes with pupils in regular classes. That comparison mixes the effect with pre-existing differences between groups." } },

{ type: "text", chap: { vi: "Phần 1 · Vì sao bốc thăm", en: "Part 1 · Why randomize" }, fig: "decomp",
  kick: { vi: "Nhắc lại Buổi 1", en: "Recall Session 1" },
  h: { vi: "So sánh thô = ATT + <em>thiên lệch chọn</em>", en: "Naive difference = ATT + <em>selection bias</em>" },
  pts: [
    { vi: "D = 1: trường chia theo điểm. Y(0): điểm của học sinh nếu trường em chia ngẫu nhiên.", en: "D = 1: tracking school. Y(0): a pupil's score had the school split at random." },
    { vi: "Bốc thăm làm D độc lập với (Y(1), Y(0)). Khi đó E[Y(0) | D=1] = E[Y(0) | D=0]: thiên lệch chọn bằng 0 và ATT bằng ATE.", en: "Random assignment makes D independent of (Y(1), Y(0)). Then E[Y(0) | D=1] = E[Y(0) | D=0]: selection bias is zero and ATT equals ATE." },
    { vi: "Bấm vào hai chế độ bên phải để xem phần thiên lệch biến mất.", en: "Use the two modes on the right to see the bias term vanish." }] },

{ type: "table", chap: { vi: "Phần 1 · Vì sao bốc thăm", en: "Part 1 · Why randomize" },
  kick: { vi: "Giới hạn của bốc thăm", en: "What randomization does not do" },
  h: { vi: "Bốc thăm bảo đảm một điều, <em>không</em> bảo đảm năm điều", en: "Randomization guarantees one thing and <em>not</em> five others" },
  cols: [{ vi: "Bốc thăm tự bảo đảm", en: "Guaranteed by the lottery" }, { vi: "Bốc thăm không tự bảo đảm", en: "Not guaranteed by the lottery" }],
  rows: [
    [{ vi: "Hai nhóm giống nhau về kỳ vọng ở mọi đặc điểm, kể cả đặc điểm không đo được", en: "The two groups are equal in expectation on every trait, measured or not" }, { vi: "1. Không lan tỏa giữa các đơn vị (một phần của SUTVA)", en: "1. No spillovers between units (part of SUTVA)" }],
    [{ vi: "Bảo đảm nhờ thiết kế, không nhờ lập luận hay biến kiểm soát", en: "Secured by design, not by argument or controls" }, { vi: "2. Một can thiệp thống nhất cho mọi đơn vị được can thiệp (phần còn lại của SUTVA)", en: "2. One version of treatment for all treated units (the rest of SUTVA)" }],
    [{ vi: "Độ chính xác tăng theo cỡ mẫu; mẫu nhỏ vẫn có thể lệch do may rủi", en: "Precision grows with sample size; small samples can still be unbalanced by chance" }, { vi: "3. Đo như nhau ở hai nhóm · 4. Hao hụt không lệch theo nhóm · 5. Tuân thủ đúng phân bổ", en: "3. Same measurement in both arms · 4. Attrition unrelated to arm · 5. Compliance with assignment" }]],
  src: { vi: "SUTVA: stable unit treatment value assumption (Rubin 1980).", en: "SUTVA: stable unit treatment value assumption (Rubin 1980)." } },

{ type: "text", chap: { vi: "Phần 1 · Vì sao bốc thăm", en: "Part 1 · Why randomize" },
  kick: { vi: "Kiểm tra cân bằng · Bảng 1 của bài", en: "Balance check · Table 1 of the paper" },
  h: { vi: "Hai nhóm trường <em>giống nhau</em> trước chương trình", en: "The two groups of schools <em>look alike</em> at baseline" },
  cols: [{ vi: "Đặc điểm trước chương trình", en: "Baseline characteristic" }, { vi: "Ngẫu nhiên (61)", en: "Random (61)" }, { vi: "Theo điểm (60)", en: "Tracking (60)" }, "p"],
  numCols: [1, 2, 3],
  rows: [[{ vi: "Tổng số học sinh 2004", en: "Total enrolment 2004" }, "589", "549", { vi: "0,32", en: "0.32" }],
    [{ vi: "Giáo viên biên chế 2004", en: "Civil-service teachers 2004" }, { vi: "11,6", en: "11.6" }, { vi: "11,9", en: "11.9" }, { vi: "0,62", en: "0.62" }],
    [{ vi: "Học sinh trên một giáo viên", en: "Pupils per teacher" }, { vi: "37,1", en: "37.1" }, { vi: "35,9", en: "35.9" }, { vi: "0,56", en: "0.56" }],
    [{ vi: "Điểm thi quốc gia 2004 (thang 400)", en: "National exam 2004 (out of 400)" }, { vi: "255,6", en: "255.6" }, { vi: "258,1", en: "258.1" }, { vi: "0,57", en: "0.57" }],
    [{ vi: "Sĩ số lớp một, 3/2005", en: "Grade 1 class size, 3/2005" }, "91", "89", { vi: "0,76", en: "0.76" }],
    [{ vi: "Tỷ lệ nữ ở lớp một", en: "Share of girls in grade 1" }, { vi: "0,49", en: "0.49" }, { vi: "0,49", en: "0.49" }, { vi: "0,54", en: "0.54" }]],
  table: true,
  pts: [
    { vi: "Kiểm định 20 biến ở mức 5% thì trung bình khoảng 1 biến lệch do may rủi. Một biến lệch không có nghĩa bốc thăm hỏng.", en: "Testing 20 variables at the 5% level flags about one by chance on average. One imbalanced variable does not mean the lottery failed." },
    { vi: "Biến kiểm soát phải định trước. Không thêm biến sau khi đã xem bảng cân bằng.", en: "Controls are fixed in advance. Do not add controls after looking at the balance table." }],
  src: { vi: "Nguồn: Duflo, Dupas và Kremer (2011), Bảng 1, phần A và B.", en: "Source: Duflo, Dupas and Kremer (2011), Table 1, panels A and B." } },

{ type: "sec", dark: true, chap: { vi: "Phần 2 · Thiết kế", en: "Part 2 · Design" },
  kick: { vi: "Phần 2", en: "Part 2" }, h: { vi: "Bốc thăm <em>ai</em>, bốc thăm <em>thế nào</em>", en: "Randomize <em>whom</em>, and <em>how</em>" } },

{ type: "table", chap: { vi: "Phần 2 · Thiết kế", en: "Part 2 · Design" },
  kick: { vi: "Đơn vị bốc thăm và năm thiết kế", en: "Unit of randomization and five designs" },
  h: { vi: "Kenya bốc thăm <em>trường</em>, đo kết quả ở <em>học sinh</em>", en: "Kenya randomized <em>schools</em> and measured <em>pupils</em>" },
  cols: [{ vi: "Thiết kế", en: "Design" }, { vi: "Cách bốc thăm", en: "How" }, { vi: "Giải bài toán gì", en: "What it solves" }, { vi: "Ở Kenya", en: "In Kenya" }],
  rows: [
    [{ vi: "Đơn giản", en: "Simple" }, { vi: "Từng đơn vị", en: "Each unit" }, { vi: "Trường hợp cơ bản", en: "Baseline case" }, "–"],
    [{ vi: "Theo cụm", en: "Cluster" }, { vi: "Trường, xã, doanh nghiệp", en: "Schools, communes, firms" }, { vi: "Lan tỏa; can thiệp triển khai theo nhóm", en: "Spillovers; group-level delivery" }, { vi: "Cụm là trường: cách chia lớp do trường quyết định, học sinh hai lớp chơi chung", en: "Cluster = school: the class split is a school decision and pupils mix" }],
    [{ vi: "Phân tầng", en: "Stratified" }, { vi: "Bốc thăm trong từng tầng", en: "Within strata" }, { vi: "Cân bằng biến dự báo mạnh; tăng độ chính xác", en: "Balance on strong predictors; precision" }, { vi: "Có ở mẫu 140 trường", en: "Used in the 140-school sample" }],
    [{ vi: "Giai thừa", en: "Factorial" }, { vi: "Hai can thiệp bốc thăm độc lập", en: "Two independent lotteries" }, { vi: "Hai câu hỏi trong một thử nghiệm", en: "Two questions, one trial" }, { vi: "Cách chia lớp × loại giáo viên", en: "Class split × teacher type" }],
    [{ vi: "Theo đợt", en: "Phase-in" }, { vi: "Bốc thăm thứ tự được nhận", en: "Randomize the order of rollout" }, { vi: "Ai cũng được nhận, chỉ khác sớm muộn", en: "Everyone is treated, only timing differs" }, { vi: "PROGRESA, Mexico: 320 cộng đồng nhận trước, 186 nhận sau", en: "PROGRESA, Mexico: 320 communities first, 186 later" }]],
  hl: [1],
  pts: [{ vi: "Bốc thăm ở cấp càng cao càng an toàn trước lan tỏa, nhưng càng tốn cỡ mẫu (Phần 3). Bruhn và McKenzie (2009): với mẫu nhỏ, phân tầng hoặc ghép cặp tốt hơn bốc thăm lại nhiều lần.", en: "Higher-level randomization guards better against spillovers but costs sample size (Part 3). Bruhn and McKenzie (2009): in small samples, stratification or matched pairs beat re-drawing until the groups look balanced." }] },

{ type: "text", chap: { vi: "Phần 2 · Thiết kế", en: "Part 2 · Design" }, fig: "factorial",
  kick: { vi: "Thiết kế giai thừa", en: "Factorial design" },
  h: { vi: "Hai câu hỏi trong <em>một</em> thử nghiệm", en: "Two questions in <em>one</em> trial" },
  pts: [
    { vi: "Y = α + β₁T₁ + β₂T₂ + β₃(T₁×T₂) + ε. T₁: chia lớp theo điểm; T₂: lớp do giáo viên hợp đồng dạy.", en: "Y = α + β₁T₁ + β₂T₂ + β₃(T₁×T₂) + ε. T₁: tracking; T₂: class taught by the contract teacher." },
    { vi: "β₃ dương: hai can thiệp bổ trợ nhau; âm: thay thế nhau.", en: "β₃ > 0: the two treatments are complements; β₃ < 0: substitutes." },
    { vi: "Ước lượng β₃ đủ chính xác cần mẫu lớn hơn nhiều lần so với ước lượng tác động riêng.", en: "Estimating β₃ precisely needs a sample several times larger than estimating each main effect." }],
  src: { vi: "Kết quả: Duflo, Dupas và Kremer (2011), Bảng 2, dòng 6, từ mô hình không có số hạng tương tác.", en: "Results: Duflo, Dupas and Kremer (2011), Table 2, row 6, from the model without the interaction term." } },

{ type: "sec", dark: true, chap: { vi: "Phần 3 · Cỡ mẫu", en: "Part 3 · Power" },
  kick: { vi: "Phần 3", en: "Part 3" }, h: { vi: "121 trường có <em>đủ</em> không?", en: "Are 121 schools <em>enough</em>?" },
  lead: { vi: "Không thấy tác động chưa chắc là không có tác động. Sức mạnh thống kê phải tính trước khi thu thập dữ liệu.", en: "Finding no effect is not the same as finding that there is none. Power must be computed before data collection." } },

{ type: "text", chap: { vi: "Phần 3 · Cỡ mẫu", en: "Part 3 · Power" }, fig: "mde",
  kick: { vi: "Tác động nhỏ nhất phát hiện được", en: "Minimum detectable effect" },
  h: { vi: "Thêm <em>cụm</em>, đừng thêm người trong cụm", en: "Add <em>clusters</em>, not people per cluster" },
  pts: [
    { vi: "Học sinh cùng trường giống nhau: tương quan trong cụm ρ = 0,166 ở dữ liệu Kenya.", en: "Pupils in one school resemble each other: intra-cluster correlation ρ = 0.166 in the Kenya data." },
    { vi: "Hệ số thiết kế Deff = 1 + (n̄ − 1)ρ. Với n̄ = 47,9: Deff = 8,8, nên 5.795 học sinh chỉ tương đương khoảng 660 quan sát độc lập.", en: "Design effect Deff = 1 + (n̄ − 1)ρ. With n̄ = 47.9, Deff = 8.8, so 5,795 pupils carry about as much information as 660 independent observations." },
    { vi: "MDE = 2,80 · σ · √[Deff / (N · p(1 − p))], với α = 0,05, sức mạnh 0,80, p = 0,5. Kéo thanh trượt để so hai cách tăng cỡ mẫu.", en: "MDE = 2.80 · σ · √[Deff / (N · p(1 − p))], with α = 0.05, power 0.80, p = 0.5. Move the sliders to compare two ways of enlarging the sample." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 4 · Rủi ro thực địa", en: "Part 4 · Field risks" },
  kick: { vi: "Phần 4", en: "Part 4" }, h: { vi: "Tìm học sinh tận nhà, <em>chấm mù</em>", en: "Tracing pupils at home, <em>grading blind</em>" } },

{ type: "table", chap: { vi: "Phần 4 · Rủi ro thực địa", en: "Part 4 · Field risks" },
  kick: { vi: "Tuân thủ, hao hụt, lan tỏa", en: "Compliance, attrition, spillovers" },
  h: { vi: "Bốn rủi ro và cách Kenya <em>xử lý</em>", en: "Four risks and how the Kenya trial <em>handled</em> them" },
  cols: [{ vi: "Rủi ro", en: "Risk" }, { vi: "Ở Kenya", en: "In Kenya" }, { vi: "Cách xử lý", en: "Response" }],
  rows: [
    [{ vi: "Tuân thủ không đầy đủ", en: "Imperfect compliance" }, { vi: "Hai lớp bị gộp do giáo viên vắng: 14,4% lượt kiểm tra ở trường ngẫu nhiên, 9,7% ở trường theo điểm. Khi không gộp, 92% và 96% học sinh ngồi đúng lớp", en: "Classes merged when a teacher was absent: 14.4% of spot checks in random schools, 9.7% in tracking schools. Otherwise 92% and 96% of pupils sat in their assigned class" }, { vi: "Báo cáo ITT theo phân bổ ban đầu; muốn tác động của việc thực sự nhận can thiệp thì dùng IV (Buổi 4)", en: "Report ITT by original assignment; use IV for the effect of actual take-up (Session 4)" }],
    [{ vi: "Hao hụt mẫu", en: "Attrition" }, { vi: "17,4% ở trường ngẫu nhiên, 17,5% ở trường theo điểm (p = 0,98)", en: "17.4% in random schools, 17.5% in tracking schools (p = 0.98)" }, { vi: "Kiểm tra tỷ lệ và đặc điểm người rời mẫu theo nhóm; cận Lee (2009); trọng số nghịch đảo xác suất", en: "Compare attrition rates and leaver traits by arm; Lee (2009) bounds; inverse probability weights" }],
    [{ vi: "Lan tỏa", en: "Spillovers" }, { vi: "Học sinh hai lớp cùng trường học và chơi chung", en: "Pupils in the two classes share a school" }, { vi: "Bốc thăm ở cấp trường", en: "Randomize at the school level" }],
    [{ vi: "Phản ứng vì bị quan sát", en: "Observation effects" }, { vi: "Hawthorne: nhóm can thiệp đổi hành vi; John Henry: nhóm đối chứng cố bù", en: "Hawthorne: treated units change behavior; John Henry: controls compensate" }, { vi: "Đo hai nhóm như nhau, người ngoài tổ chức thi, chấm mù", en: "Same measurement in both arms, outside proctors, blind grading" }]],
  tcls: "sm" },

{ type: "sec", dark: true, chap: { vi: "Phần 5 · Suy luận", en: "Part 5 · Inference" },
  kick: { vi: "Phần 5", en: "Part 5" }, h: { vi: "5.795 học sinh không phải <em>5.795 quan sát độc lập</em>", en: "5,795 pupils are not <em>5,795 independent observations</em>" } },

{ type: "text", chap: { vi: "Phần 5 · Suy luận", en: "Part 5 · Inference" }, fig: "inference",
  kick: { vi: "Sai số chuẩn theo cụm và kiểm định nhiều giả thuyết", en: "Clustered errors and multiple testing" },
  h: { vi: "Tính sai số ở <em>cấp bốc thăm</em>", en: "Compute errors at the <em>level of randomization</em>" },
  pts: [
    { vi: "Cùng một hệ số 0,140, sai số chuẩn theo cụm trường gấp gần 3 lần sai số thông thường, khớp với √Deff = √8,8 ≈ 3,0.", en: "For the same coefficient of 0.140, the school-clustered standard error is almost three times the conventional one, in line with √Deff = √8.8 ≈ 3.0." },
    { vi: "Ít cụm: dùng bootstrap hoang dã theo cụm (boottest) hoặc phép hoán vị Fisher ở cấp cụm.", en: "Few clusters: use the wild cluster bootstrap (boottest) or Fisher permutation at the cluster level." },
    { vi: "Nhiều biến kết quả: kiểm soát FWER (Bonferroni, Holm) hoặc FDR (Benjamini và Hochberg 1995), hoặc gộp thành một chỉ số định trước (Anderson 2008).", en: "Many outcomes: control the FWER (Bonferroni, Holm) or the FDR (Benjamini and Hochberg 1995), or pre-specify one summary index (Anderson 2008)." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 6 · Kết quả", en: "Part 6 · Results" },
  kick: { vi: "Phần 6", en: "Part 6" }, h: { vi: "Em giỏi, em yếu: <em>ai được lợi</em>?", en: "Strong pupils, weak pupils: <em>who gains</em>?" } },

{ type: "text", chap: { vi: "Phần 6 · Kết quả", en: "Part 6 · Results" }, fig: "results",
  kick: { vi: "Bảng 2 của bài", en: "Table 2 of the paper" },
  h: { vi: "Chia theo điểm làm điểm thi tăng khoảng <em>0,14–0,18 SD</em>", en: "Tracking raised test scores by about <em>0.14–0.18 SD</em>" },
  pts: [
    { vi: "Học sinh nửa dưới cũng được lợi: 0,156 SD (p = 0,04).", en: "Pupils in the bottom half also gained: 0.156 SD (p = 0.04)." },
    { vi: "Tác động còn nguyên một năm sau khi chương trình kết thúc (0,163 SD).", en: "The effect persisted one year after the program ended (0.163 SD)." },
    { vi: "Không bác bỏ được giả thuyết tác động lên phần tư cao nhất và thấp nhất bằng nhau (p = 0,51).", en: "Equal effects for the top and bottom quartiles cannot be rejected (p = 0.51)." }],
  src: { vi: "Hệ số đơn vị độ lệch chuẩn, sai số chuẩn theo cụm trường. Dòng nửa dưới: bài chỉ báo p = 0,04; khoảng tin cậy vẽ theo sai số suy từ p. Nguồn: Bảng 2, cột 1–4.", en: "Coefficients in standard deviations, school-clustered errors. Bottom-half row: the paper reports p = 0.04 only; its interval uses the standard error implied by p. Source: Table 2, columns 1–4." } },

{ type: "text", chap: { vi: "Phần 6 · Kết quả", en: "Part 6 · Results" }, fig: "mechanism",
  kick: { vi: "Cơ chế", en: "Mechanism" },
  h: { vi: "Bạn học hay <em>giáo viên</em>?", en: "Peers or <em>teachers</em>?" },
  pts: [
    { vi: "Bạn học có tác động: ở trường chia ngẫu nhiên, lớp tình cờ có bạn giỏi hơn thì học sinh học khá hơn (0,35, Bảng 4).", en: "Peers matter: in random schools, pupils whose class happened to have stronger peers did better (0.35, Table 4)." },
    { vi: "Nhưng nếu chỉ có hiệu ứng bạn học, nửa dưới phải thiệt. Tại trung vị (hồi quy gián đoạn, Bảng 5), em vào lớp trên và em vào lớp dưới không khác nhau có ý nghĩa.", en: "With peer effects alone, the bottom half should lose. At the median (regression discontinuity, Table 5), pupils placed just above and just below show no significant difference." },
    { vi: "Cách giải thích phù hợp: giáo viên chỉnh mức dạy theo trình độ lớp. Bài không quan sát trực tiếp nội dung giảng dạy.", en: "The interpretation consistent with this: teachers adjust instruction to the level of the class. The paper does not observe teaching content directly." }] },

{ type: "table", chap: { vi: "Phần 6 · Kết quả", en: "Part 6 · Results" },
  kick: { vi: "Giới hạn", en: "Limits" },
  h: { vi: "Kenya có giống <em>Việt Nam</em>?", en: "Does Kenya resemble <em>Vietnam</em>?" },
  cols: [{ vi: "Vấn đề", en: "Issue" }, { vi: "Nội dung", en: "Content" }],
  rows: [
    [{ vi: "Hiệu lực suy rộng", en: "External validity" }, { vi: "Lớp một Kenya khoảng 90 em, chênh lệch trình độ rất lớn; giáo viên thêm là giáo viên hợp đồng; chia lớp chỉ kéo dài 18 tháng, khác lớp chọn cố định nhiều năm", en: "Kenyan grade 1 classes had about 90 pupils with very wide skill gaps; the extra teachers were contract teachers; tracking lasted 18 months, unlike multi-year selective classes" }],
    [{ vi: "Tác động không đồng nhất", en: "Heterogeneity" }, { vi: "Nhóm phân tích phải định trước và có lý do lý thuyết; hồi quy phân vị cho biết phân phối dịch chuyển, không cho tác động lên từng người; rừng nhân quả chỉ để khám phá, cần tách mẫu", en: "Subgroups must be pre-specified with a theoretical reason; quantile regression shifts the distribution, not individual effects; causal forests are exploratory and need sample splitting" }],
    [{ vi: "Deaton và Cartwright (2018)", en: "Deaton and Cartwright (2018)" }, { vi: "Bốc thăm chỉ bảo đảm cân bằng trung bình qua nhiều lần bốc; thử nghiệm cho biết có tác động, chưa cho biết vì sao; hiệu lực suy rộng không do bốc thăm bảo đảm", en: "Balance holds only on average over draws; a trial shows that an effect exists, not why; external validity is not secured by randomization" }],
    [{ vi: "Hàm ý", en: "Implication" }, { vi: "Thử nghiệm đi kèm mô hình cơ chế; giá trị lớn nhất đến từ nhiều thử nghiệm ở nhiều bối cảnh cộng với lý thuyết", en: "Pair trials with a model of the mechanism; the most value comes from many trials in many settings plus theory" }]] },

{ type: "code", chap: { vi: "Phần 7 · Stata", en: "Part 7 · Stata" }, cw: 860,
  kick: { vi: "Phần 7 · Tái lập", en: "Part 7 · Replication" },
  h: { vi: "Do-file <em>thuchanh_buoi3.do</em>", en: "Do-file <em>thuchanh_buoi3.do</em>" },
  code: `use "student_test_data.dta", clear   <span class="c">// 7.022 pupils, 121 schools</span>
summarize totalscore if tracking==0
gen z = (totalscore - r(mean)) / r(sd) <span class="c">// standardize on control</span>
reg attrition tracking, cluster(schoolid)
reg z tracking                         <span class="c">// conventional s.e.</span>
reg z tracking, robust
reg z tracking, cluster(schoolid)      <span class="c">// clustered s.e.</span>
global X "girl agetest etpteacher bottomhalf ///
   bottomquarter secondquarter thirdquarter realpercentile"
reg z tracking $X, cluster(schoolid)
reg z tracking c.tracking#c.bottomhalf $X, cluster(schoolid)
lincom tracking + c.tracking#c.bottomhalf
loneway z schoolid                     <span class="c">// intra-cluster rho</span>`,
  pts: [
    { vi: "Không biến kiểm soát: bài 0,139 (0,078), tái lập 0,140 (0,078), N = 5.795.", en: "No controls: paper 0.139 (0.078), replication 0.140 (0.078), N = 5,795." },
    { vi: "Có biến kiểm soát: bài 0,176 (0,077), tái lập 0,174; mẫu tái lập ít hơn 10 quan sát.", en: "With controls: paper 0.176 (0.077), replication 0.174; the replication sample has 10 fewer observations." },
    { vi: "Nửa dưới: bài 0,156 (p = 0,038), tái lập 0,153 (p = 0,043).", en: "Bottom half: paper 0.156 (p = 0.038), replication 0.153 (p = 0.043)." },
    { vi: "Bài tập: tìm 10 quan sát thiếu; tách điểm toán và đọc; tính số cụm cần để MDE = 0,2 SD cho đề tài của mình.", en: "Exercises: find the 10 missing observations; split math and literacy; compute the clusters needed for MDE = 0.2 SD in your own design." }] },

{ type: "take", dark: true, chap: { vi: "Khép lại", en: "Wrap-up" },
  kick: { vi: "Ghi nhớ", en: "Takeaways" }, h: { vi: "Năm thông điệp của Buổi 3", en: "Five messages from Session 3" },
  items: [
    { vi: "Bốc thăm loại bỏ thiên lệch chọn nhờ thiết kế; nó không tự bảo đảm không lan tỏa, đo lường như nhau, hao hụt không lệch và tuân thủ.", en: "Randomization removes selection bias by design; it does not by itself rule out spillovers, unequal measurement, differential attrition or non-compliance." },
    { vi: "Chọn đơn vị bốc thăm theo cấp triển khai và phạm vi lan tỏa; phân tầng, giai thừa và theo đợt làm thiết kế mạnh hơn, khả thi hơn.", en: "Choose the unit of randomization by the level of delivery and the reach of spillovers; stratified, factorial and phase-in designs add precision and feasibility." },
    { vi: "Với thử nghiệm theo cụm, sức mạnh thống kê phụ thuộc số cụm; tính MDE trước khi thu thập dữ liệu.", en: "In cluster trials, power depends on the number of clusters; compute the MDE before collecting data." },
    { vi: "Báo cáo ITT làm kết quả chính; tính sai số theo cụm ở cấp bốc thăm; dùng phép hoán vị khi ít cụm.", en: "Report ITT as the main result; cluster errors at the level of randomization; use permutation inference with few clusters." },
    { vi: "Nhóm phân tích không đồng nhất phải định trước; hiệu lực suy rộng phải lập luận bằng cơ chế.", en: "Heterogeneity subgroups are pre-specified; external validity rests on an argument about mechanisms." }] },

{ type: "end", dark: true, chap: { vi: "Đọc thêm", en: "Further reading" },
  kick: { vi: "Ví dụ đi sâu", en: "Deep dive" },
  h: { vi: "Bài trình bày đầy đủ về Duflo, Dupas và Kremer (2011)", en: "The full presentation of Duflo, Dupas and Kremer (2011)" },
  lead: { vi: "Chuẩn bị cho Buổi 4: Gertler và cộng sự (2016), chương 5; Angrist và Pischke (2015), Mastering ’Metrics, chương 3.", en: "For Session 4: Gertler et al. (2016), chapter 5; Angrist and Pischke (2015), Mastering ’Metrics, chapter 3." },
  links: [[{ vi: "../papers/duflo-dupas-kremer-2011.html", en: "../papers/duflo-dupas-kremer-2011-en.html" }, { vi: "Mở bài trình bày paper →", en: "Open the paper presentation →" }],
    [{ vi: "buoi-04.html", en: "buoi-04.html" }, { vi: "Buổi 4 →", en: "Session 4 →" }]] }
]};

/* ---------------- figures ---------------- */
window.FIGINIT = function(){
const { T, F, SG, el, tx, clear, C, h, svgIn, arrowDefs, bars, hbars, forest, seg } = H;

FIG.advice = (box) => { const c = C(), s = svgIn(box, "0 0 720 660");
  const col = (x, ttl, sub, lines, k) => { el("rect", { x, y: 40, width: 330, height: 560, rx: 16, fill: k ? "#f8ece6" : "#eef2f4", stroke: k ? c.ac : "#5d7a8a", "stroke-width": 2 }, s);
    tx(s, x + 165, 96, ttl, { "text-anchor": "middle", "font-size": 24, "font-weight": 700, fill: k ? c.ac : "#3f5f70", "font-family": "Newsreader, serif" });
    tx(s, x + 165, 128, sub, { "text-anchor": "middle", "font-size": 16, fill: c.ink3 });
    lines.forEach((l, i) => { const words = l.split(" "), out = []; let cur = ""; words.forEach(w => { if ((cur + " " + w).trim().length > 26) { out.push(cur.trim()); cur = w; } else cur += " " + w; }); if (cur.trim()) out.push(cur.trim());
      out.forEach((o, j) => tx(s, x + 30, 190 + i * 130 + j * 26, o, { "font-size": 18, fill: c.ink2 })); });
    for (let i = 0; i < 12; i++) el("circle", { cx: x + 48 + (i % 6) * 47, cy: 560 + Math.floor(i / 6) * 0 - (i >= 6 ? 34 : 0), r: 12, fill: k ? (i < 6 ? c.ac : "#e3b6a6") : (i % 2 ? c.ac : "#e3b6a6"), opacity: .9 }, s); };
  col(20, T({ vi: "Học cùng bạn giỏi", en: "Learn with strong peers" }), T({ vi: "hiệu ứng bạn học", en: "peer effects" }),
    [T({ vi: "Bạn giỏi kéo con lên: hỏi bài, thi đua, nề nếp chung.", en: "Strong classmates pull a child up: questions, competition, shared habits." }),
     T({ vi: "Dồn trò yếu vào một lớp thì lớp ấy càng khó khá lên.", en: "Grouping weak pupils together makes that class harder to lift." }),
     T({ vi: "Dự báo: chia lớp làm hại học sinh yếu.", en: "Prediction: tracking hurts weak pupils." })], false);
  col(370, T({ vi: "Học đúng trình độ", en: "Learn at the right level" }), T({ vi: "cách dạy", en: "instruction" }),
    [T({ vi: "Lớp đồng đều thì thầy cô dạy đúng tầm, không ai bị bỏ lại.", en: "A homogeneous class lets the teacher pitch lessons at the right level." }),
     T({ vi: "Lớp trộn thì thầy cô thường dạy vừa cho một nhóm.", en: "In a mixed class teachers often teach to one group." }),
     T({ vi: "Dự báo: chia lớp có thể giúp cả hai nhóm.", en: "Prediction: tracking can help both groups." })], true);
  const m = box.closest(".scene").querySelector("[data-msg]"); if (m) m.innerHTML = T({ vi: "Cả hai lập luận đều hợp lý. Câu hỏi là lập luận nào mạnh hơn, với học sinh nào.", en: "Both arguments are plausible. The question is which one dominates, and for which pupils." }); };

FIG.design = (box) => { const c = C(), s = svgIn(box, "0 0 720 640"); arrowDefs(s, "da3", c.ink3);
  const node = (x, y, w, hh, t1, t2, f, st) => { el("rect", { x: x - w / 2, y, width: w, height: hh, rx: 12, fill: f, stroke: st, "stroke-width": 2 }, s);
    tx(s, x, y + (t2 ? 30 : hh / 2 + 6), t1, { "text-anchor": "middle", "font-size": 19, "font-weight": 700, fill: c.ink }); if (t2) tx(s, x, y + 54, t2, { "text-anchor": "middle", "font-size": 15, fill: c.ink2 }); };
  const ar = (x1, y1, x2, y2) => el("path", { d: `M${x1} ${y1} L${x2} ${y2}`, stroke: c.ink3, "stroke-width": 2.5, "marker-end": "url(#da3)" }, s);
  node(360, 20, 330, 70, T({ vi: "121 trường", en: "121 schools" }), T({ vi: "mỗi trường một lớp 1, khoảng 90 em", en: "one grade 1 class each, about 90 pupils" }), "#fff", c.ink3);
  ar(300, 92, 190, 160); ar(420, 92, 530, 160);
  tx(s, 360, 140, T({ vi: "bốc thăm lần 1", en: "lottery 1" }), { "text-anchor": "middle", "font-size": 15, fill: c.ac, "font-weight": 700 });
  node(180, 165, 300, 74, T({ vi: "61 trường chia ngẫu nhiên", en: "61 random-split schools" }), T({ vi: "hai lớp trộn trình độ", en: "two mixed classes" }), "#eef2f4", "#5d7a8a");
  node(540, 165, 300, 74, T({ vi: "60 trường chia theo điểm", en: "60 tracking schools" }), T({ vi: "nửa trên / nửa dưới", en: "top half / bottom half" }), "#f8ece6", c.ac);
  [[100, "#9ab0bd"], [260, "#9ab0bd"], [460, c.ac], [620, "#e3b6a6"]].forEach(([x, f], i) => { ar(i < 2 ? 180 : 540, 241, x, 300);
    el("rect", { x: x - 66, y: 304, width: 132, height: 110, rx: 10, fill: "#fff", stroke: f, "stroke-width": 2 }, s);
    for (let k = 0; k < 12; k++) el("circle", { cx: x - 44 + (k % 4) * 29, cy: 330 + Math.floor(k / 4) * 28, r: 9, fill: i < 2 ? (k % 2 ? c.ac : "#e3b6a6") : f }, s); });
  tx(s, 360, 460, T({ vi: "bốc thăm lần 2: lớp nào do giáo viên hợp đồng dạy", en: "lottery 2: which class gets the contract teacher" }), { "text-anchor": "middle", "font-size": 16, fill: c.ac, "font-weight": 700 });
  [[90, "2005"], [360, T({ vi: "18 tháng", en: "18 months" })], [630, "11/2007"]].forEach(([x, l], i) => { el("circle", { cx: x, cy: 540, r: 9, fill: i === 1 ? c.ac : c.ink3 }, s); tx(s, x, 576, l, { "text-anchor": "middle", "font-size": 16, fill: c.ink, "font-weight": 600 }); });
  el("line", { x1: 90, x2: 630, y1: 540, y2: 540, stroke: c.ink3, "stroke-width": 2 }, s);
  tx(s, 90, 600, T({ vi: "tách lớp", en: "classes split" }), { "text-anchor": "middle", "font-size": 14, fill: c.ink3 });
  tx(s, 360, 600, T({ vi: "kiểm tra chuẩn hóa, 60 em/trường", en: "standardized test, 60 pupils per school" }), { "text-anchor": "middle", "font-size": 14, fill: c.ink3 });
  tx(s, 630, 600, T({ vi: "kiểm tra lại", en: "follow-up test" }), { "text-anchor": "middle", "font-size": 14, fill: c.ink3 }); };

FIG.decomp = (box, sc) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px";
  const s = svgIn(box, "0 0 720 560"); s.style.height = "88%"; const msg = sc.querySelector("[data-msg]");
  const draw = m => { clear(s); const T0 = 60, B = 420, Y = v => B - v / .55 * (B - T0);
    tx(s, 10, 30, T({ vi: "Minh họa: chênh lệch điểm quan sát được (đơn vị SD)", en: "Illustration: observed score gap (SD units)" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
    const att = .15, sel = m === "obs" ? .35 : 0, X0 = 230, w = 170;
    el("rect", { x: X0, y: Y(att), width: w, height: B - Y(att), fill: c.ac, rx: 4, class: "grow" }, s);
    tx(s, X0 + w / 2, (Y(att) + B) / 2 + 6, "ATT", { "text-anchor": "middle", "font-size": 20, fill: "#fff", "font-weight": 700 });
    if (sel > 0) { el("rect", { x: X0, y: Y(att + sel), width: w, height: Y(att) - Y(att + sel), fill: "#c7c0b0", rx: 4, class: "fadein" }, s);
      tx(s, X0 + w / 2, (Y(att + sel) + Y(att)) / 2 + 6, T({ vi: "thiên lệch chọn", en: "selection bias" }), { "text-anchor": "middle", "font-size": 18, fill: c.ink, "font-weight": 700 }); }
    el("line", { x1: 120, x2: 600, y1: B, y2: B, stroke: c.ink, "stroke-width": 2 }, s);
    tx(s, X0 + w + 24, Y(att + sel) + 6, (m === "obs" ? T({ vi: "so sánh thô", en: "naive gap" }) : T({ vi: "so sánh hai nhóm bốc thăm", en: "gap between lottery arms" })), { "font-size": 18, fill: c.ink, "font-weight": 600 });
    tx(s, 360, 480, m === "obs" ? T({ vi: "Trường tự chọn chia lớp vốn có thể khác (giàu hơn, giáo viên tốt hơn).", en: "Schools that choose tracking may differ already (richer, better staffed)." }) : T({ vi: "Bốc thăm: E[Y(0)|D=1] = E[Y(0)|D=0], phần xám bằng 0.", en: "Lottery: E[Y(0)|D=1] = E[Y(0)|D=0], the grey part is zero." }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2 });
    tx(s, 360, 510, T({ vi: "Số trong hình là minh họa, không phải ước lượng.", en: "Numbers in the figure are illustrative, not estimates." }), { "text-anchor": "middle", "font-size": 14, fill: c.ink3 });
    if (msg) msg.innerHTML = m === "obs" ? T({ vi: "Nếu trường tự quyết chia lớp, phần thiên lệch có thể lớn hơn chính tác động.", en: "If schools choose to track, the bias term can exceed the effect itself." }) : T({ vi: "Khi máy tính quyết định, chênh lệch giữa hai nhóm chỉ còn tác động cộng nhiễu do may rủi.", en: "When a computer decides, the gap between arms is the effect plus chance noise." }); };
  seg(ctl, [["obs", { vi: "Trường tự chọn", en: "Schools self-select" }], ["rct", { vi: "Bốc thăm", en: "Lottery" }]], draw, "obs"); draw("obs"); };

FIG.factorial = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  const X0 = 170, Y0 = 110, W = 250, Hh = 190;
  tx(s, X0 + W, 60, T({ vi: "Loại giáo viên (T₂)", en: "Teacher type (T₂)" }), { "text-anchor": "middle", "font-size": 18, fill: c.ink3, "font-weight": 600 });
  [T({ vi: "Biên chế", en: "Civil service" }), T({ vi: "Hợp đồng", en: "Contract" })].forEach((l, i) => tx(s, X0 + W * i + W / 2, 95, l, { "text-anchor": "middle", "font-size": 18, fill: c.ink, "font-weight": 600 }));
  [T({ vi: "Chia ngẫu nhiên", en: "Random split" }), T({ vi: "Chia theo điểm", en: "Tracking" })].forEach((l, i) => tx(s, X0 - 14, Y0 + Hh * i + Hh / 2 + 6, l, { "text-anchor": "end", "font-size": 18, fill: c.ink, "font-weight": 600 }));
  tx(s, 20, 70, T({ vi: "Cách chia (T₁)", en: "Split (T₁)" }), { "font-size": 18, fill: c.ink3, "font-weight": 600 });
  const cells = [[T({ vi: "Đối chứng", en: "Control" }), "α", "#fff"], [T({ vi: "Chỉ đổi giáo viên", en: "Teacher only" }), "α + β₂", "#f3e3db"], [T({ vi: "Chỉ đổi cách chia", en: "Tracking only" }), "α + β₁", "#f3e3db"], [T({ vi: "Đổi cả hai", en: "Both" }), "α + β₁ + β₂ + β₃", "#ebcdbf"]];
  cells.forEach((cl, i) => { const x = X0 + (i % 2) * W, y = Y0 + Math.floor(i / 2) * Hh;
    el("rect", { x: x + 4, y: y + 4, width: W - 8, height: Hh - 8, rx: 12, fill: cl[2], stroke: c.ac, "stroke-width": 1.5 }, s);
    tx(s, x + W / 2, y + 80, cl[0], { "text-anchor": "middle", "font-size": 20, fill: c.ink, "font-weight": 700 });
    tx(s, x + W / 2, y + 118, cl[1], { "text-anchor": "middle", "font-size": 22, fill: c.ac, "font-family": "Newsreader, serif", "font-weight": 600 }); });
  el("rect", { x: 20, y: 520, width: 680, height: 96, rx: 12, fill: "#1d2328" }, s);
  tx(s, 40, 556, T({ vi: "Kenya, sau 18 tháng (đơn vị SD):", en: "Kenya after 18 months (SD units):" }), { "font-size": 18, fill: "#e3a35a", "font-weight": 700 });
  tx(s, 40, 590, T({ vi: "học với giáo viên hợp đồng +0,18, ngang tác động của chia lớp theo điểm", en: "contract teacher +0.18, about the same as the tracking effect" }), { "font-size": 18, fill: "#f1ede3" }); };

FIG.mde = (box, sc) => { const c = C(); const st = { J: 121, m: 47.9, r: .166 };
  const ctl = h("div", "", null, box); ctl.style.cssText = "padding:4px 10px";
  const mk = (k, lab, mn, mx, stp) => { const row = h("label", "ctl ix", `<span style="width:230px">${T(lab)}</span><input type="range" min="${mn}" max="${mx}" step="${stp}" value="${st[k]}"><span class="v"></span>`, ctl);
    const inp = row.querySelector("input"), v = row.querySelector(".v"); const upd = () => { st[k] = +inp.value; v.textContent = k === "r" ? F(st[k], 3) : F(st[k], k === "m" ? 1 : 0); draw(); };
    inp.oninput = upd; v.textContent = k === "r" ? F(st[k], 3) : F(st[k], k === "m" ? 1 : 0); };
  mk("J", { vi: "Số trường (cụm)", en: "Schools (clusters)" }, 20, 400, 1); mk("m", { vi: "Học sinh mỗi trường", en: "Pupils per school" }, 5, 200, .1); mk("r", { vi: "Tương quan trong cụm ρ", en: "Intra-cluster correlation ρ" }, 0, .5, .001);
  const rb = h("button", "btn ghost ix", T({ vi: "Về số liệu Kenya", en: "Reset to Kenya" }), ctl); rb.style.marginTop = "8px";
  rb.onclick = e => { e.stopPropagation(); st.J = 121; st.m = 47.9; st.r = .166; const ins = ctl.querySelectorAll("input"); ins[0].value = 121; ins[1].value = 47.9; ins[2].value = .166; ins.forEach(i => i.dispatchEvent(new Event("input"))); };
  const s = svgIn(box, "0 0 720 400"); s.style.height = "60%";
  const mde = (J, m, r) => { const D = 1 + (m - 1) * r, N = J * m; return 2.8 * Math.sqrt(D / (N * .25)); };
  function draw() { clear(s); const L = 80, R = 690, T0 = 30, B = 300, X = j => L + (j - 20) / 380 * (R - L), Y = v => B - Math.min(v, .8) / .8 * (B - T0);
    H.hgrid(s, Y, [0, .2, .4, .6, .8], L, R, v => F(v, 1)); [20, 100, 200, 300, 400].forEach(j => tx(s, X(j), B + 24, j, { "text-anchor": "middle", "font-size": 14, fill: c.ink3 }));
    tx(s, (L + R) / 2, B + 48, T({ vi: "số trường", en: "number of schools" }), { "text-anchor": "middle", "font-size": 15, fill: c.ink3 });
    let d = ""; for (let j = 20; j <= 400; j += 4) d += (j === 20 ? "M" : "L") + X(j) + " " + Y(mde(j, st.m, st.r));
    el("path", { d, fill: "none", stroke: c.ac, "stroke-width": 3.5 }, s);
    el("line", { x1: L, x2: R, y1: Y(.2), y2: Y(.2), stroke: c.ink3, "stroke-dasharray": "5 6" }, s); tx(s, R, Y(.2) - 8, T({ vi: "MDE = 0,2 SD", en: "MDE = 0.2 SD" }), { "text-anchor": "end", "font-size": 14, fill: c.ink3 });
    const v = mde(st.J, st.m, st.r), Dv = 1 + (st.m - 1) * st.r, Neff = st.J * st.m / Dv;
    el("circle", { cx: X(st.J), cy: Y(v), r: 9, fill: c.ac, stroke: "#fff", "stroke-width": 3 }, s);
    const g = el("g", {}, s); el("rect", { x: 380, y: 30, width: 310, height: 112, rx: 10, fill: "#1d2328" }, g);
    tx(g, 398, 62, `MDE = ${F(v, 3)} SD`, { "font-size": 22, fill: "#e3a35a", "font-weight": 700 });
    tx(g, 398, 92, `Deff = ${F(Dv, 1)}`, { "font-size": 17, fill: "#f1ede3" });
    tx(g, 398, 120, T({ vi: "cỡ mẫu hiệu dụng ≈ ", en: "effective n ≈ " }) + F(Neff, 0), { "font-size": 17, fill: "#f1ede3" });
    const m = sc.querySelector("[data-msg]"); if (m) m.innerHTML = T({ vi: `Kenya: MDE ≈ 0,22. Gấp đôi số trường (242) đưa MDE về 0,15; gấp đôi học sinh mỗi trường (96) chỉ đưa về 0,21.`, en: `Kenya: MDE ≈ 0.22. Doubling schools to 242 brings it to 0.15; doubling pupils per school to 96 only to 0.21.` }); }
  draw(); };

FIG.inference = (box) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const draw = m => { clear(s);
    if (m === "se") { bars(s, { title: T({ vi: "Sai số chuẩn của cùng hệ số 0,140", en: "Standard error of the same coefficient, 0.140" }), lo: 0, hi: .1, ticks: [0, .025, .05, .075, .1], fmt: v => F(v, 3), y0: 70, y1: 400,
        items: [{ lab: T({ vi: "Thông thường", en: "Conventional" }), sub: "p < 0.001", v: .027, col: "#c7c0b0" }, { lab: "Robust", sub: "p < 0.001", v: .027, col: "#c7c0b0" }, { lab: T({ vi: "Cụm theo trường", en: "Clustered by school" }), sub: T({ vi: "p = 0,076", en: "p = 0.076" }), v: .078, col: c.ac }], valFmt: v => F(v, 3) });
      tx(s, 360, 520, T({ vi: "Phép hoán vị, bốc thăm lại trường 2.000 lần: p = 0,078", en: "Permutation, re-drawing schools 2,000 times: p = 0.078" }), { "text-anchor": "middle", "font-size": 17, fill: c.ink, "font-weight": 600 }); }
    else { const L = 90, R = 690, T0 = 70, B = 420, X = k => L + (k - 1) / 19 * (R - L), Y = v => B - v * (B - T0);
      tx(s, 10, 30, T({ vi: "Xác suất có ít nhất một kết quả có ý nghĩa ở mức 5% khi không có tác động nào", en: "Probability of at least one result significant at 5% when no effect exists" }), { "font-size": 17, fill: c.ink, "font-weight": 600 });
      H.hgrid(s, Y, [0, .25, .5, .75, 1], L, R, v => F(v * 100, 0) + "%"); [1, 5, 10, 15, 20].forEach(k => tx(s, X(k), B + 24, k, { "text-anchor": "middle", "font-size": 14, fill: c.ink3 }));
      tx(s, (L + R) / 2, B + 50, T({ vi: "số giả thuyết độc lập K", en: "number of independent hypotheses K" }), { "text-anchor": "middle", "font-size": 15, fill: c.ink3 });
      let d = ""; for (let k = 1; k <= 20; k++) d += (k === 1 ? "M" : "L") + X(k) + " " + Y(1 - Math.pow(.95, k)); el("path", { d, fill: "none", stroke: c.ac, "stroke-width": 3.5 }, s);
      [5, 10, 20].forEach(k => { const v = 1 - Math.pow(.95, k); el("circle", { cx: X(k), cy: Y(v), r: 8, fill: c.ac }, s); tx(s, X(k), Y(v) - 16, F(v * 100, 0) + "%", { "text-anchor": "middle", "font-size": 17, fill: c.ink, "font-weight": 700 }); }); } };
  seg(ctl, [["se", { vi: "Sai số theo cụm", en: "Clustered errors" }], ["mt", { vi: "Nhiều giả thuyết", en: "Many hypotheses" }]], draw, "se"); draw("se"); };

FIG.results = (box) => { const s = svgIn(box, "0 0 720 600"), c = C();
  tx(s, 10, 30, T({ vi: "Tác động của chia lớp theo điểm (SD), khoảng tin cậy 95%", en: "Effect of tracking (SD), 95% confidence intervals" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
  forest(s, [
    [T({ vi: "Không biến kiểm soát", en: "No controls" }), .139, .078, T({ vi: "N = 5.795", en: "N = 5,795" })],
    [T({ vi: "Có biến kiểm soát", en: "With controls" }), .176, .077, T({ vi: "tuổi, giới, điểm đầu vào, loại giáo viên", en: "age, gender, baseline score, teacher type" })],
    [T({ vi: "Học sinh nửa dưới", en: "Bottom-half pupils" }), .156, .076, T({ vi: "p = 0,04", en: "p = 0.04" })],
    [T({ vi: "Một năm sau khi kết thúc", en: "One year after the end" }), .163, .069, ""],
    [T({ vi: "Giáo viên hợp đồng (so sánh)", en: "Contract teacher (comparison)" }), .181, .038, T({ vi: "tác động của thiết kế giai thừa", en: "factorial arm" }), "#6b6f72"]],
    { L: 290, R: 700, T: 80, rh: 80, lo: -.1, hi: .4, ticks: [-.1, 0, .1, .2, .3, .4], fs: 17 }); };

FIG.mechanism = (box) => { const s = svgIn(box, "0 0 720 600"), c = C();
  hbars(s, { title: T({ vi: "Kiểm tra đột xuất: giáo viên có mặt và đang dạy (%)", en: "Spot checks: teacher present and teaching (%)" }), lo: 0, hi: 100, ticks: [0, 25, 50, 75, 100], L: 300, R: 680, T: 80, rh: 70,
    items: [{ lab: T({ vi: "Giáo viên hợp đồng", en: "Contract teachers" }), v: 74, col: c.ac }, { lab: T({ vi: "Giáo viên biên chế", en: "Civil-service teachers" }), v: 45, col: "#9a8f7c" }], valFmt: v => F(v, 0) + "%" });
  el("rect", { x: 20, y: 330, width: 680, height: 240, rx: 12, fill: "#f8ece6" }, s);
  [[T({ vi: "Trường chia theo điểm: giáo viên có mặt và dạy nhiều hơn", en: "Tracking schools: teachers present and teaching more often" }), T({ vi: "+9,6 điểm % (khoảng 19%)", en: "+9.6 pp (about 19%)" })],
   [T({ vi: "Giáo viên biên chế được xếp lớp trên", en: "Civil-service teachers assigned the top class" }), T({ vi: "+11 điểm %", en: "+11 pp" })],
   [T({ vi: "Giáo viên biên chế được xếp lớp dưới", en: "Civil-service teachers assigned the bottom class" }), T({ vi: "không tăng", en: "no increase" })]].forEach((r, i) => {
    tx(s, 40, 376 + i * 70, r[0], { "font-size": 17, fill: c.ink2 }); tx(s, 40, 402 + i * 70, r[1], { "font-size": 19, fill: c.ac, "font-weight": 700 }); }); };
};
