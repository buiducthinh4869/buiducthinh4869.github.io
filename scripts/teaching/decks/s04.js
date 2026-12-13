window.DECK = {
n: 4, accent: "#2f6b4f", accentL: "#d3e5da", accentXL: "#eaf3ed", accent2: "#e2b35b",
title: { vi: "Khuyến khích ngẫu nhiên và biến công cụ", en: "Random encouragement and instrumental variables" },
lead: { vi: "Năm 2008, bang Oregon bốc thăm 10.000 chỗ Medicaid cho gần 90.000 người đăng ký. Lá thăm chỉ quyết định ai được mời nộp đơn; nhờ biến công cụ, nó cho biết tấm thẻ bảo hiểm làm gì cho người tuân thủ.",
  en: "In 2008 Oregon drew lots for 10,000 Medicaid places among almost 90,000 applicants. The lottery only decided who could apply; with instrumental variables it reveals what the insurance card does for compliers." },
slides: [
{ type: "title", chap: "" },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Mở đầu · Câu chuyện ở Oregon", en: "Opening · A story from Oregon" },
  h: { vi: "Có bảo hiểm y tế thì <em>khỏe hơn</em>?", en: "Does health insurance make people <em>healthier</em>?" },
  pts: [
    { vi: "Người có bảo hiểm và người không có bảo hiểm khác nhau từ trước: người tự mua thường đang ốm hoặc lo sắp ốm; người được cấp thẻ thường nghèo hơn; người có việc chính thức có bảo hiểm qua chủ và thu nhập cao hơn.", en: "Insured and uninsured people differ beforehand: voluntary buyers are often sick or expect to be; those given cards are often poorer; formal workers get insurance through employers and earn more." },
    { vi: "So sánh thô có thể cho thấy người có bảo hiểm ốm hơn. Điều ấy không có nghĩa bảo hiểm làm người ta ốm.", en: "A naive comparison can show the insured as sicker. That does not mean insurance makes people sick." },
    { vi: "Oregon 2008: chương trình OHP Standard (Medicaid cho người trưởng thành thu nhập dưới chuẩn nghèo) có tiền cho thêm 10.000 chỗ. 89.824 người ghi tên trong 5 tuần; cầu gấp gần 9 lần cung, nên bang bốc thăm.", en: "Oregon 2008: OHP Standard (Medicaid for low-income adults) had funds for 10,000 more places. 89,824 people signed up in five weeks; demand was almost nine times supply, so the state held a lottery." }],
  src: { vi: "Finkelstein và cộng sự (2012), Quarterly Journal of Economics 127(3): 1057–1106, mục II.", en: "Finkelstein et al. (2012), Quarterly Journal of Economics 127(3): 1057–1106, Section II." } },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" }, fig: "flow",
  kick: { vi: "Thiết kế", en: "Design" },
  h: { vi: "Trúng thăm <em>chưa phải</em> là có bảo hiểm", en: "Winning the lottery is <em>not</em> being insured" },
  pts: [
    { vi: "Tám đợt bốc thăm, tháng 3–9/2008. Trúng thăm là trúng quyền nộp đơn cho mình và mọi người trong hộ.", en: "Eight draws, March–September 2008. A win gives the right to apply, for oneself and everyone in the household." },
    { vi: "Trong 29.834 người trúng thăm, 60,8% gửi đơn và 29,2% được duyệt; người bị loại chủ yếu vì thu nhập quý gần nhất vượt chuẩn nghèo.", en: "Of 29,834 winners, 60.8% returned an application and 29.2% were approved; most rejections came from recent income above the poverty line." },
    { vi: "Ở phía không trúng thăm, khoảng 14% vẫn có Medicaid qua nhánh OHP Plus (mang thai, khuyết tật).", en: "Among losers, about 14% still obtained Medicaid through OHP Plus (pregnancy, disability)." },
    { vi: "Kế hoạch phân tích được lưu công khai trước khi xem kết quả; dữ liệu hành chính, khảo sát qua thư sau 12 tháng (23.741 người) và khám trực tiếp ở Portland sau 2 năm.", en: "The analysis plan was archived before outcomes were seen; data come from administrative records, a 12-month mail survey (23,741 respondents) and in-person exams in Portland after two years." }] },

{ type: "poll", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Bỏ phiếu trước khi xem dữ liệu", en: "Vote before seeing the data" },
  h: { vi: "Anh chị dự đoán thế nào?", en: "What is your prediction?" },
  q: { vi: "Sau khoảng một năm, so với người không có Medicaid, người nhờ trúng thăm mà có Medicaid (dùng dịch vụ / gánh nặng tài chính / sức khỏe tự đánh giá):", en: "After about a year, compared with those without Medicaid, people who gained Medicaid through the lottery show (service use / financial strain / self-rated health):" },
  opts: [["A", { vi: "Tăng / Giảm / Không đổi", en: "Up / Down / Unchanged" }], ["B", { vi: "Tăng / Giảm / Tốt hơn", en: "Up / Down / Better" }], ["C", { vi: "Không đổi / Không đổi / Không đổi", en: "Unchanged / Unchanged / Unchanged" }], ["D", { vi: "Giảm cấp cứu, tăng khám thường / Giảm / Tốt hơn", en: "Fewer ER visits, more routine care / Down / Better" }]],
  ans: "B",
  reveal: { vi: "<b>Đáp án B.</b> Phương án D, có thẻ thì bớt vào cấp cứu, không được dữ liệu ủng hộ: năm đầu không thấy thay đổi có ý nghĩa; dữ liệu bệnh viện Portland sau đó cho thấy cấp cứu tăng 40% (Taubman và cộng sự 2014, Science).", en: "<b>Answer B.</b> Option D, fewer ER visits with insurance, is not supported: no significant change in year one, and later Portland hospital records show ER visits up 40% (Taubman et al. 2014, Science)." } },

{ type: "sec", dark: true, chap: { vi: "Phần 1 · So sánh thô", en: "Part 1 · Naive comparison" },
  kick: { vi: "Phần 1", en: "Part 1" }, h: { vi: "Vì sao không so <em>người có thẻ</em> với người không có thẻ", en: "Why not compare <em>card holders</em> with everyone else" },
  lead: { vi: "Người gửi đơn và được duyệt nghèo hơn và có thể ốm hơn. Phần thiên lệch chọn nhiều khả năng âm khi kết quả là sức khỏe.", en: "Those who applied and were approved are poorer and possibly sicker. Selection bias is likely negative when the outcome is health." } },

{ type: "text", chap: { vi: "Phần 1 · So sánh thô", en: "Part 1 · Naive comparison" }, fig: "naive",
  kick: { vi: "Dữ liệu thật, mẫu khảo sát 12 tháng", en: "Real data, 12-month survey sample" },
  h: { vi: "Cùng dữ liệu, <em>hai câu chuyện</em>", en: "Same data, <em>two stories</em>" },
  pts: [
    { vi: "So sánh thô: hồi quy kết quả theo D, kiểm soát cỡ hộ và đợt khảo sát, có trọng số, sai số chuẩn theo hộ.", en: "Naive comparison: regress the outcome on D, controlling for household size and survey wave, weighted, errors clustered by household." },
    { vi: "Nhìn so sánh thô, Medicaid không làm ai khỏe hơn và làm người ta trầm cảm hơn. Ước lượng dựa vào bốc thăm cho điều ngược lại.", en: "On the naive numbers, Medicaid improves nobody's health and raises depression. The lottery-based estimates indicate the opposite." },
    { vi: "Thêm biến kiểm soát chỉ chặn được phần đo được của bệnh nền và động cơ. Câu hỏi đúng: sau khi kiểm soát, còn yếu tố không đo được nào tác động lên cả D và Y?", en: "Adding controls blocks only the measured part of health and motivation. The right question: after controls, does anything unmeasured still drive both D and Y?" }],
  src: { vi: "Tính từ thuchanh_buoi4.do trên dữ liệu công khai OHIE.", en: "Computed with thuchanh_buoi4.do on the public OHIE data." } },

{ type: "sec", dark: true, chap: { vi: "Phần 2 · Khuyến khích ngẫu nhiên", en: "Part 2 · Encouragement" },
  kick: { vi: "Phần 2", en: "Part 2" }, h: { vi: "Không bốc thăm được can thiệp thì bốc thăm <em>lời mời</em>", en: "If treatment cannot be randomized, randomize the <em>invitation</em>" },
  lead: { vi: "Z = được khuyến khích (trúng thăm), D = thực sự nhận can thiệp (có Medicaid), Y = kết quả. Trong RCT Z = D; ở đây Z ≠ D.", en: "Z = encouraged (won the lottery), D = actually treated (has Medicaid), Y = outcome. In an RCT Z = D; here Z ≠ D." } },

{ type: "text", chap: { vi: "Phần 2 · Khuyến khích ngẫu nhiên", en: "Part 2 · Encouragement" }, fig: "types",
  kick: { vi: "Bốn nhóm tuân thủ", en: "Four compliance types" },
  h: { vi: "Ai đổi hành vi <em>vì lá thăm</em>?", en: "Whose behavior changes <em>because of the lottery</em>?" },
  pts: [
    { vi: "<b>Luôn tham gia</b>: có Medicaid dù trượt thăm. <b>Không bao giờ</b>: trúng nhưng không gửi đơn hoặc bị loại. <b>Tuân thủ</b>: có Medicaid khi và chỉ khi trúng. <b>Làm ngược</b>: trúng lại không có, trượt lại có.", en: "<b>Always-takers</b>: on Medicaid even after losing. <b>Never-takers</b>: won but did not apply or were rejected. <b>Compliers</b>: on Medicaid if and only if they won. <b>Defiers</b>: the reverse." },
    { vi: "Giả định đơn điệu: không có người làm ngược. Ở Oregon khó hình dung ai vì trúng thăm mà mất Medicaid.", en: "Monotonicity: no defiers. In Oregon it is hard to imagine anyone losing Medicaid because they won." },
    { vi: "Không chỉ ra được ai là người tuân thủ, nhưng tính được đặc điểm trung bình của nhóm (Abadie 2003): người tuân thủ lớn tuổi hơn, sức khỏe kém hơn, địa vị kinh tế xã hội thấp hơn.", en: "Individual compliers cannot be identified, but their average traits can (Abadie 2003): compliers are older, in worse health and of lower socioeconomic status." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 3 · ITT và LATE", en: "Part 3 · ITT and LATE" },
  kick: { vi: "Phần 3", en: "Part 3" }, h: { vi: "29% trúng thăm có thẻ: <em>ba con số</em> phải báo cáo cùng nhau", en: "29% of winners got a card: <em>three numbers</em> to report together" } },

{ type: "text", chap: { vi: "Phần 3 · ITT và LATE", en: "Part 3 · ITT and LATE" }, fig: "wald",
  kick: { vi: "Ước lượng Wald · lập luận Bloom (1984)", en: "The Wald estimator · Bloom's (1984) argument" },
  h: { vi: "LATE = ITT / <em>bước một</em>", en: "LATE = ITT / <em>first stage</em>" },
  pts: [
    { vi: "<b>ITT</b> (dạng rút gọn): E[Y | Z=1] − E[Y | Z=0]. <b>Bước một</b>: E[D | Z=1] − E[D | Z=0].", en: "<b>ITT</b> (reduced form): E[Y | Z=1] − E[Y | Z=0]. <b>First stage</b>: E[D | Z=1] − E[D | Z=0]." },
    { vi: "ITT là trung bình có trọng số của tác động lên ba nhóm. Nếu lời mời chỉ tác động qua D (loại trừ) và không có người làm ngược (đơn điệu), chỉ nhóm tuân thủ đóng góp: ITT = tỷ lệ tuân thủ × LATE.", en: "ITT averages the effects on three groups. If the offer works only through D (exclusion) and nobody defies (monotonicity), only compliers contribute: ITT = complier share × LATE." },
    { vi: "Kiểm soát cỡ hộ và đợt khảo sát, có trọng số như bài gốc: ITT 0,062, LATE 0,212, đúng Bảng V.", en: "With household-size and wave controls and weights as in the paper: ITT 0.062, LATE 0.212, matching Table V." }] },

{ type: "text", chap: { vi: "Phần 3 · ITT và LATE", en: "Part 3 · ITT and LATE" }, fig: "exercise",
  kick: { vi: "Bài tập nhanh · 3 phút", en: "Quick exercise · 3 minutes" },
  h: { vi: "Đào tạo kỹ năng số cho <em>hộ kinh doanh</em>", en: "Digital skills training for <em>household businesses</em>" },
  pts: [
    { vi: "Một sở bốc thăm 1.000 trong 2.000 hộ để gửi thư mời và cử cán bộ hỗ trợ đăng ký. Sau 12 tháng: tỷ lệ tham gia 60% (được mời) và 20% (không được mời); log doanh thu bình quân 10,50 và 10,40.", en: "An agency draws 1,000 of 2,000 household businesses for an invitation and enrolment help. After 12 months: take-up 60% (invited) and 20% (not invited); mean log revenue 10.50 and 10.40." },
    { vi: "1. Tính ITT, bước một, LATE và diễn giải từng con số bằng một câu.", en: "1. Compute ITT, first stage and LATE, and state each in one sentence." },
    { vi: "2. Ba nhóm luôn tham gia, không bao giờ, tuân thủ chiếm bao nhiêu phần trăm?", en: "2. What shares are always-takers, never-takers and compliers?" },
    { vi: "3. Có thể nói đào tạo làm doanh thu của các hộ kinh doanh trong tỉnh tăng 25% không?", en: "3. Can one say training raises revenue of all household businesses in the province by 25%?" }] },

{ type: "table", chap: { vi: "Phần 3 · ITT và LATE", en: "Part 3 · ITT and LATE" },
  kick: { vi: "Báo cáo cho ai", en: "Who each number is for" },
  h: { vi: "ITT hay LATE: <em>hai câu hỏi chính sách khác nhau</em>", en: "ITT or LATE: <em>two different policy questions</em>" },
  cols: ["ITT", "LATE"],
  rows: [[{ vi: "Mở thêm 10.000 chỗ và bốc thăm như năm 2008 thì người dân được gì?", en: "What do people gain if 10,000 places are added and allocated as in 2008?" }, { vi: "Tấm thẻ Medicaid làm gì cho người có nó?", en: "What does the Medicaid card do for those who hold it?" }],
    [{ vi: "Tính cả việc nhiều người không gửi đơn: đó là hiện thực triển khai", en: "Includes the many who never applied: the reality of rollout" }, { vi: "Chỉ đúng cho người tuân thủ; luôn đi kèm câu đối với người tuân thủ", en: "Valid for compliers only; always say so" }],
    [{ vi: "Hợp cho tính toán ngân sách và quy mô", en: "Suited to budgeting and scale" }, { vi: "Hợp cho so sánh với nghiên cứu khác và cho mô hình kinh tế", en: "Suited to comparison with other studies and to economic models" }]],
  note: { vi: "Báo cáo cả ba con số: ITT, bước một, LATE. Khi không có người luôn tham gia, LATE bằng tác động lên người được can thiệp (TOT). Ở Oregon có 13,5% luôn tham gia nên LATE khác TOT.", en: "Report all three: ITT, first stage, LATE. With no always-takers, LATE equals the effect on the treated (TOT). Oregon has 13.5% always-takers, so LATE differs from TOT." } },

{ type: "sec", dark: true, chap: { vi: "Phần 4 · Bốn giả định", en: "Part 4 · Four assumptions" },
  kick: { vi: "Phần 4", en: "Part 4" }, h: { vi: "Biến công cụ và <em>bốn giả định</em>", en: "Instruments and their <em>four assumptions</em>" },
  lead: { vi: "2SLS: giai đoạn 1 hồi quy D theo Z và X; giai đoạn 2 hồi quy Y theo D̂ và X. Không tự chạy hai hồi quy rồi lấy hệ số: hệ số đúng nhưng sai số chuẩn sai. Dùng ivregress 2sls hoặc ivreg2.", en: "2SLS: stage 1 regresses D on Z and X; stage 2 regresses Y on D̂ and X. Do not run the two stages by hand: the coefficient is right but the standard error is wrong. Use ivregress 2sls or ivreg2." } },

{ type: "table", chap: { vi: "Phần 4 · Bốn giả định", en: "Part 4 · Four assumptions" },
  kick: { vi: "Kiểm tra trên dữ liệu Oregon", en: "Checked on the Oregon data" },
  h: { vi: "Hai giả định kiểm tra được, <em>hai phải lập luận</em>", en: "Two assumptions can be checked, <em>two must be argued</em>" },
  cols: [{ vi: "Giả định", en: "Assumption" }, { vi: "Kiểm tra được?", en: "Testable?" }, { vi: "Bằng chứng ở Oregon", en: "Evidence in Oregon" }],
  rows: [[{ vi: "1. Liên quan: Z làm thay đổi D", en: "1. Relevance: Z moves D" }, { vi: "Có", en: "Yes" }, { vi: "Bước một 0,290 (0,0066), F khoảng 1.900 ở mẫu khảo sát; toàn mẫu 0,256, F khoảng 5.300", en: "First stage 0.290 (0.0066), F about 1,900 in the survey sample; 0.256 and F about 5,300 in the full sample" }],
    [{ vi: "2. Độc lập: Z như ngẫu nhiên", en: "2. Independence: Z as good as random" }, { vi: "Một phần", en: "Partly" }, { vi: "Bốc thăm có điều kiện theo cỡ hộ: hộ 1, 2, 3 người trúng 34,5%, 57,2%, 88,6%. Phải kiểm soát cỡ hộ. Bảng cân bằng: không chênh lệch đáng kể", en: "Randomization conditional on household size: 1-, 2-, 3-person lists won 34.5%, 57.2%, 88.6%. Household size must be controlled. Balance table: no meaningful gaps" }],
    [{ vi: "3. Loại trừ: Z chỉ tác động qua D", en: "3. Exclusion: Z works only through D" }, { vi: "Không", en: "No" }, { vi: "Niềm vui trúng thăm: sau 2,6 tháng sức khỏe tự đánh giá đã tăng khoảng 2/3 mức sau một năm, khi chưa dùng thêm dịch vụ. Tem phiếu thực phẩm: xác suất nhận tăng 1,7 điểm %", en: "Joy of winning: 2.6 months after the draw, self-rated health had already risen by about two thirds of the one-year effect, before extra service use. Food stamps: take-up up 1.7 pp" }],
    [{ vi: "4. Đơn điệu: không người làm ngược", en: "4. Monotonicity: no defiers" }, { vi: "Không", en: "No" }, { vi: "Không ai mất Medicaid vì trúng thăm: hợp lý", en: "Nobody loses Medicaid by winning: plausible" }]],
  hl: [2],
  tcls: "sm",
  note: { vi: "Kiểm định quá xác định (Hansen J) không bác bỏ không có nghĩa biến công cụ hợp lệ. Kiểm định Hausman giả định biến công cụ đã hợp lệ; nó không kiểm định loại trừ.", en: "A non-rejected overidentification test (Hansen J) does not validate the instruments. A Hausman test assumes valid instruments; it does not test exclusion." } },

{ type: "sec", dark: true, chap: { vi: "Phần 5 · Biến công cụ yếu", en: "Part 5 · Weak instruments" },
  kick: { vi: "Phần 5", en: "Part 5" }, h: { vi: "Biến công cụ vô nghĩa <em>vẫn cho ra con số</em>", en: "A meaningless instrument <em>still returns a number</em>" },
  lead: { vi: "plim β̂<sub>IV</sub> = β + Cov(Z, u) / Cov(Z, D). Bước một yếu thì một vi phạm loại trừ rất nhỏ ở tử số cũng phóng đại thành thiên lệch lớn. Bound, Jaeger và Baker (1995) thay quý sinh thật bằng quý sinh ngẫu nhiên và vẫn thu được ước lượng gần OLS với sai số trông hợp lý.", en: "plim β̂<sub>IV</sub> = β + Cov(Z, u) / Cov(Z, D). With a weak first stage, a tiny exclusion violation in the numerator becomes a large bias. Bound, Jaeger and Baker (1995) replaced quarter of birth with random quarters and still obtained estimates near OLS with plausible-looking standard errors." } },

{ type: "text", chap: { vi: "Phần 5 · Biến công cụ yếu", en: "Part 5 · Weak instruments" }, fig: "weak",
  kick: { vi: "Làm lại thí nghiệm trên dữ liệu Oregon", en: "Repeating the experiment on the Oregon data" },
  h: { vi: "50 biến công cụ tung đồng xu, <em>200 lần</em>", en: "50 coin-flip instruments, <em>200 runs</em>" },
  pts: [
    { vi: "Thay lá thăm thật bằng 50 biến giả tung đồng xu. F bước một trung vị 1,0: biến công cụ vô dụng.", en: "Replace the real lottery with 50 coin-flip dummies. Median first-stage F is 1.0: useless instruments." },
    { vi: "Ước lượng 2SLS có trung vị 0,006, sát so sánh thô −0,003 và xa LATE thật 0,133; 90% số lần rơi vào khoảng −0,29 đến 0,25.", en: "The 2SLS estimates have a median of 0.006, close to the naive −0.003 and far from the true LATE of 0.133; 90% fall between −0.29 and 0.25." },
    { vi: "Báo cáo F bước một và khoảng Anderson-Rubin. Oregon, khám ngoại trú: Wald [0,162; 0,261], AR [0,163; 0,261]. Khi bước một mạnh, hai khoảng gần trùng.", en: "Report the first-stage F and Anderson-Rubin intervals. Oregon, outpatient visits: Wald [0.162; 0.261], AR [0.163; 0.261]. With a strong first stage the two coincide." }] },

{ type: "table", chap: { vi: "Phần 5 · Biến công cụ yếu", en: "Part 5 · Weak instruments" },
  kick: { vi: "Chuẩn báo cáo hiện nay", en: "Current reporting standards" },
  h: { vi: "Ngưỡng F nào là <em>đủ</em>?", en: "Which F threshold is <em>enough</em>?" },
  cols: [{ vi: "Ngưỡng", en: "Threshold" }, { vi: "Nguồn", en: "Source" }, { vi: "Ý nghĩa", en: "Meaning" }],
  rows: [["F > 10", "Staiger & Stock (1997)", { vi: "Quy tắc kinh nghiệm phổ biến nhất", en: "The most common rule of thumb" }],
    [{ vi: "F > 16,38", en: "F > 16.38" }, "Stock & Yogo (2005)", { vi: "Một biến công cụ: kiểm định danh nghĩa 5% có mức sai thực tế không quá 10%", en: "One instrument: a nominal 5% test has actual size at most 10%" }],
    [{ vi: "F hiệu dụng > 23,1", en: "Effective F > 23.1" }, "Montiel Olea & Pflueger (2013)", { vi: "Thiên lệch không quá 10% thiên lệch OLS; dùng được với sai số theo cụm", en: "Bias at most 10% of OLS bias; valid with clustered errors" }],
    [{ vi: "F > 104,7", en: "F > 104.7" }, "Lee, McCrary, Moreira & Porter (2022)", { vi: "Mức cần để dùng ngưỡng t = 1,96 thông thường; với F = 10, ngưỡng t đúng khoảng 3,43", en: "Needed for the usual t = 1.96; with F = 10 the correct critical t is about 3.43" }]],
  note: { vi: "Oregon: F khoảng 1.900, vượt mọi ngưỡng. Card (1995), tái lập với dữ liệu Wooldridge: F khoảng 17,5.", en: "Oregon: F about 1,900, above every threshold. Card (1995) replicated with Wooldridge's data: F about 17.5." } },

{ type: "text", chap: { vi: "Phần 5 · Biến công cụ yếu", en: "Part 5 · Weak instruments" }, fig: "olsiv",
  kick: { vi: "OLS so với IV", en: "OLS versus IV" },
  h: { vi: "Đọc <em>chiều chênh lệch</em> trước khi kết luận", en: "Read the <em>direction of the gap</em> before concluding" },
  pts: [
    { vi: "IV nhỏ hơn OLS: thiên lệch OLS dương. Oregon, cấp cứu: người ốm hơn vừa dễ có Medicaid vừa dễ vào cấp cứu.", en: "IV below OLS: positive OLS bias. Oregon, ER visits: sicker people are both likelier to hold Medicaid and to visit the ER." },
    { vi: "IV lớn hơn OLS: thiên lệch OLS âm, hoặc LATE của nhóm tuân thủ lớn hơn trung bình.", en: "IV above OLS: negative OLS bias, or compliers have larger effects than average." },
    { vi: "Chênh lệch OLS–IV có hai nguồn: thiên lệch chọn của OLS và việc IV chỉ đo tác động trên người tuân thủ. Đừng quy hết cho thiên lệch chọn.", en: "The OLS–IV gap has two sources: OLS selection bias and IV measuring compliers only. Do not attribute it all to selection bias." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 6 · Kết quả", en: "Part 6 · Results" },
  kick: { vi: "Phần 6", en: "Part 6" }, h: { vi: "Ai được lợi, <em>lợi gì</em>?", en: "Who gains, and <em>what</em>?" } },

{ type: "table", chap: { vi: "Phần 6 · Kết quả", en: "Part 6 · Results" },
  kick: { vi: "Kết quả năm thứ nhất · mẫu khảo sát", en: "Year-one results · survey sample" },
  h: { vi: "Dùng dịch vụ <em>tăng</em>, gánh nặng tài chính <em>giảm</em>, sức khỏe tự đánh giá <em>tốt hơn</em>", en: "Service use <em>up</em>, financial strain <em>down</em>, self-rated health <em>better</em>" },
  hs: 44,
  cols: [{ vi: "Kết quả", en: "Outcome" }, { vi: "Nhóm trượt thăm", en: "Control mean" }, "ITT", { vi: "LATE (sai số chuẩn)", en: "LATE (s.e.)" }],
  numCols: [1, 2, 3],
  rows: [[{ vi: "Đang dùng thuốc kê đơn", en: "Currently on prescription drugs" }, { vi: "0,637", en: "0.637" }, { vi: "0,025", en: "0.025" }, { vi: "0,088 (0,029)", en: "0.088 (0.029)" }],
    [{ vi: "Có khám ngoại trú trong 6 tháng", en: "Any outpatient visit, 6 months" }, { vi: "0,574", en: "0.574" }, { vi: "0,062", en: "0.062" }, { vi: "0,212 (0,025)", en: "0.212 (0.025)" }],
    [{ vi: "Có vào cấp cứu trong 6 tháng", en: "Any ER visit, 6 months" }, { vi: "0,261", en: "0.261" }, { vi: "0,007", en: "0.007" }, { vi: "0,022 (0,023)", en: "0.022 (0.023)" }],
    [{ vi: "Có chi tiền túi khám chữa bệnh", en: "Any out-of-pocket medical spending" }, { vi: "0,555", en: "0.555" }, { vi: "−0,058", en: "−0.058" }, { vi: "−0,200 (0,026)", en: "−0.200 (0.026)" }],
    [{ vi: "Vay tiền hoặc khất nợ để trả viện phí", en: "Borrowed or skipped bills to pay medical costs" }, { vi: "0,364", en: "0.364" }, { vi: "−0,045", en: "−0.045" }, { vi: "−0,154 (0,025)", en: "−0.154 (0.025)" }],
    [{ vi: "Sức khỏe tự đánh giá tốt trở lên", en: "Self-rated health good or better" }, { vi: "0,548", en: "0.548" }, { vi: "0,039", en: "0.039" }, { vi: "0,133 (0,026)", en: "0.133 (0.026)" }],
    [{ vi: "Sàng lọc trầm cảm âm tính", en: "Negative depression screen" }, { vi: "0,671", en: "0.671" }, { vi: "0,023", en: "0.023" }, { vi: "0,078 (0,025)", en: "0.078 (0.025)" }]],
  tcls: "sm",
  src: { vi: "Tái lập bằng thuchanh_buoi4.do; khớp Finkelstein và cộng sự (2012), Bảng V, VIII, IX đến chữ số thứ ba.", en: "Replicated with thuchanh_buoi4.do; matches Finkelstein et al. (2012), Tables V, VIII, IX to the third decimal." } },

{ type: "text", chap: { vi: "Phần 6 · Kết quả", en: "Part 6 · Results" },
  kick: { vi: "Sau hai năm · Baicker và cộng sự (2013), NEJM", en: "After two years · Baicker et al. (2013), NEJM" },
  h: { vi: "Đo sức khỏe <em>bằng máy</em>", en: "Health measured <em>by instruments</em>" },
  pts: [
    { vi: "12.229 người ở vùng Portland được phỏng vấn và khám: huyết áp, mỡ máu, đường huyết HbA1c, sàng lọc trầm cảm.", en: "12,229 people in the Portland area were interviewed and examined: blood pressure, cholesterol, HbA1c, depression screening." },
    { vi: "Không thấy tác động có ý nghĩa thống kê lên tỷ lệ tăng huyết áp, mỡ máu cao hay mức HbA1c bình quân.", en: "No statistically significant effect on hypertension, high cholesterol or mean HbA1c." },
    { vi: "Có tăng chẩn đoán và dùng thuốc tiểu đường; sàng lọc trầm cảm dương tính giảm 9,15 điểm % (khoảng tin cậy 95%: −16,70 đến −1,60); gần như xóa bỏ chi tiêu y tế thảm họa.", en: "More diabetes diagnoses and medication; positive depression screens down 9.15 pp (95% CI −16.70 to −1.60); catastrophic medical spending nearly eliminated." },
    { vi: "Tranh luận: không thấy tác động, hay không đủ sức mạnh để thấy? Khoảng tin cậy của các chỉ số thể chất rộng, không loại trừ được tác động có ý nghĩa lâm sàng.", en: "The debate: no effect, or too little power to detect one? Confidence intervals on physical measures are wide and do not rule out clinically meaningful effects." }] },

{ type: "code", chap: { vi: "Phần 7 · Stata", en: "Part 7 · Stata" }, cw: 900,
  kick: { vi: "Phần 7 · Tái lập Finkelstein và cộng sự (2012)", en: "Part 7 · Replicating Finkelstein et al. (2012)" },
  h: { vi: "Do-file <em>thuchanh_buoi4.do</em>", en: "Do-file <em>thuchanh_buoi4.do</em>" },
  code: `use oregonhie_descriptive_vars, clear              <span class="c">// 74,922 people</span>
merge 1:1 person_id using oregonhie_stateprograms_vars, nogen
merge 1:1 person_id using oregonhie_survey12m_vars, nogen
keep if sample_12m_resp == 1                      <span class="c">// 23,741 respondents</span>
gen D = ohp_all_ever_firstn_30sep2009             <span class="c">// ever on Medicaid</span>
gen Z = treatment                                 <span class="c">// won the lottery</span>
local ctrl "i.numhh_list##i.wave_survey12m"
reg D Z \`ctrl' [pw=weight_12m], cluster(household_id)       <span class="c">// first stage</span>
reg doc_any_12m Z \`ctrl' [pw=weight_12m], cluster(household_id) <span class="c">// ITT</span>
ivregress 2sls doc_any_12m (D = Z) \`ctrl' [pw=weight_12m], ///
    cluster(household_id)                         <span class="c">// LATE</span>
ivreg2 doc_any_12m (D = Z) i.numhh_list i.wave_survey12m ///
    [pw=weight_12m], cluster(household_id) first
weakiv                                            <span class="c">// Anderson-Rubin</span>`,
  pts: [
    { vi: "Mọi dòng trong bảng kết quả khớp bài gốc đến chữ số thứ ba.", en: "Every row of the results table matches the paper to the third decimal." },
    { vi: "Bài tập: bỏ kiểm soát cỡ hộ; dùng D cuối kỳ (cận trên của LATE); rút 2% mẫu và so khoảng Wald với AR; tính đặc điểm người tuân thủ.", en: "Exercises: drop household-size controls; use end-of-period D (an upper bound on LATE); draw a 2% sample and compare Wald and AR intervals; profile the compliers." }] },

{ type: "table", chap: { vi: "Phần 8 · Giới hạn", en: "Part 8 · Limits" },
  kick: { vi: "LATE của ai? Giới hạn suy rộng", en: "Whose LATE? Limits to generalization" },
  h: { vi: "Oregon có giống <em>Việt Nam</em>?", en: "Does Oregon resemble <em>Vietnam</em>?" },
  cols: ["", { vi: "Nội dung", en: "Content" }],
  rows: [[{ vi: "Tranh luận về LATE", en: "The LATE debate" }, { vi: "Heckman và Vytlacil (2005), Deaton (2010): đổi biến công cụ là đổi nhóm tuân thủ, đổi tham số; biến công cụ có thể chọn câu hỏi thay nhà nghiên cứu. Imbens (2010): một tác động đáng tin trên một nhóm rõ ràng tốt hơn tác động trên toàn dân dựa vào giả định không kiểm chứng được", en: "Heckman and Vytlacil (2005), Deaton (2010): a new instrument means new compliers and a new parameter; the instrument may pick the question. Imbens (2010): a credible effect for a well-defined group beats a population effect resting on untestable assumptions" }],
    [{ vi: "Khác biệt bối cảnh", en: "Different setting" }, { vi: "Người tuân thủ ở Oregon là người nghèo tự ghi tên, đã có nhu cầu; Medicaid gần như không đồng chi trả; phòng cấp cứu ở Mỹ phải tiếp nhận người không có bảo hiểm", en: "Oregon compliers are poor self-registrants with existing demand; Medicaid has almost no cost sharing; US emergency rooms must treat the uninsured" }],
    [{ vi: "Điều chuyển được", en: "What travels" }, { vi: "Cơ chế: bảo hiểm làm tăng dùng dịch vụ và giảm rủi ro tài chính trước khi thấy tác động lên chỉ số thể chất. Phương pháp: khi số suất ít hơn số hồ sơ, bốc thăm là cơ hội đánh giá", en: "Mechanism: insurance raises use and lowers financial risk before physical measures move. Method: when places are fewer than applications, a lottery is an evaluation opportunity" }],
    [{ vi: "Ở Việt Nam", en: "In Vietnam" }, { vi: "Thẻ BHYT miễn phí cho trẻ dưới 6 tuổi đã được nghiên cứu bằng hồi quy gián đoạn mờ, một dạng biến công cụ (Palmer và cộng sự 2015): Buổi 6", en: "Free health insurance for under-6s has been studied with a fuzzy RD, a form of IV (Palmer et al. 2015): Session 6" }]],
  tcls: "sm" },

{ type: "take", dark: true, chap: { vi: "Khép lại", en: "Wrap-up" },
  kick: { vi: "Ghi nhớ", en: "Takeaways" }, h: { vi: "Năm thông điệp của Buổi 4", en: "Five messages from Session 4" },
  items: [
    { vi: "So sánh người tham gia với người không tham gia lẫn thiên lệch chọn, có thể đảo dấu kết quả; thêm biến kiểm soát không xử lý được phần không quan sát.", en: "Comparing participants with non-participants mixes in selection bias that can flip the sign; controls do not fix the unobserved part." },
    { vi: "Không bốc thăm được can thiệp thì bốc thăm lời mời; lời mời ngẫu nhiên là một biến công cụ.", en: "If treatment cannot be randomized, randomize the invitation; a random invitation is an instrument." },
    { vi: "Luôn báo cáo ITT, bước một, LATE; LATE = ITT / bước một, là tác động lên người tuân thủ.", en: "Always report ITT, first stage and LATE; LATE = ITT / first stage, the effect on compliers." },
    { vi: "Liên quan kiểm định được; độc lập kiểm tra một phần; loại trừ và đơn điệu phải lập luận. Bốc thăm có điều kiện thì phải kiểm soát đúng điều kiện ấy.", en: "Relevance is testable; independence partly checkable; exclusion and monotonicity must be argued. Conditional randomization requires controlling for the condition." },
    { vi: "Biến công cụ yếu kéo 2SLS về phía OLS: báo cáo F bước một và khoảng Anderson-Rubin.", en: "Weak instruments pull 2SLS toward OLS: report the first-stage F and Anderson-Rubin intervals." }] },

{ type: "end", dark: true, chap: { vi: "Đọc thêm", en: "Further reading" },
  kick: { vi: "Ví dụ đi sâu", en: "Deep dive" },
  h: { vi: "Một biến công cụ kinh điển khác: xổ số quân dịch của Angrist (1990)", en: "Another classic instrument: Angrist's (1990) draft lottery" },
  lead: { vi: "Chuẩn bị cho Buổi 5: Gertler và cộng sự (2016), chương 7; Angrist và Pischke (2015), chương 5; Card và Krueger (1994), AER 84(4).", en: "For Session 5: Gertler et al. (2016), chapter 7; Angrist and Pischke (2015), chapter 5; Card and Krueger (1994), AER 84(4)." },
  links: [[{ vi: "../papers/angrist-1990.html", en: "../papers/angrist-1990-en.html" }, { vi: "Mở bài trình bày Angrist (1990) →", en: "Open the Angrist (1990) presentation →" }], ["buoi-05.html", { vi: "Buổi 5 →", en: "Session 5 →" }]] }
]};

window.FIGINIT = function(){
const { T, F, SG, el, tx, clear, C, h, svgIn, arrowDefs, bars, hbars, forest, seg } = H;

FIG.flow = (box) => { const c = C(), s = svgIn(box, "0 0 720 640"); arrowDefs(s, "fl4", c.ink3);
  const node = (x, y, w, hh, a, b, f, st) => { el("rect", { x: x - w / 2, y, width: w, height: hh, rx: 12, fill: f, stroke: st, "stroke-width": 2 }, s); tx(s, x, y + 32, a, { "text-anchor": "middle", "font-size": 21, "font-weight": 700, fill: c.ink }); if (b) tx(s, x, y + 56, b, { "text-anchor": "middle", "font-size": 15, fill: c.ink2 }); };
  const ar = (x1, y1, x2, y2) => el("path", { d: `M${x1} ${y1} L${x2} ${y2}`, stroke: c.ink3, "stroke-width": 2.5, "marker-end": "url(#fl4)" }, s);
  node(360, 20, 360, 70, T({ vi: "74.922 người", en: "74,922 people" }), T({ vi: "trong mẫu nghiên cứu", en: "in the study sample" }), "#fff", c.ink3);
  ar(290, 92, 190, 150); ar(430, 92, 530, 150);
  node(180, 155, 300, 74, T({ vi: "29.834 trúng thăm", en: "29,834 winners" }), T({ vi: "được quyền nộp đơn cho cả hộ", en: "may apply for the household" }), c.acl, c.ac);
  node(540, 155, 300, 74, T({ vi: "45.088 trượt thăm", en: "45,088 losers" }), T({ vi: "không được nộp đơn", en: "may not apply" }), "#f0ece3", "#9a8f7c");
  const Hb = 230, Y0 = 290, bw = 110;
  const col = (x, v, lab, f) => { el("rect", { x: x - bw / 2, y: Y0 + Hb * (1 - v), width: bw, height: Hb * v, fill: f, rx: 6, class: "grow" }, s); el("rect", { x: x - bw / 2, y: Y0, width: bw, height: Hb, fill: "none", stroke: "rgba(35,39,43,.2)", rx: 6 }, s);
    tx(s, x, Y0 + Hb * (1 - v) - 10, F(v * 100, 1) + "%", { "text-anchor": "middle", "font-size": 19, "font-weight": 700, fill: c.ink }); tx(s, x, Y0 + Hb + 28, lab, { "text-anchor": "middle", "font-size": 15, fill: c.ink2 }); };
  col(110, .608, T({ vi: "gửi đơn", en: "applied" }), "#8fbba3"); col(250, .292, T({ vi: "được duyệt", en: "approved" }), c.ac); col(540, .14, T({ vi: "vẫn có Medicaid", en: "on Medicaid anyway" }), "#9a8f7c");
  tx(s, 360, 610, T({ vi: "Bốc thăm quyết định ai được mời; ai thực sự có bảo hiểm vẫn do con người và điều kiện xét duyệt.", en: "The lottery decides who is invited; who is insured still depends on people and eligibility rules." }), { "text-anchor": "middle", "font-size": 15, fill: c.ink2 }); };

FIG.naive = (box, sc) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const R = [[{ vi: "Sức khỏe tự đánh giá tốt trở lên", en: "Self-rated health good+" }, -.003, .008, .133, .026], [{ vi: "Sàng lọc trầm cảm âm tính", en: "Negative depression screen" }, -.044, .008, .078, .025], [{ vi: "Có khám ngoại trú, 6 tháng", en: "Outpatient visit, 6 months" }, .198, .008, .212, .025], [{ vi: "Có vào cấp cứu, 6 tháng", en: "ER visit, 6 months" }, .091, .008, .022, .023]];
  const msg = sc.querySelector("[data-msg]");
  const draw = m => { clear(s); tx(s, 10, 30, m === "n" ? T({ vi: "So sánh thô: có Medicaid so với không", en: "Naive: Medicaid holders vs others" }) : m === "l" ? T({ vi: "Tác động ước lượng bằng bốc thăm (LATE)", en: "Lottery-based estimate (LATE)" }) : T({ vi: "Hai ước lượng cạnh nhau", en: "Both estimates side by side" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
    const rows = []; R.forEach(r => { if (m !== "l") rows.push([T(r[0]) + (m === "b" ? T({ vi: " · thô", en: " · naive" }) : ""), r[1], r[2], "", "#9a8f7c"]); if (m !== "n") rows.push([T(r[0]) + (m === "b" ? " · LATE" : ""), r[3], r[4], "", c.ac]); });
    forest(s, rows, { L: 330, R: 700, T: 70, rh: m === "b" ? 52 : 90, lo: -.1, hi: .3, ticks: [-.1, 0, .1, .2, .3], fs: 16 });
    if (msg) msg.innerHTML = m === "b" ? T({ vi: "Khám ngoại trú: hai cách gần nhau, có lẽ tình cờ. Cấp cứu: so sánh thô thổi phồng gấp 4 lần. Sức khỏe và trầm cảm: so sánh thô đảo dấu.", en: "Outpatient visits: the two are close, perhaps by chance. ER visits: the naive estimate is four times larger. Health and depression: the naive estimate flips sign." }) : ""; };
  seg(ctl, [["n", { vi: "So sánh thô", en: "Naive" }], ["l", { vi: "Dựa vào bốc thăm", en: "Lottery-based" }], ["b", { vi: "Cả hai", en: "Both" }]], draw, "n"); draw("n"); };

FIG.types = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  tx(s, 10, 30, T({ vi: "Tỷ lệ ba nhóm, mẫu khảo sát Oregon", en: "Shares of the three types, Oregon survey sample" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
  const L = 30, R = 690, X = v => L + v * (R - L); let a = 0;
  [[.135, "#55606a", { vi: "Luôn tham gia", en: "Always-takers" }, { vi: "= tỷ lệ có Medicaid ở nhóm trượt", en: "= Medicaid rate among losers" }], [.291, c.ac, { vi: "Tuân thủ", en: "Compliers" }, { vi: "= bước một", en: "= the first stage" }], [.574, "#c7c0b0", { vi: "Không bao giờ", en: "Never-takers" }, { vi: "= 1 − tỷ lệ có Medicaid ở nhóm trúng", en: "= 1 − Medicaid rate among winners" }]].forEach(([v, col, lab, how], i) => {
    el("rect", { x: X(a), y: 70, width: X(a + v) - X(a), height: 90, fill: col, class: "growx", style: `animation-delay:${i * .15}s` }, s);
    tx(s, (X(a) + X(a + v)) / 2, 122, F(v * 100, 1) + "%", { "text-anchor": "middle", "font-size": 22, fill: "#fff", "font-weight": 700 });
    tx(s, 40, 222 + i * 58, T(lab), { "font-size": 19, fill: col === "#c7c0b0" ? c.ink2 : col, "font-weight": 700 }); tx(s, 220, 222 + i * 58, T(how), { "font-size": 17, fill: c.ink2 }); a += v; });
  const hd = [T({ vi: "Nhóm", en: "Type" }), T({ vi: "D nếu trượt", en: "D if lose" }), T({ vi: "D nếu trúng", en: "D if win" })], X2 = [40, 420, 580];
  el("rect", { x: 20, y: 400, width: 680, height: 220, rx: 12, fill: "#f5f2ea" }, s);
  hd.forEach((t, j) => tx(s, X2[j], 432, t, { "font-size": 15, fill: c.ink3, "font-weight": 700 }));
  [[T({ vi: "Luôn tham gia", en: "Always-takers" }), 1, 1], [T({ vi: "Không bao giờ", en: "Never-takers" }), 0, 0], [T({ vi: "Tuân thủ", en: "Compliers" }), 0, 1], [T({ vi: "Làm ngược (loại bởi đơn điệu)", en: "Defiers (ruled out by monotonicity)" }), 1, 0]].forEach((r, i) => {
    const y = 470 + i * 38; r.forEach((v, j) => tx(s, X2[j] + (j ? 40 : 0), y, String(v), { "font-size": 18, fill: i === 3 ? c.ink3 : c.ink, "text-decoration": i === 3 ? "line-through" : "" })); }); };

FIG.wald = (box, sc) => { const c = C(); const st = { y1: .633, y0: .576, d1: .4286, d0: .1342 }; const msg = sc.querySelector("[data-msg]");
  const ctl = h("div", "", null, box); ctl.style.cssText = "padding:4px 10px";
  const mk = (k, lab) => { const row = h("label", "ctl ix", `<span style="width:300px">${T(lab)}</span><input type="range" min="0" max="1" step=".001" value="${st[k]}"><span class="v"></span>`, ctl);
    const inp = row.querySelector("input"), v = row.querySelector(".v"); inp.oninput = () => { st[k] = +inp.value; v.textContent = F(st[k], 3); draw(); }; v.textContent = F(st[k], 3); };
  mk("y1", { vi: "E[Y | trúng]: có khám ngoại trú", en: "E[Y | win]: any outpatient visit" }); mk("y0", { vi: "E[Y | trượt]", en: "E[Y | lose]" }); mk("d1", { vi: "E[D | trúng]: từng có Medicaid", en: "E[D | win]: ever on Medicaid" }); mk("d0", { vi: "E[D | trượt]", en: "E[D | lose]" });
  const rb = h("button", "btn ghost ix", T({ vi: "Về số liệu Oregon", en: "Reset to Oregon" }), ctl); rb.style.marginTop = "6px";
  rb.onclick = e => { e.stopPropagation(); Object.assign(st, { y1: .633, y0: .576, d1: .4286, d0: .1342 }); ctl.querySelectorAll("input").forEach((i, j) => { i.value = [st.y1, st.y0, st.d1, st.d0][j]; i.dispatchEvent(new Event("input")); }); };
  const s = svgIn(box, "0 0 720 330"); s.style.height = "50%";
  function draw() { clear(s); const itt = st.y1 - st.y0, fs = st.d1 - st.d0, late = Math.abs(fs) > .005 ? itt / fs : NaN;
    el("rect", { x: 20, y: 20, width: 680, height: 290, rx: 12, fill: "#1d2328" }, s);
    [["ITT = E[Y|Z=1] − E[Y|Z=0]", F(itt, 3)], [T({ vi: "Bước một = E[D|Z=1] − E[D|Z=0]", en: "First stage = E[D|Z=1] − E[D|Z=0]" }), F(fs, 3)], ["LATE = ITT / " + T({ vi: "bước một", en: "first stage" }), isNaN(late) ? "—" : F(late, 3)]].forEach((r, i) => {
      tx(s, 44, 80 + i * 80, r[0], { "font-size": 20, fill: "#f1ede3" }); tx(s, 676, 80 + i * 80, r[1], { "text-anchor": "end", "font-size": 30, fill: i === 2 ? "#e2b35b" : "#f1ede3", "font-weight": 700 }); });
    if (msg) msg.innerHTML = Math.abs(fs) < .05 ? T({ vi: "Bước một gần 0: phép chia khuếch đại mọi sai số ở tử số. Đây là bài toán biến công cụ yếu (Phần 5).", en: "A first stage near zero: the division blows up any error in the numerator. This is the weak-instrument problem (Part 5)." }) : T({ vi: "Không kiểm soát: 0,057 / 0,294 = 0,194, đúng bằng hệ số 2SLS của ivregress 2sls doc_any_12m (D = Z).", en: "Without controls: 0.057 / 0.294 = 0.194, exactly the 2SLS coefficient from ivregress 2sls doc_any_12m (D = Z)." }); }
  draw(); };

FIG.exercise = (box, sc) => { const c = C(); const s = svgIn(box, "0 0 720 560"); s.style.height = "86%"; let shown = false;
  const b = h("button", "btn ix", T({ vi: "Xem lời giải", en: "Show the solution" }), box); b.style.cssText = "position:absolute;left:24px;bottom:24px";
  const draw = () => { clear(s); const rows = [["ITT", "10,50 − 10,40 = 0,10", { vi: "Gửi thư mời làm log doanh thu bình quân tăng 0,10.", en: "Sending invitations raised mean log revenue by 0.10." }],
      [T({ vi: "Bước một", en: "First stage" }), "0,60 − 0,20 = 0,40", { vi: "Lời mời làm tỷ lệ tham gia tăng 40 điểm %.", en: "The invitation raised take-up by 40 pp." }],
      ["LATE", "0,10 / 0,40 = 0,25", { vi: "Với hộ tuân thủ, đào tạo làm log doanh thu tăng 0,25.", en: "For complier households, training raised log revenue by 0.25." }],
      [T({ vi: "Ba nhóm", en: "Types" }), "20% · 40% · 40%", { vi: "Luôn tham gia 20%, không bao giờ 40%, tuân thủ 40%.", en: "Always-takers 20%, never-takers 40%, compliers 40%." }]];
    rows.forEach((r, i) => { const y = 40 + i * 112; el("rect", { x: 20, y, width: 680, height: 96, rx: 12, fill: shown ? "#fff" : "#f0ece3", stroke: "rgba(35,39,43,.1)" }, s);
      tx(s, 40, y + 38, r[0], { "font-size": 20, fill: c.ac, "font-weight": 700 });
      tx(s, 680, y + 38, shown ? (H.lang === "en" ? r[1].replace(/(\d),(\d)/g, "$1.$2") : r[1]) : "?", { "text-anchor": "end", "font-size": 21, fill: c.ink, "font-weight": 700, "font-family": "IBM Plex Mono, monospace" });
      if (shown) tx(s, 40, y + 72, T(r[2]), { "font-size": 17, fill: c.ink2 }); });
    const m = sc.querySelector("[data-msg]"); if (m) m.innerHTML = shown ? T({ vi: "Câu 3: không. 0,25 là tác động trên hộ tuân thủ, không phải trên mọi hộ kinh doanh trong tỉnh; log 0,25 tương ứng khoảng 28%, không phải 25%.", en: "Question 3: no. 0.25 is the effect on complier households, not on every household business in the province; a log change of 0.25 is about 28%, not 25%." }) : ""; };
  b.onclick = e => { e.stopPropagation(); shown = !shown; b.textContent = shown ? T({ vi: "Ẩn lời giải", en: "Hide the solution" }) : T({ vi: "Xem lời giải", en: "Show the solution" }); draw(); };
  draw(); };

FIG.weak = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  tx(s, 10, 30, T({ vi: "Khoảng ước lượng 2SLS với 50 biến công cụ tung đồng xu", en: "Range of 2SLS estimates with 50 coin-flip instruments" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
  const L = 70, R = 680, X = v => L + (v + .35) / .7 * (R - L);
  H.vgrid(s, X, [-.3, -.2, -.1, 0, .1, .2, .3], 70, 360, v => F(v, 1));
  el("rect", { x: X(-.29), y: 170, width: X(.25) - X(-.29), height: 60, rx: 8, fill: "#c7c0b0", opacity: .7 }, s);
  tx(s, (X(-.29) + X(.25)) / 2, 160, T({ vi: "90% số lần: −0,29 đến 0,25", en: "90% of runs: −0.29 to 0.25" }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2, "font-weight": 600 });
  const mark = (v, col, lab, y) => { el("line", { x1: X(v), x2: X(v), y1: 90, y2: 340, stroke: col, "stroke-width": 3.5 }, s); tx(s, X(v) + 8, y, lab, { "font-size": 16, fill: col, "font-weight": 700 }); };
  mark(.006, "#55606a", T({ vi: "trung vị 2SLS giả 0,006", en: "fake 2SLS median 0.006" }), 270); mark(-.003, "#9a8f7c", T({ vi: "so sánh thô −0,003", en: "naive −0.003" }), 300); mark(.133, c.ac, T({ vi: "LATE thật 0,133", en: "true LATE 0.133" }), 110);
  el("rect", { x: 20, y: 430, width: 680, height: 180, rx: 12, fill: "#1d2328" }, s);
  [T({ vi: "F bước một trung vị: 1,0", en: "Median first-stage F: 1.0" }), T({ vi: "2SLS với công cụ yếu lệch về phía OLS,", en: "2SLS with weak instruments drifts toward OLS," }), T({ vi: "kèm sai số chuẩn trông hợp lý.", en: "with standard errors that look reasonable." })].forEach((t, i) => tx(s, 44, 476 + i * 40, t, { "font-size": i ? 19 : 22, fill: i ? "#f1ede3" : "#e2b35b", "font-weight": i ? 400 : 700 })); };

FIG.olsiv = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  tx(s, 10, 30, T({ vi: "OLS và IV trên cùng câu hỏi", en: "OLS and IV for the same question" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
  const G = [[{ vi: "Oregon: cấp cứu", en: "Oregon: ER" }, .091, .022], [{ vi: "Oregon: sức khỏe", en: "Oregon: health" }, -.003, .133], [{ vi: "Card (1995): đi học", en: "Card (1995): schooling" }, .074, .132]];
  const L = 90, R = 690, T0 = 80, B = 440, Y = v => B - (v + .05) / .2 * (B - T0); H.hgrid(s, Y, [-.05, 0, .05, .1, .15], L, R, v => F(v, 2));
  G.forEach((g, i) => { const x = L + (i + .5) * (R - L) / 3; [[g[1], "#9a8f7c", "OLS"], [g[2], c.ac, "IV"]].forEach(([v, col, lab], k) => { const xx = x - 50 + k * 60;
      el("rect", { x: xx, y: Math.min(Y(0), Y(v)), width: 44, height: Math.max(2, Math.abs(Y(v) - Y(0))), fill: col, rx: 4, class: "fadein", style: `animation-delay:${.1 + i * .15 + k * .07}s` }, s);
      tx(s, xx + 22, v >= 0 ? Y(v) - 8 : Y(v) + 22, F(v, 3), { "text-anchor": "middle", "font-size": 15, fill: c.ink, "font-weight": 700 }); tx(s, xx + 22, B + 22, lab, { "text-anchor": "middle", "font-size": 14, fill: c.ink3 }); });
    tx(s, x, B + 52, T(g[0]), { "text-anchor": "middle", "font-size": 16, fill: c.ink, "font-weight": 600 }); });
  tx(s, 360, 560, T({ vi: "Card: dữ liệu card (Wooldridge), kiểm soát kinh nghiệm, chủng tộc, đô thị, miền Nam; sai số vững.", en: "Card: Wooldridge's card data, controls for experience, race, urban, South; robust errors." }), { "text-anchor": "middle", "font-size": 14.5, fill: c.ink3 }); };
};
