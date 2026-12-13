window.DECK = {
n: 6, accent: "#9a6512", accentL: "#efdfbf", accentXL: "#f7efdf", accent2: "#e9b85c",
title: { vi: "Thiết kế hồi quy gián đoạn", en: "Regression discontinuity design" },
lead: { vi: "Từ năm 1969, trường công ở Israel không cho lớp quá 40 học sinh. Khối 40 em học một lớp, khối 41 em tách hai lớp khoảng 20 em. Quy tắc có từ thế kỷ XII ấy cho Angrist và Lavy một thử nghiệm tự nhiên về sĩ số lớp, và hai mươi năm sau, một bài học về kết quả không lặp lại.",
  en: "Since 1969 Israeli public schools have capped classes at 40 pupils. A grade of 40 is taught as one class, a grade of 41 as two classes of about 20. That twelfth-century rule gave Angrist and Lavy a natural experiment on class size, and twenty years later, a lesson about results that do not replicate." },
slides: [
{ type: "title", chap: "" },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Mở đầu · Một câu hỏi tốn nhiều tiền", en: "Opening · An expensive question" },
  h: { vi: "Lớp ít học sinh thì <em>học tốt hơn</em>?", en: "Do smaller classes <em>learn more</em>?" },
  pts: [
    { vi: "Giảm sĩ số phải thêm giáo viên, thêm phòng học: một trong những khoản chi lớn nhất của ngân sách giáo dục.", en: "Smaller classes need more teachers and classrooms: one of the largest items in an education budget." },
    { vi: "Điều lệ trường phổ thông kèm Thông tư 15/2026/TT-BGDĐT: mỗi lớp không quá 35 học sinh ở tiểu học, 45 ở trung học.", en: "Vietnam's school charter under Circular 15/2026/TT-BGDĐT caps classes at 35 pupils in primary and 45 in secondary school." },
    { vi: "Số liệu thô ở nhiều nơi cho kết quả ngược trực giác: lớp đông có điểm cao hơn, vì lớp đông thường ở trường thành phố, gia đình khá giả hơn.", en: "Raw data often point the other way: larger classes score higher, because they sit in urban schools with better-off families." },
    { vi: "Cần hai nhóm lớp khác nhau về sĩ số nhưng giống nhau ở mọi thứ khác.", en: "What is needed: classes that differ in size and in nothing else." }] },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" }, fig: "saw",
  kick: { vi: "Quy tắc Maimonides · thế kỷ XII", en: "Maimonides' rule · twelfth century" },
  h: { vi: "Một quy tắc tạo ra <em>hình răng cưa</em>", en: "A rule that draws a <em>sawtooth</em>" },
  pts: [
    { vi: "Khối là toàn bộ học sinh cùng một cấp lớp của một trường. Sĩ số theo quy tắc: f = e / [int((e − 1)/40) + 1], với e là số học sinh của khối.", en: "A grade cohort is all pupils in one grade of a school. Predicted class size: f = e / [int((e − 1)/40) + 1], where e is grade enrollment." },
    { vi: "Kéo thanh trượt: khối 40 em học một lớp 40; khối 41 em tách hai lớp 20,5; khối 81 em thành ba lớp 27.", en: "Move the slider: 40 pupils form one class of 40; 41 form two classes of 20.5; 81 form three classes of 27." },
    { vi: "Tháng 6/1991 Israel thi toán và tiếng Hebrew cho học sinh lớp 4 và 5. Mẫu tái lập: 2.024 lớp 5 ở 1.003 trường; sĩ số trung bình 29,9.", en: "In June 1991 Israel tested grades 4 and 5 in math and Hebrew. Replication sample: 2,024 grade-5 classes in 1,003 schools; mean class size 29.9." }],
  src: { vi: "Angrist và Lavy (1999), Quarterly Journal of Economics 114(2): 533–575; dữ liệu cấp lớp công khai ở kho dữ liệu của Angrist (MIT).", en: "Angrist and Lavy (1999), Quarterly Journal of Economics 114(2): 533–575; class-level data public in Angrist's MIT archive." } },

{ type: "poll", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Bỏ phiếu trước khi xem dữ liệu", en: "Vote before seeing the data" },
  h: { vi: "Anh chị dự đoán thế nào?", en: "What is your prediction?" },
  q: { vi: "Nếu giảm sĩ số lớp 5 khoảng 1/3 (từ 30 xuống 20), điểm đọc trung bình của lớp (thang 100, trung bình 74, độ lệch chuẩn giữa các lớp khoảng 8 điểm) sẽ:", en: "If grade-5 class size falls by about a third (30 to 20), the class mean reading score (out of 100, mean 74, SD across classes about 8) will:" },
  opts: [["A", { vi: "Giảm: lớp đông học tốt hơn, như số liệu thô", en: "Fall: larger classes do better, as the raw data say" }], ["B", { vi: "Gần như không đổi, chênh dưới 0,5 điểm", en: "Barely change, by under 0.5 points" }], ["C", { vi: "Tăng khoảng 1 điểm", en: "Rise by about 1 point" }], ["D", { vi: "Tăng khoảng 3 điểm", en: "Rise by about 3 points" }]],
  ans: "D",
  reveal: { vi: "<b>Đáp án D</b> theo dữ liệu 1991: giảm 10,5 học sinh làm điểm đọc tăng khoảng 2,9 điểm (0,36 SD), điểm toán khoảng 2,4. Bất ngờ thứ hai ở Phần 6: dữ liệu 2002–2011 cho tác động gần bằng 0.", en: "<b>Answer D</b> on the 1991 data: 10.5 fewer pupils raise reading by about 2.9 points (0.36 SD) and math by about 2.4. The second surprise is in Part 6: 2002–2011 data give effects near zero." } },

{ type: "text", chap: { vi: "Phần 1 · So sánh thô", en: "Part 1 · Naive comparison" }, fig: "ols",
  kick: { vi: "Phần 1 · Bảng II của Angrist và Lavy", en: "Part 1 · Angrist and Lavy, Table II" },
  h: { vi: "Lớp đông lại có điểm <em>cao hơn</em>", en: "Larger classes score <em>higher</em>" },
  pts: [
    { vi: "Lớp đông hơn 1 học sinh đi kèm điểm đọc cao hơn 0,22: lớp 40 em hơn lớp 30 em khoảng 2,2 điểm.", en: "One more pupil goes with 0.22 more reading points: a class of 40 scores about 2.2 above a class of 30." },
    { vi: "Lý do: lớp đông nằm ở trường ít học sinh khó khăn. Kiểm soát tỷ lệ học sinh khó khăn thì hệ số đổi dấu và mất ý nghĩa.", en: "The reason: large classes are in schools with few disadvantaged pupils. Controlling for that share flips the sign and removes significance." },
    { vi: "Nhưng thêm biến vẫn chưa đủ: trường xếp học sinh yếu vào lớp nhỏ để phụ đạo (lớp nhỏ điểm thấp); phụ huynh khá giả chọn trường nhỏ (lớp nhỏ điểm cao). Hai thiên lệch ngược chiều, không biết dấu phần còn lại.", en: "Controls are still not enough: schools put weak pupils in small remedial classes (small classes score low); well-off parents pick small schools (small classes score high). The two biases offset, so the sign of what remains is unknown." }],
  src: { vi: "Hệ số của sĩ số, Bảng II cột (1)–(3) của Angrist và Lavy (1997), tái lập khớp đến chữ số thứ ba bằng thuchanh_buoi6.do.", en: "Class-size coefficients, Table II columns (1)–(3) of Angrist and Lavy (1997), replicated to three decimals with thuchanh_buoi6.do." } },

{ type: "sec", dark: true, chap: { vi: "Phần 2 · Thiết kế", en: "Part 2 · The design" },
  kick: { vi: "Phần 2", en: "Part 2" }, h: { vi: "Khối 40 học sinh <em>cạnh</em> khối 41 học sinh", en: "A grade of 40 <em>next to</em> a grade of 41" },
  lead: { vi: "Hai trường chênh một học sinh rất giống nhau: chênh lệch ấy là may rủi của số trẻ sinh ra trong năm. Quy tắc lại đối xử với hai trường rất khác nhau: một lớp 40 em so với hai lớp khoảng 20 em.", en: "Two schools one pupil apart are alike: the difference is the luck of births in a year. The rule treats them very differently: one class of 40 versus two of about 20." } },

{ type: "table", chap: { vi: "Phần 2 · Thiết kế", en: "Part 2 · The design" },
  kick: { vi: "Biến chạy, ngưỡng, quy tắc", en: "Running variable, cut-off, rule" },
  h: { vi: "Các thành phần của <em>một thiết kế RD</em>", en: "The parts of <em>an RD design</em>" },
  cols: [{ vi: "Thành phần", en: "Component" }, { vi: "Quy tắc Maimonides", en: "Maimonides' rule" }, { vi: "BHYT trẻ dưới 6 tuổi (Palmer và cộng sự 2015)", en: "Free insurance under age 6 (Palmer et al. 2015)" }],
  rows: [[{ vi: "Biến chạy", en: "Running variable" }, { vi: "Số học sinh của khối, ghi nhận tháng 9", en: "Grade enrollment, recorded in September" }, { vi: "Tuổi tính theo tháng", en: "Age in months" }],
    [{ vi: "Ngưỡng", en: "Cut-off" }, { vi: "41, 81, 121, 161 học sinh", en: "41, 81, 121, 161 pupils" }, { vi: "72 tháng tuổi", en: "72 months" }],
    [{ vi: "Quy tắc", en: "Rule" }, { vi: "Vượt ngưỡng thì tách thêm một lớp", en: "Crossing adds a class" }, { vi: "Dưới 72 tháng được cấp thẻ miễn phí", en: "Under 72 months gets a free card" }],
    [{ vi: "Can thiệp · kết quả", en: "Treatment · outcome" }, { vi: "Sĩ số lớp · điểm đọc, điểm toán", en: "Class size · reading, math" }, { vi: "Có thẻ bảo hiểm · khám ngoại trú, nội trú", en: "Insured · outpatient, inpatient visits" }]],
  pts: [
    { vi: "<b>Giả định liên tục</b>: E[Y(0) | X = x] và E[Y(1) | X = x] liên tục tại ngưỡng. Nếu không có quy tắc, điểm thay đổi trơn theo số học sinh, không nhảy tại 41.", en: "<b>Continuity</b>: E[Y(0) | X = x] and E[Y(1) | X = x] are continuous at the cut-off. Without the rule, scores would vary smoothly with enrollment and not jump at 41." },
    { vi: "Giả định hỏng khi đơn vị tự đẩy mình qua ngưỡng (thao túng) hoặc một can thiệp khác dùng cùng ngưỡng (can thiệp chồng gói).", en: "It fails when units push themselves across (manipulation) or another policy uses the same cut-off (compound treatment)." }],
  tcls: "sm" },

{ type: "text", chap: { vi: "Phần 2 · Thiết kế", en: "Part 2 · The design" }, fig: "toy",
  kick: { vi: "Sắc nét và mờ · ví dụ đồ chơi", en: "Sharp and fuzzy · a toy example" },
  h: { vi: "Gián đoạn mờ chia <em>hai bước nhảy</em>", en: "A fuzzy RD divides <em>two jumps</em>" },
  pts: [
    { vi: "<b>Sắc nét</b>: vượt ngưỡng thì chắc chắn được can thiệp (Lee 2008, thắng cử với hơn 50% phiếu).", en: "<b>Sharp</b>: crossing guarantees treatment (Lee 2008, winning with over 50% of votes)." },
    { vi: "<b>Mờ</b>: vượt ngưỡng chỉ thay đổi một phần. Israel: 9 trong 38 trường có 36–40 em đã tách lớp sớm; 15 trong 64 trường có 41–45 em vẫn học một lớp. Palmer và cộng sự: qua 6 tuổi, xác suất có bảo hiểm chỉ giảm 20,2 điểm %.", en: "<b>Fuzzy</b>: crossing changes treatment partly. Israel: 9 of 38 schools with 36–40 pupils split early; 15 of 64 with 41–45 kept one class. Palmer et al.: at age 6 insurance falls by only 20.2 pp." },
    { vi: "Ví dụ đồ chơi (số giả định): mỗi bên 100 trường; lớp tách có 20 em, không tách 40 em.", en: "Toy example (made-up numbers): 100 schools per side; split classes have 20 pupils, unsplit 40." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 3 · Ước lượng", en: "Part 3 · Estimation" },
  kick: { vi: "Phần 3", en: "Part 3" }, h: { vi: "Ước lượng tại <em>một ngưỡng</em>", en: "Estimating at <em>one cut-off</em>" },
  lead: { vi: "Tác động ước lượng được là tác động cho đơn vị sát ngưỡng; với gián đoạn mờ, là LATE cho nhóm tuân thủ tại ngưỡng. Hiệu lực nội bộ rất cao, hiệu lực suy rộng hẹp.", en: "The estimate applies to units near the cut-off; with a fuzzy RD, to compliers at the cut-off. High internal validity, narrow external validity." } },

{ type: "text", chap: { vi: "Phần 3 · Ước lượng", en: "Part 3 · Estimation" }, fig: "bw",
  kick: { vi: "Hồi quy tuyến tính cục bộ", en: "Local linear regression" },
  h: { vi: "Chọn <em>độ rộng cửa sổ</em>: thiên lệch đổi lấy độ chính xác", en: "Choosing the <em>bandwidth</em>: bias against precision" },
  pts: [
    { vi: "Chỉ giữ đơn vị trong cửa sổ [c − h, c + h]; ước lượng hai đường thẳng riêng hai bên; trọng số tam giác (1 tại ngưỡng, giảm về 0 ở mép).", en: "Keep units in [c − h, c + h]; fit separate lines on each side; triangular weights (1 at the cut-off, 0 at the edge)." },
    { vi: "Cửa sổ hẹp: ít thiên lệch, ít quan sát. Cửa sổ rộng: nhiều quan sát, dễ thiên lệch nếu quan hệ thật cong.", en: "Narrow: less bias, fewer observations. Wide: more observations, more bias if the true relation curves." },
    { vi: "Chuẩn hiện nay: cửa sổ tối ưu theo MSE và khoảng tin cậy vững có hiệu chỉnh thiên lệch (Calonico, Cattaneo và Titiunik 2014). Không dùng đa thức bậc cao trên toàn mẫu (Gelman và Imbens 2019).", en: "Current practice: MSE-optimal bandwidth and robust bias-corrected intervals (Calonico, Cattaneo and Titiunik 2014). Avoid high-order global polynomials (Gelman and Imbens 2019)." }],
  src: { vi: "Hình dùng dữ liệu mô phỏng để minh họa, không phải dữ liệu Israel.", en: "The figure uses simulated data for illustration, not the Israeli data." } },

{ type: "text", chap: { vi: "Phần 3 · Ước lượng", en: "Part 3 · Estimation" }, fig: "cut41",
  kick: { vi: "rdrobust tại ngưỡng 41 · khối ≤ 80 học sinh", en: "rdrobust at 41 · grades of ≤ 80 pupils" },
  h: { vi: "Tại một ngưỡng: lớn hơn, nhưng <em>kém chính xác</em> hơn", en: "At one cut-off: larger, but <em>less precise</em>" },
  pts: [
    { vi: "Bước một: sĩ số giảm 8,66 tại 41. Dạng rút gọn: điểm đọc tăng 5,60, khoảng tin cậy chứa 0.", en: "First stage: class size drops by 8.66 at 41. Reduced form: reading up 5.60, interval includes zero." },
    { vi: "Mỗi dòng có cửa sổ riêng nên 5,60 / (−8,66) = −0,65 không đúng bằng −0,71: ước lượng mờ chia hai bước nhảy trong cùng một cửa sổ.", en: "Each row has its own bandwidth, so 5.60 / (−8.66) = −0.65 differs from −0.71: the fuzzy estimate divides both jumps within one window." },
    { vi: "Độ nhạy theo cửa sổ: ước lượng điểm từ −0,49 đến −0,71. Biến chạy rời rạc (10–13 giá trị mỗi bên): rdrobust báo mass points; Kolesár và Rothe (2018) cho cách tính khoảng tin cậy riêng.", en: "Bandwidth sensitivity: point estimates from −0.49 to −0.71. A discrete running variable (10–13 values per side): rdrobust flags mass points; Kolesár and Rothe (2018) offer dedicated intervals." }],
  src: { vi: "Phân tích bổ sung, không có trong bài báo. Sai số cụm theo trường. Nguồn: thuchanh_buoi6.do, mục 5.", en: "Supplementary analysis, not in the paper. Errors clustered by school. Source: thuchanh_buoi6.do, section 5." } },

{ type: "sec", dark: true, chap: { vi: "Phần 4 · Gián đoạn mờ và IV", en: "Part 4 · Fuzzy RD and IV" },
  kick: { vi: "Phần 4", en: "Part 4" }, h: { vi: "Gián đoạn mờ là <em>biến công cụ</em> tại ngưỡng", en: "A fuzzy RD is an <em>instrument</em> at the cut-off" },
  lead: { vi: "Hahn, Todd và van der Klaauw (2001): tác động = bước nhảy của kết quả / bước nhảy của can thiệp. Bước một phải mạnh; vượt ngưỡng chỉ tác động tới điểm qua sĩ số. Ở Israel, vượt ngưỡng còn đem lại thêm ngân sách: một can thiệp chồng gói.", en: "Hahn, Todd and van der Klaauw (2001): effect = jump in the outcome / jump in treatment. The first stage must be strong; crossing must affect scores only through class size. In Israel, crossing also brings budget: a compound treatment." } },

{ type: "text", chap: { vi: "Phần 4 · Gián đoạn mờ và IV", en: "Part 4 · Fuzzy RD and IV" }, fig: "iv",
  kick: { vi: "Angrist và Lavy dùng mọi ngưỡng cùng lúc", en: "Angrist and Lavy use every cut-off at once" },
  h: { vi: "Cùng dữ liệu, <em>bốn câu trả lời</em>", en: "Same data, <em>four answers</em>" },
  pts: [
    { vi: "Biến công cụ f gom cả bốn ngưỡng; kiểm soát tỷ lệ học sinh khó khăn và số học sinh của khối. Bước một rất mạnh: F khoảng 218 với sai số cụm.", en: "The instrument f pools all four cut-offs, controlling for the disadvantaged share and enrollment. The first stage is strong: F about 218 with clustered errors." },
    { vi: "Mỗi học sinh thêm vào lớp làm điểm đọc giảm 0,28 điểm, điểm toán giảm 0,23.", en: "Each extra pupil lowers reading by 0.28 points and math by 0.23." },
    { vi: "Phải kiểm soát số học sinh của khối: trường đông thường ở thành phố, điểm cao hơn. Không kiểm soát, ước lượng −0,158 bị kéo về 0. Kiểm soát bậc hai cho −0,263; tuyến tính từng khúc cho −0,286.", en: "Enrollment must be controlled: big schools are urban and score higher. Without it, the estimate of −0.158 is pulled toward zero. A quadratic gives −0.263; piecewise linear −0.286." }],
  src: { vi: "Bước một 0,704 / 0,542; dạng rút gọn −0,111 / −0,150 (không / có kiểm soát số học sinh khối). Ba cột đầu: sai số thông thường như bài gốc; cột cuối: sai số cụm theo trường (bài gốc dùng hiệu chỉnh Moulton, 0,066).", en: "First stage 0.704 / 0.542; reduced form −0.111 / −0.150 (without / with enrollment control). First three bars: conventional errors as in the paper; last: clustered by school (the paper uses a Moulton correction, 0.066)." } },

{ type: "sec", dark: true, chap: { vi: "Phần 5 · Kiểm tra thiết kế", en: "Part 5 · Design checks" },
  kick: { vi: "Phần 5", en: "Part 5" }, h: { vi: "Hiệu trưởng <em>biết quy tắc</em>", en: "Principals <em>know the rule</em>" },
  lead: { vi: "Số học sinh của khối do trường báo cáo; ngân sách giảng dạy cấp theo số lớp. Trường có 40 em có động cơ báo 41. Năm 2015 Bộ Giáo dục Israel phải gửi công văn cảnh báo; từ 2016 Bộ kiểm tra lại số ghi danh.", en: "Schools report enrollment; teaching budgets follow the number of classes. A school with 40 pupils has a reason to report 41. In 2015 Israel's Ministry of Education issued a warning; from 2016 it audited enrollment." } },

{ type: "text", chap: { vi: "Phần 5 · Kiểm tra thiết kế", en: "Part 5 · Design checks" }, fig: "tests",
  kick: { vi: "Mật độ, biến đầu kỳ, donut, ngưỡng giả", en: "Density, predetermined variables, donut, placebo cut-offs" },
  h: { vi: "Thao túng có làm <em>hỏng kết quả</em> không?", en: "Does manipulation <em>break the result</em>?" },
  pts: [
    { vi: "<b>Mật độ</b> (McCrary 2008): 24 trường có 38–40 em, 44 trường có 41–43 em. Kiểm định nhị thức p = 0,02; rddensity (Cattaneo, Jansson và Ma 2020) cho phép phân phối có độ dốc: p = 0,33.", en: "<b>Density</b> (McCrary 2008): 24 schools with 38–40 pupils, 44 with 41–43. Binomial test p = 0.02; rddensity (Cattaneo, Jansson and Ma 2020), allowing a slope: p = 0.33." },
    { vi: "<b>Biến đầu kỳ</b>: tỷ lệ học sinh khó khăn không nhảy tại 41 (+2,13, khoảng tin cậy −10,64 đến 13,46).", en: "<b>Predetermined variable</b>: the disadvantaged share does not jump at 41 (+2.13, CI −10.64 to 13.46)." },
    { vi: "<b>Donut</b>: bỏ các trường sát ngưỡng. Ước lượng chỉ giảm nhẹ, vẫn có ý nghĩa.", en: "<b>Donut</b>: drop schools nearest the cut-off. The estimate shrinks slightly and stays significant." },
    { vi: "<b>Ngưỡng giả</b> 30 và 60: sĩ số không nhảy, trong khi tại 41 sĩ số rơi rõ. Với điểm đọc, mọi khoảng tin cậy đều rộng, nên phép thử ít thông tin.", en: "<b>Placebo cut-offs</b> at 30 and 60: class size does not jump, while at 41 it falls clearly. For reading, all intervals are wide, so the test says little." }] },

{ type: "table", chap: { vi: "Phần 5 · Kiểm tra thiết kế", en: "Part 5 · Design checks" },
  kick: { vi: "Người phản biện sẽ hỏi", en: "What a referee will ask" },
  h: { vi: "Bộ kiểm tra của <em>một bài RD</em>", en: "The checklist of <em>an RD paper</em>" },
  cols: [{ vi: "Phép kiểm", en: "Check" }, { vi: "Câu hỏi", en: "Question" }, { vi: "Trong câu chuyện Maimonides", en: "In the Maimonides story" }],
  rows: [[{ vi: "Đồ thị", en: "Plot" }, { vi: "Thấy bước nhảy bằng mắt không?", en: "Is the jump visible?" }, { vi: "Rõ ở sĩ số; ở điểm thì nhiễu", en: "Clear for class size; noisy for scores" }],
    [{ vi: "Mật độ", en: "Density" }, { vi: "Đơn vị dồn về một phía ngưỡng?", en: "Do units bunch on one side?" }, { vi: "Có dấu hiệu tại 41", en: "Some sign at 41" }],
    [{ vi: "Biến đầu kỳ", en: "Predetermined" }, { vi: "Đặc điểm có trước có nhảy?", en: "Do baseline traits jump?" }, { vi: "Không", en: "No" }],
    [{ vi: "Donut", en: "Donut" }, { vi: "Bỏ đơn vị sát ngưỡng, kết quả có đổi?", en: "Does dropping near units change it?" }, { vi: "Giảm nhẹ, vẫn có ý nghĩa", en: "Slightly smaller, still significant" }],
    [{ vi: "Ngưỡng giả", en: "Placebo cut-offs" }, { vi: "Có nhảy ở nơi không có quy tắc?", en: "Jumps where there is no rule?" }, { vi: "Không", en: "No" }],
    [{ vi: "Cửa sổ, dạng hàm", en: "Bandwidth, functional form" }, { vi: "Kết quả nhạy với lựa chọn của người nghiên cứu?", en: "Sensitive to researcher choices?" }, { vi: "Ổn định theo cửa sổ; dạng từng khúc cho kết quả yếu hơn", en: "Stable across bandwidths; piecewise form weaker" }],
    [{ vi: "Chồng gói", en: "Compound treatment" }, { vi: "Còn gì khác đổi tại ngưỡng?", en: "Does anything else change?" }, { vi: "Có thể: ngân sách theo số lớp", en: "Possibly: budget per class" }]],
  tcls: "sm",
  note: { vi: "Khi thao túng là điều cần nghiên cứu (ngưỡng thuế), dùng phương pháp dồn cụm: so số đơn vị dồn sát dưới ngưỡng với phân phối không có ngưỡng (Saez 2010; Kleven 2016; Kleven và Waseem 2013).", en: "When manipulation is the object of study (tax thresholds), use bunching: compare the mass just below the threshold with the counterfactual distribution (Saez 2010; Kleven 2016; Kleven and Waseem 2013)." } },

{ type: "sec", dark: true, chap: { vi: "Phần 6 · 20 năm sau", en: "Part 6 · Twenty years on" },
  kick: { vi: "Phần 6 · Angrist, Lavy, Leder-Luis và Shany (2019), AER: Insights", en: "Part 6 · Angrist, Lavy, Leder-Luis and Shany (2019), AER: Insights" },
  h: { vi: "Maimonides Rule Redux: <em>tác động bằng 0</em>", en: "Maimonides Rule Redux: <em>effects of zero</em>" },
  lead: { vi: "243.213 học sinh lớp 5 trong 8.944 lớp, kỳ thi 2002–2011. Bước một vẫn mạnh (khoảng 0,62), nhưng tác động lên điểm gần bằng 0, sai số chỉ khoảng 0,002 SD. Thao túng rõ rệt tại 40 và 80; tính lại số học sinh từ ngày sinh, tác động vẫn bằng 0.", en: "243,213 fifth graders in 8,944 classes, tests from 2002 to 2011. The first stage is still strong (about 0.62), but effects on scores are near zero, with standard errors around 0.002 SD. Clear manipulation at 40 and 80; recomputing enrollment from birth dates still gives zero." } },

{ type: "text", chap: { vi: "Phần 6 · 20 năm sau", en: "Part 6 · Twenty years on" },
  kick: { vi: "Hiểu một kết quả không lặp lại", en: "Understanding a result that does not replicate" },
  h: { vi: "Vậy kết quả năm 1991 <em>sai</em>?", en: "So was the 1991 result <em>wrong</em>?" },
  pts: [
    { vi: "Dữ liệu 1991 cũng có thao túng tại 41, nhưng không liên quan tới thành phần học sinh, và donut không đổi kết quả: thiết kế 1991 vẫn đáng tin.", en: "The 1991 data also show manipulation at 41, but it is unrelated to pupil composition and the donut leaves the result intact: the 1991 design remains credible." },
    { vi: "Giải thích thứ nhất: hàm sản xuất giáo dục đã đổi. Sĩ số trung vị giảm từ 31 (1991) xuống 28 (2002–2011); lớp đã nhỏ thì giảm tiếp ít tác dụng.", en: "First explanation: the education production function changed. Median class size fell from 31 (1991) to 28 (2002–2011); further cuts to small classes do less." },
    { vi: "Giải thích thứ hai: kết quả 1991 có phần may mắn. Kết quả lớp 4 yếu hơn lớp 5; lớp 3 năm 1992 không có tác động. Tác giả kết luận các kết quả bằng 0 tiêu biểu hơn.", en: "Second explanation: 1991 was partly luck. Grade-4 results are weaker than grade 5; grade 3 in 1992 shows no effect. The authors conclude that the zeros are more representative." },
    { vi: "Bài học: thiết kế tốt cho ước lượng đáng tin về đúng mẫu và thời điểm nghiên cứu, không bảo đảm lặp lại nơi khác, lúc khác. Ở nước khác: có tác động ở Bolivia (Urquiola 2006), gần như không ở Ý khi tính gian lận điểm (Angrist, Battistin và Vuri 2017).", en: "Lesson: a good design gives credible estimates for the sample and period studied, not a guarantee elsewhere. Abroad: effects in Bolivia (Urquiola 2006), almost none in Italy once score manipulation is addressed (Angrist, Battistin and Vuri 2017)." }] },

{ type: "code", chap: { vi: "Phần 7 · Stata", en: "Part 7 · Stata" }, cw: 920,
  kick: { vi: "Phần 7 · Tái lập", en: "Part 7 · Replication" },
  h: { vi: "Do-file <em>thuchanh_buoi6.do</em>", en: "Do-file <em>thuchanh_buoi6.do</em>" },
  code: `use data_b06/raw/final5, clear                <span class="c">// grade 5, 1991, class level</span>
lamsach              <span class="c">// clean as in the paper; f = c_size/(int((c_size-1)/40)+1)</span>
reg avgverb classize tipuach                  <span class="c">// Table II</span>
reg classize f tipuach c_size if avgverb < .  <span class="c">// first stage</span>
ivregress 2sls avgverb tipuach c_size (classize = f), vce(cluster schlcode)
ivregress 2sls avgverb tipuach c_size (classize = f) ///
    if !inrange(c_size, 39, 41), vce(cluster schlcode)   <span class="c">// donut</span>
preserve
keep if c_size <= 80                          <span class="c">// around the cut-off 41</span>
rdrobust classize c_size, c(41) vce(cluster schlcode)
rdrobust avgverb c_size, c(41) fuzzy(classize) vce(cluster schlcode)
rdplot avgverb c_size, c(41)
restore
bysort schlcode: keep if _n == 1              <span class="c">// school level</span>
rddensity c_size, c(40.5)`,
  pts: [
    { vi: "Khớp bài gốc: Bảng II (0,221; −0,031), bước một (0,704; 0,542), IV (−0,158; −0,277; toán −0,231), bậc hai (−0,263), donut (−0,234), lớp 4 (−0,133).", en: "Matches the papers: Table II (0.221; −0.031), first stage (0.704; 0.542), IV (−0.158; −0.277; math −0.231), quadratic (−0.263), donut (−0.234), grade 4 (−0.133)." },
    { vi: "Chưa khớp: xu hướng từng khúc, bài ghi −0,190, tái lập −0,286. Bài tập 1.", en: "Not yet matched: piecewise trend, paper −0.190, replication −0.286. Exercise 1." }] },

{ type: "table", chap: { vi: "Phần 8 · Việt Nam", en: "Part 8 · Vietnam" },
  kick: { vi: "Phần 8 · Ai ghi con số biến chạy?", en: "Part 8 · Who records the running variable?" },
  h: { vi: "Những ngưỡng chính sách <em>ở Việt Nam</em>", en: "Policy thresholds <em>in Vietnam</em>" },
  cols: [{ vi: "Ngưỡng", en: "Threshold" }, { vi: "Văn bản", en: "Legal basis" }, { vi: "Biến chạy do ai ghi", en: "Who records it" }, { vi: "Rủi ro thao túng", en: "Manipulation risk" }],
  rows: [[{ vi: "Sĩ số tối đa 35 (tiểu học), 45 (trung học)", en: "Class cap 35 (primary), 45 (secondary)" }, { vi: "Thông tư 15/2026, Điều 16", en: "Circular 15/2026, Art. 16" }, { vi: "Trường báo cáo số học sinh", en: "Schools report enrollment" }, { vi: "Trung bình", en: "Medium" }],
    [{ vi: "Thẻ BHYT trẻ dưới 6 tuổi", en: "Free insurance under age 6" }, "NĐ 36/2005/NĐ-CP", { vi: "Giấy khai sinh; trong khảo sát: hộ tự khai", en: "Birth certificate; in surveys, self-reported" }, { vi: "Thấp đến trung bình", en: "Low to medium" }],
    [{ vi: "Doanh thu miễn thuế hộ kinh doanh: 100 triệu, năm 2026 lên 1 tỷ đồng/năm", en: "Household business tax-free revenue: 100 million, raised to 1 billion VND/year in 2026" }, { vi: "Thông tư 40/2021; NĐ 68/2026 và 141/2026", en: "Circular 40/2021; Decrees 68/2026, 141/2026" }, { vi: "Hộ tự khai", en: "Self-declared" }, { vi: "Cao", en: "High" }],
    [{ vi: "Điểm chuẩn đại học", en: "University admission cut-offs" }, { vi: "Quy chế tuyển sinh", en: "Admission rules" }, { vi: "Hội đồng chấm thi", en: "Exam boards" }, { vi: "Thấp", en: "Low" }],
    [{ vi: "Chuẩn nghèo đa chiều", en: "Multidimensional poverty line" }, { vi: "Nghị định của Chính phủ theo giai đoạn", en: "Government decree per period" }, { vi: "Thôn, xã bình xét", en: "Village and commune review" }, { vi: "Cao", en: "High" }]],
  tcls: "sm",
  note: { vi: "<b>Palmer, Mitra, Mont và Groce (2015)</b>: VHLSS 2006–2010, 18.517 trẻ 0–10 tuổi. Thẻ BHYT làm khám ngoại trú ở cơ sở công tăng 21,7 điểm % (6,5), nội trú 6,8 điểm % (chỉ ở mức 10%). Phê phán: kết quả dựa vào đa thức toàn mẫu; tuổi 6 cũng là tuổi vào lớp 1 (chồng gói); hồi quy cục bộ cho hệ số nhỏ hơn và mất ý nghĩa.", en: "<b>Palmer, Mitra, Mont and Groce (2015)</b>: VHLSS 2006–2010, 18,517 children aged 0–10. Insurance raised public outpatient visits by 21.7 pp (6.5) and inpatient care by 6.8 pp (10% level only). Critique: results rely on global polynomials; age 6 is also school entry (compound treatment); local regressions give smaller, insignificant estimates." } },

{ type: "take", dark: true, chap: { vi: "Khép lại", en: "Wrap-up" },
  kick: { vi: "Ghi nhớ", en: "Takeaways" }, h: { vi: "Năm thông điệp của Buổi 6", en: "Five messages from Session 6" },
  items: [
    { vi: "Một ngưỡng hành chính tạo ra căn cứ nhận dạng: sát ngưỡng, ai được can thiệp gần như là may rủi.", en: "An administrative cut-off creates identification: near it, who is treated is almost luck." },
    { vi: "Giả định trung tâm là kết quả liên tục tại ngưỡng; nó hỏng khi có thao túng hoặc can thiệp chồng gói.", en: "The central assumption is continuity at the cut-off; it fails with manipulation or compound treatments." },
    { vi: "Ước lượng bằng hồi quy tuyến tính cục bộ, chọn cửa sổ bằng dữ liệu, báo cáo khoảng tin cậy vững và nhiều cửa sổ; không dùng đa thức bậc cao trên toàn mẫu.", en: "Estimate by local linear regression with data-driven bandwidths, robust intervals and several bandwidths; avoid global high-order polynomials." },
    { vi: "Gián đoạn mờ là biến công cụ tại ngưỡng: chia bước nhảy của kết quả cho bước nhảy của can thiệp.", en: "A fuzzy RD is an instrument at the cut-off: divide the outcome jump by the treatment jump." },
    { vi: "Tác động ước lượng được là tác động tại ngưỡng; thiết kế tốt không bảo đảm kết quả lặp lại ở nơi khác, lúc khác.", en: "The estimate is local to the cut-off; a good design does not guarantee replication elsewhere or later." }] },

{ type: "end", dark: true, chap: { vi: "Đọc thêm", en: "Further reading" },
  kick: { vi: "Ví dụ đi sâu · RD không gian", en: "Deep dive · spatial RD" },
  h: { vi: "Khi ngưỡng là một đường trên bản đồ: Dell, Lane và Querubin (2018)", en: "When the cut-off is a line on a map: Dell, Lane and Querubin (2018)" },
  lead: { vi: "Chuẩn bị cho Buổi 7: Gertler và cộng sự (2016), chương 8; Abadie (2021), Using Synthetic Controls, JEL 59(2); Sun (2024), Economics Bulletin 44(1).", en: "For Session 7: Gertler et al. (2016), chapter 8; Abadie (2021), Using Synthetic Controls, JEL 59(2); Sun (2024), Economics Bulletin 44(1)." },
  links: [[{ vi: "../papers/dell-lane-querubin-2018.html", en: "../papers/dell-lane-querubin-2018-en.html" }, { vi: "Mở bài trình bày Dell và cộng sự (2018) →", en: "Open the Dell et al. (2018) presentation →" }], ["buoi-07.html", { vi: "Buổi 7 →", en: "Session 7 →" }]] }
]};

window.FIGINIT = function(){
const { T, F, SG, el, tx, clear, C, h, svgIn, arrowDefs, bars, hbars, forest, seg } = H;
const ci = (s, rows, o) => { const c = C(), L = o.L, R = o.R, X = v => L + (v - o.lo) / (o.hi - o.lo) * (R - L), T0 = o.T, rh = o.rh, B = T0 + rows.length * rh;
  H.vgrid(s, X, o.ticks, T0 - 10, B, o.fmt || (v => F(v, 0)));
  rows.forEach((r, i) => { const y = T0 + i * rh + rh / 2, col = r[4] || c.ac, sig = r[2] > 0 || r[3] < 0;
    const g = el("g", { "data-tip": `<div class='tt'>${r[0]}</div>${F(r[1], 2)} [${F(r[2], 2)}; ${F(r[3], 2)}]${r[5] ? "<br>" + r[5] : ""}` }, s);
    el("rect", { x: 0, y: y - rh / 2, width: R + 30, height: rh, fill: i % 2 ? "rgba(35,39,43,.03)" : "transparent" }, g);
    tx(g, L - 14, y + 6, r[0], { "text-anchor": "end", "font-size": o.fs || 16, fill: c.ink, "font-weight": sig ? 700 : 400 });
    el("line", { x1: X(Math.max(o.lo, r[2])), x2: X(Math.min(o.hi, r[3])), y1: y, y2: y, stroke: col, "stroke-width": 4, "stroke-linecap": "round", opacity: sig ? 1 : .55, class: "growx" }, g);
    el("circle", { cx: X(r[1]), cy: y, r: 8, fill: sig ? col : "#fff", stroke: col, "stroke-width": 3 }, g);
    tx(g, X(r[1]), y - 14, F(r[1], 2), { "text-anchor": "middle", "font-size": 14, fill: c.ink2, "font-weight": 600 }); }); };

FIG.saw = (box, sc) => { const c = C(); let e = 41; const msg = sc.querySelector("[data-msg]");
  const ctl = h("label", "ctl ix", `<span style="width:260px">${T({ vi: "Số học sinh của khối e", en: "Grade enrollment e" })}</span><input type="range" min="10" max="170" step="1" value="${e}"><span class="v"></span>`, box);
  ctl.style.padding = "4px 10px"; const inp = ctl.querySelector("input"), v = ctl.querySelector(".v");
  const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const f = x => x / (Math.floor((x - 1) / 40) + 1);
  const draw = () => { clear(s); v.textContent = e; const L = 70, R = 690, T0 = 30, B = 400, X = x => L + (x - 0) / 170 * (R - L), Y = y => B - y / 45 * (B - T0);
    H.hgrid(s, Y, [0, 10, 20, 30, 40], L, R, y => F(y, 0)); [0, 40, 80, 120, 160].forEach(x => tx(s, X(x), B + 24, x, { "text-anchor": "middle", "font-size": 14, fill: c.ink3 }));
    tx(s, (L + R) / 2, B + 50, T({ vi: "số học sinh của khối", en: "grade enrollment" }), { "text-anchor": "middle", "font-size": 15, fill: c.ink3 });
    let d = ""; for (let x = 1; x <= 170; x++) d += (x === 1 ? "M" : (f(x) > f(x - 1) + 5 ? "M" : "L")) + X(x) + " " + Y(f(x));
    el("path", { d, fill: "none", stroke: c.ac, "stroke-width": 3.5 }, s);
    [41, 81, 121, 161].forEach(k => el("line", { x1: X(k), x2: X(k), y1: T0, y2: B, stroke: c.ink3, "stroke-dasharray": "4 6" }, s));
    el("circle", { cx: X(e), cy: Y(f(e)), r: 10, fill: c.ac, stroke: "#fff", "stroke-width": 3 }, s);
    const n = Math.floor((e - 1) / 40) + 1;
    const g = el("g", {}, s); el("rect", { x: 20, y: 470, width: 680, height: 76, rx: 12, fill: "#1d2328" }, g);
    tx(g, 40, 516, T({ vi: `Khối ${e} em → ${n} lớp, mỗi lớp ${F(f(e), 1)} em`, en: `${e} pupils → ${n} class${n > 1 ? "es" : ""} of ${F(f(e), 1)}` }), { "font-size": 22, fill: "#e9b85c", "font-weight": 700 });
    if (msg) msg.innerHTML = T({ vi: "Không có lý do nào khác để điểm đi lên đúng chỗ sĩ số rơi xuống: đó là sức thuyết phục của thiết kế.", en: "Nothing else would make scores rise exactly where class size drops: that is the design's force." }); };
  inp.oninput = () => { e = +inp.value; draw(); }; draw(); };

FIG.ols = (box) => { const s = svgIn(box, "0 0 720 620"), c = C();
  tx(s, 10, 30, T({ vi: "Hệ số của sĩ số trong hồi quy điểm đọc", en: "Class-size coefficient in reading regressions" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
  forest(s, [[T({ vi: "(1) Chỉ có sĩ số", en: "(1) Class size only" }), .221, .026], [T({ vi: "(2) + tỷ lệ học sinh khó khăn", en: "(2) + disadvantaged share" }), -.031, .022], [T({ vi: "(3) + số học sinh của khối", en: "(3) + enrollment" }), -.025, .027]],
    { L: 320, R: 700, T: 80, rh: 110, lo: -.1, hi: .3, ticks: [-.1, 0, .1, .2, .3], fmt: v => F(v, 1), fs: 17 });
  el("rect", { x: 20, y: 470, width: 680, height: 110, rx: 12, fill: "#f7efdf" }, s);
  tx(s, 40, 508, T({ vi: "Lớp đông hơn 1 học sinh đi kèm tỷ lệ học sinh khó khăn", en: "One more pupil per class goes with a share of disadvantaged" }), { "font-size": 17, fill: c.ink2 });
  tx(s, 40, 536, T({ vi: "thấp hơn 0,72 điểm phần trăm.", en: "pupils 0.72 percentage points lower." }), { "font-size": 17, fill: c.ink2 }); };

FIG.toy = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  const rows = [[T({ vi: "Trường đã tách lớp", en: "Schools that split" }), "20", "70", "+50"], [T({ vi: "Sĩ số trung bình", en: "Mean class size" }), "36", "26", T({ vi: "−10: bước một", en: "−10: first stage" })], [T({ vi: "Điểm đọc trung bình", en: "Mean reading score" }), "70", "73", T({ vi: "+3: dạng rút gọn", en: "+3: reduced form" })]];
  const X = [30, 360, 480, 600]; [T({ vi: "Chỉ tiêu", en: "Measure" }), T({ vi: "Khối 40", en: "Grade of 40" }), T({ vi: "Khối 41", en: "Grade of 41" }), T({ vi: "Bước nhảy", en: "Jump" })].forEach((t, j) => tx(s, X[j], 50, t, { "font-size": 16, fill: c.ink3, "font-weight": 700, "text-anchor": j ? "middle" : "start" }));
  rows.forEach((r, i) => { const y = 100 + i * 74; el("rect", { x: 20, y: y - 32, width: 680, height: 60, rx: 10, fill: i ? "#fff" : "#f7efdf" }, s); r.forEach((v, j) => tx(s, X[j], y + 6, v, { "font-size": 19, fill: j === 3 ? c.ac : c.ink, "font-weight": j === 3 || j === 0 ? 700 : 400, "text-anchor": j ? "middle" : "start" })); });
  el("rect", { x: 20, y: 330, width: 680, height: 150, rx: 12, fill: "#1d2328" }, s);
  tx(s, 40, 372, T({ vi: "Ước lượng Wald = dạng rút gọn / bước một", en: "Wald estimate = reduced form / first stage" }), { "font-size": 18, fill: "#e9b85c", "font-weight": 700 });
  tx(s, 40, 414, T({ vi: "= 3 / (−10) = −0,3 điểm cho mỗi học sinh thêm vào lớp", en: "= 3 / (−10) = −0.3 points per extra pupil" }), { "font-size": 21, fill: "#f1ede3", "font-weight": 600 });
  tx(s, 40, 452, T({ vi: "50 trường tách lớp vì quy tắc là nhóm tuân thủ: −0,3 là LATE của họ.", en: "The 50 schools that split because of the rule are compliers: −0.3 is their LATE." }), { "font-size": 16, fill: "#d6d0c3" });
  tx(s, 360, 530, T({ vi: "Nếu mọi trường tuân thủ (gián đoạn sắc): bước một −20, rút gọn +6,", en: "If every school complied (sharp RD): first stage −20, reduced form +6," }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2 });
  tx(s, 360, 556, T({ vi: "tỷ số vẫn là −0,3.", en: "and the ratio is still −0.3." }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2 }); };

FIG.bw = (box, sc) => { const c = C(); let hw = 20;
  const ctl = h("label", "ctl ix", `<span style="width:220px">${T({ vi: "Độ rộng cửa sổ h", en: "Bandwidth h" })}</span><input type="range" min="4" max="50" step="1" value="${hw}"><span class="v"></span>`, box); ctl.style.padding = "4px 10px";
  const inp = ctl.querySelector("input"), v = ctl.querySelector(".v"); const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  let seed = 11; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const P = []; for (let i = 0; i < 220; i++) { const x = rnd() * 100, y = 30 + 25 * Math.sin(x / 32) + .004 * (x - 50) * (x - 50) + (x >= 50 ? 10 : 0) + (rnd() - .5) * 14; P.push([x, y]); }
  const fit = (pts, w) => { let sw = 0, sx = 0, sy = 0, sxx = 0, sxy = 0; pts.forEach(([x, y, ww]) => { sw += ww; sx += ww * x; sy += ww * y; sxx += ww * x * x; sxy += ww * x * y; }); const b = (sw * sxy - sx * sy) / (sw * sxx - sx * sx), a = (sy - b * sx) / sw; return [a, b]; };
  const draw = () => { clear(s); v.textContent = hw; const L = 60, R = 690, T0 = 20, B = 420, X = x => L + x / 100 * (R - L), Y = y => B - (y - 0) / 80 * (B - T0);
    el("rect", { x: X(50 - hw), y: T0, width: X(50 + hw) - X(50 - hw), height: B - T0, fill: c.acl, opacity: .45 }, s);
    el("line", { x1: X(50), x2: X(50), y1: T0, y2: B, stroke: c.ink, "stroke-width": 2, "stroke-dasharray": "6 6" }, s);
    P.forEach(([x, y]) => el("circle", { cx: X(x), cy: Y(y), r: 4, fill: Math.abs(x - 50) <= hw ? (x >= 50 ? c.ac : "#55606a") : "#c7c0b0", opacity: .8 }, s));
    const wl = P.filter(p => p[0] < 50 && p[0] >= 50 - hw).map(([x, y]) => [x - 50, y, 1 - Math.abs(x - 50) / hw]), wr = P.filter(p => p[0] >= 50 && p[0] <= 50 + hw).map(([x, y]) => [x - 50, y, 1 - Math.abs(x - 50) / hw]);
    let jump = NaN; if (wl.length > 3 && wr.length > 3) { const [al, bl] = fit(wl), [ar, br] = fit(wr); jump = ar - al;
      el("path", { d: `M${X(50 - hw)} ${Y(al - bl * hw)} L${X(50)} ${Y(al)}`, stroke: "#55606a", "stroke-width": 4 }, s); el("path", { d: `M${X(50)} ${Y(ar)} L${X(50 + hw)} ${Y(ar + br * hw)}`, stroke: c.ac, "stroke-width": 4 }, s); }
    const n = wl.length + wr.length; el("rect", { x: 20, y: 460, width: 680, height: 80, rx: 12, fill: "#1d2328" }, s);
    tx(s, 40, 508, T({ vi: `Bước nhảy ước lượng: ${isNaN(jump) ? "—" : F(jump, 1)} (thật: 10) · ${n} quan sát trong cửa sổ`, en: `Estimated jump: ${isNaN(jump) ? "—" : F(jump, 1)} (truth: 10) · ${n} observations in the window` }), { "font-size": 19, fill: "#e9b85c", "font-weight": 700 }); };
  inp.oninput = () => { hw = +inp.value; draw(); }; draw();
  const m = sc.querySelector("[data-msg]"); if (m) m.innerHTML = T({ vi: "Kéo cửa sổ thật rộng: đường thẳng phải khớp cả phần cong xa ngưỡng và bước nhảy lệch khỏi 10.", en: "Widen the window: the lines must fit the curve far from the cut-off and the jump drifts from 10." }); };

FIG.cut41 = (box) => { const s = svgIn(box, "0 0 720 620"), c = C();
  tx(s, 10, 30, T({ vi: "Ước lượng tại 41, khoảng tin cậy vững 95% và cửa sổ", en: "Estimates at 41, robust 95% intervals and bandwidths" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
  tx(s, 10, 64, T({ vi: "A · Bước nhảy (sĩ số, điểm đọc)", en: "A · Jumps (class size, reading)" }), { "font-size": 15, fill: c.ink3, "font-weight": 700 });
  ci(s, [[T({ vi: "Sĩ số · h = 9,9", en: "Class size · h = 9.9" }), -8.66, -15.93, -1.28, "#55606a"], [T({ vi: "Điểm đọc · h = 10,8", en: "Reading · h = 10.8" }), 5.60, -1.55, 13.06]], { L: 270, R: 700, T: 90, rh: 70, lo: -20, hi: 15, ticks: [-20, -10, 0, 10], fs: 16 });
  tx(s, 10, 300, T({ vi: "B · Gián đoạn mờ: điểm trên mỗi học sinh", en: "B · Fuzzy RD: points per pupil" }), { "font-size": 15, fill: c.ink3, "font-weight": 700 });
  ci(s, [[T({ vi: "Điểm đọc · h = 13,2", en: "Reading · h = 13.2" }), -.71, -1.79, .16], [T({ vi: "+ tỷ lệ khó khăn · h = 13,7", en: "+ disadvantaged · h = 13.7" }), -.78, -1.68, -.14], [T({ vi: "Điểm toán · h = 14,0", en: "Math · h = 14.0" }), -.60, -1.59, .20], [T({ vi: "IV toàn mẫu (so sánh)", en: "Full-sample IV (reference)" }), -.277, -.277 - 1.96 * .076, -.277 + 1.96 * .076, "#55606a"]],
    { L: 270, R: 700, T: 326, rh: 66, lo: -2, hi: .5, ticks: [-2, -1.5, -1, -.5, 0, .5], fmt: v => F(v, 1), fs: 16 }); };

FIG.iv = (box) => { const s = svgIn(box, "0 0 720 620"), c = C();
  tx(s, 10, 30, T({ vi: "Hệ số của sĩ số lên điểm đọc theo căn cứ nhận dạng", en: "Class-size effect on reading by identification strategy" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
  forest(s, [[T({ vi: "So sánh thô", en: "Naive OLS" }), .221, .026, "", "#9a8f7c"], [T({ vi: "OLS + tỷ lệ khó khăn", en: "OLS + disadvantaged share" }), -.031, .022, "", "#9a8f7c"],
    [T({ vi: "IV, không kiểm soát khối", en: "IV, no enrollment control" }), -.158, .033, "", c.ac], [T({ vi: "IV, có kiểm soát khối", en: "IV, enrollment controlled" }), -.277, .076, T({ vi: "sai số cụm theo trường", en: "clustered by school" }), c.ac]],
    { L: 300, R: 700, T: 80, rh: 100, lo: -.5, hi: .3, ticks: [-.5, -.4, -.3, -.2, -.1, 0, .1, .2, .3], fmt: v => F(v, 1), fs: 17 });
  tx(s, 360, 540, T({ vi: "Hệ số đi từ dương có ý nghĩa sang âm có ý nghĩa", en: "The coefficient moves from significantly positive" }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2 }); tx(s, 360, 566, T({ vi: "khi căn cứ nhận dạng thay đổi.", en: "to significantly negative as identification changes." }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2 }); };

FIG.tests = (box, sc) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const draw = m => { clear(s);
    if (m === "d") { bars(s, { title: T({ vi: "Số trường theo số học sinh của khối", en: "Schools by grade enrollment" }), lo: 0, hi: 50, ticks: [0, 10, 20, 30, 40, 50], y0: 70, y1: 400, fmt: v => F(v, 0),
        items: [{ lab: T({ vi: "38–40 em", en: "38–40 pupils" }), sub: T({ vi: "ngay dưới ngưỡng", en: "just below" }), v: 24, col: "#55606a" }, { lab: T({ vi: "41–43 em", en: "41–43 pupils" }), sub: T({ vi: "ngay trên ngưỡng", en: "just above" }), v: 44, col: c.ac }], valFmt: v => F(v, 0) });
      tx(s, 360, 500, T({ vi: "Nhị thức p = 0,02 · rddensity p = 0,33", en: "Binomial p = 0.02 · rddensity p = 0.33" }), { "text-anchor": "middle", "font-size": 19, fill: c.ink, "font-weight": 700 }); }
    if (m === "o") { tx(s, 10, 30, T({ vi: "Donut: IV toàn mẫu khi bỏ các khối sát ngưỡng", en: "Donut: full-sample IV dropping grades near the cut-off" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
      forest(s, [[T({ vi: "Đầy đủ", en: "Full sample" }), -.277, .076, "", "#55606a"], [T({ vi: "Bỏ 39–41", en: "Drop 39–41" }), -.234, .076], [T({ vi: "Bỏ 38–42", en: "Drop 38–42" }), -.241, .078], [T({ vi: "Bỏ 37–43", en: "Drop 37–43" }), -.215, .078]],
        { L: 260, R: 700, T: 80, rh: 90, lo: -.5, hi: .1, ticks: [-.5, -.4, -.3, -.2, -.1, 0, .1], fmt: v => F(v, 1), fs: 17 }); }
    if (m === "p") { tx(s, 10, 30, T({ vi: "Bước nhảy của sĩ số tại ngưỡng giả và ngưỡng thật", en: "Class-size jump at placebo and real cut-offs" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
      ci(s, [[T({ vi: "30 em (khối ≤ 40)", en: "30 pupils (grades ≤ 40)" }), .37, -3.06, 2.56, "#55606a"], [T({ vi: "60 em (khối 41–80)", en: "60 pupils (grades 41–80)" }), .84, -2.85, 1.71, "#55606a"], [T({ vi: "41 em (ngưỡng thật)", en: "41 pupils (real cut-off)" }), -8.66, -15.93, -1.28]],
        { L: 260, R: 700, T: 80, rh: 100, lo: -18, hi: 4, ticks: [-15, -10, -5, 0], fs: 17 }); } };
  seg(ctl, [["d", { vi: "Mật độ", en: "Density" }], ["o", "Donut"], ["p", { vi: "Ngưỡng giả", en: "Placebo cut-offs" }]], draw, "d"); draw("d"); };
};
