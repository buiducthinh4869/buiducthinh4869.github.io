window.DECK = {
n: 7, accent: "#8e2f4f", accentL: "#ecd2db", accentXL: "#f6e9ee", accent2: "#e7ad62",
title: { vi: "Ghép cặp điểm xu hướng và đối chứng tổng hợp", en: "Propensity score matching and synthetic control" },
lead: { vi: "Khi không bốc thăm, không có biến công cụ, không có nhóm đối chứng tự nhiên, không có ngưỡng, nhà nghiên cứu phải tự tạo nhóm đối chứng từ dữ liệu quan sát. Hai câu chuyện: thử nghiệm NSW dùng để chấm điểm ghép cặp, và Đề xuất 99 của California cho đối chứng tổng hợp.",
  en: "Without a lottery, an instrument, a natural control group or a threshold, the comparison group must be built from observational data. Two stories: the NSW experiment used to grade matching, and California's Proposition 99 for synthetic control." },
slides: [
{ type: "title", chap: "" },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Câu hỏi của buổi học", en: "The question of the session" },
  h: { vi: "Khi không bốc thăm được thì <em>so với ai</em>?", en: "Without a lottery, <em>compare with whom</em>?" },
  pts: [
    { vi: "Phần lớn chương trình ở Việt Nam để đối tượng tự đăng ký: doanh nghiệp xin hỗ trợ xúc tiến xuất khẩu, hộ vay vốn ưu đãi, người lao động học nghề. Người tự đăng ký khác người không đăng ký ở rất nhiều mặt.", en: "Most Vietnamese programs let participants self-select: firms apply for export promotion, households for subsidized credit, workers for vocational training. Applicants differ from non-applicants in many ways." },
    { vi: "Nhiều chính sách khác chỉ áp dụng cho một đơn vị: một tỉnh thí điểm, một thành phố có cơ chế đặc thù, cả một quốc gia.", en: "Other policies apply to a single unit: one pilot province, one city with a special regime, a whole country." },
    { vi: "Hai cách tự tạo nhóm đối chứng: <b>ghép cặp điểm xu hướng</b> khi có nhiều đơn vị, <b>đối chứng tổng hợp</b> khi có một đơn vị.", en: "Two ways to build a comparison group: <b>propensity score matching</b> for many treated units, <b>synthetic control</b> for one." }] },

{ type: "table", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "National Supported Work Demonstration (NSW)", en: "National Supported Work Demonstration (NSW)" },
  h: { vi: "Đáp án thử nghiệm: <em>1.794 USD</em>", en: "The experimental benchmark: <em>$1,794</em>" },
  cols: [{ vi: "Đặc điểm", en: "Characteristic" }, { vi: "Tham gia", en: "Treated" }, { vi: "Đối chứng bốc thăm", en: "Randomized controls" }, { vi: "CPS", en: "CPS" }],
  numCols: [1, 2, 3],
  rows: [[{ vi: "Tuổi", en: "Age" }, { vi: "25,8", en: "25.8" }, { vi: "25,1", en: "25.1" }, { vi: "33,2", en: "33.2" }],
    [{ vi: "Số năm đi học", en: "Years of schooling" }, { vi: "10,3", en: "10.3" }, { vi: "10,1", en: "10.1" }, { vi: "12,0", en: "12.0" }],
    [{ vi: "Thu nhập 1975 (USD)", en: "Earnings 1975 (USD)" }, { vi: "1.532", en: "1,532" }, { vi: "1.267", en: "1,267" }, { vi: "13.651", en: "13,651" }],
    [{ vi: "Không có thu nhập năm 1975 (%)", en: "Zero earnings in 1975 (%)" }, "60", "68", "11"],
    [{ vi: "Thu nhập 1978 (USD)", en: "Earnings 1978 (USD)" }, { vi: "6.349", en: "6,349" }, { vi: "4.555", en: "4,555" }, "–"]],
  hl: [4],
  pts: [
    { vi: "Chương trình liên bang giữa thập niên 1970: 12–18 tháng việc làm có hỗ trợ cho người gặp khó khăn; bốc thăm 1975–1977. Mẫu Dehejia và Wahba: 185 nam tham gia, 260 nam đối chứng.", en: "A mid-1970s federal program: 12–18 months of supported work for disadvantaged people; randomized 1975–1977. Dehejia and Wahba sample: 185 treated and 260 control men." },
    { vi: "LaLonde (1986) bỏ nhóm đối chứng bốc thăm, thay bằng người trong hai cuộc điều tra quốc gia (CPS 15.992 người, PSID 2.490 người), rồi xem các phương pháp không thử nghiệm có tìm lại đáp án không. Kết luận: xa đáp án, nhạy với đặc tả.", en: "LaLonde (1986) dropped the randomized controls, used survey samples instead (CPS 15,992, PSID 2,490), and asked whether non-experimental methods recover the answer. They did not, and they were sensitive to specification." }],
  src: { vi: "Dehejia và Wahba (1999, 2002), Bảng 2; thu nhập USD năm 1982; chênh lệch thử nghiệm 1.794 (633).", en: "Dehejia and Wahba (1999, 2002), Table 2; 1982 dollars; experimental difference 1,794 (633)." } },

{ type: "poll", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Bỏ phiếu trước khi xem kết quả", en: "Vote before seeing the results" },
  h: { vi: "Anh chị dự đoán thế nào?", en: "What is your prediction?" },
  q: { vi: "Biết đáp án thử nghiệm là +1.794 USD. So sánh thu nhập năm 1978 của 185 người tham gia với 15.992 người trong CPS, chênh lệch sẽ là:", en: "The experimental answer is +$1,794. Comparing 1978 earnings of the 185 participants with 15,992 CPS respondents gives:" },
  opts: [["A", { vi: "Khoảng +1.800: điều tra lớn nên trung bình đã đủ đại diện", en: "About +1,800: a large survey is representative" }], ["B", { vi: "Khoảng +5.000: người tự nguyện tham gia năng động hơn", en: "About +5,000: volunteers are more motivated" }], ["C", { vi: "Gần 0", en: "Close to 0" }], ["D", { vi: "Khoảng −8.500: chương trình như thể làm giảm thu nhập", en: "About −8,500: as if the program cut earnings" }]],
  ans: "D",
  reveal: { vi: "<b>Đáp án D: −8.498 USD.</b> Người tham gia NSW khó khăn hơn hẳn người trong CPS, nên thiên lệch tự chọn mang dấu âm, ngược với trực giác người tự nguyện năng động hơn.", en: "<b>Answer D: −$8,498.</b> NSW participants are far more disadvantaged than CPS respondents, so selection bias is negative, against the intuition that volunteers are more motivated." } },

{ type: "text", chap: { vi: "Phần 1 · So sánh thô và hồi quy", en: "Part 1 · Naive and regression" }, fig: "naive",
  kick: { vi: "Phần 1 · Dehejia và Wahba (2002), Bảng 2 và 3", en: "Part 1 · Dehejia and Wahba (2002), Tables 2 and 3" },
  h: { vi: "So sánh thô cho kết quả <em>trái dấu</em>", en: "The naive comparison gets the <em>wrong sign</em>" },
  pts: [
    { vi: "Hồi quy kéo kết quả về gần đáp án hơn, nhưng 1.066 với CPS và 4 với PSID vẫn xa 1.794; hai nguồn đối chứng cho hai kết luận khác nhau.", en: "Regression moves closer, but 1,066 with CPS and 4 with PSID remain far from 1,794; the two control samples disagree." },
    { vi: "Vì sao hồi quy chưa đủ: nó giả định một đường thẳng chung từ người thu nhập 0 tới người 25.000 USD. Phần lớn người CPS ở vùng thu nhập cao, nơi không có người tham gia; đường thẳng được ước lượng ở đó rồi ngoại suy sang vùng của người tham gia.", en: "Why regression falls short: it imposes one line from zero to $25,000 of earnings. Most CPS respondents sit at high earnings where no participant is; the line is fitted there and extrapolated to the participants' region." },
    { vi: "Ghép cặp làm ngược lại: chỉ so người tham gia với người giống họ, bỏ hẳn người CPS không giống ai.", en: "Matching does the opposite: it compares participants only with similar people and discards CPS respondents who resemble no one." }],
  src: { vi: "Biến kiểm soát: tuổi, học vấn, dân tộc, hôn nhân, bằng cấp, thu nhập 1974 và 1975, hai biến chỉ báo không có thu nhập.", en: "Controls: age, schooling, race, marital status, degree, 1974 and 1975 earnings, two zero-earnings indicators." } },

{ type: "sec", dark: true, chap: { vi: "Phần 2 · Điểm xu hướng", en: "Part 2 · The propensity score" },
  kick: { vi: "Phần 2", en: "Part 2" }, h: { vi: "Tìm người <em>giống người tham gia</em>", en: "Find people <em>like the participants</em>" },
  lead: { vi: "Tham số là ATT = E[Y(1) − Y(0) | D = 1], đúng tham số mà thử nghiệm NSW đo. Ghép cặp đoán E[Y(0) | D = 1] từ những người không tham gia giống họ.", en: "The parameter is ATT = E[Y(1) − Y(0) | D = 1], the one the NSW experiment measures. Matching estimates E[Y(0) | D = 1] from similar non-participants." } },

{ type: "table", chap: { vi: "Phần 2 · Điểm xu hướng", en: "Part 2 · The propensity score" },
  kick: { vi: "Giả định nhận dạng · Rosenbaum và Rubin (1983)", en: "Identification · Rosenbaum and Rubin (1983)" },
  h: { vi: "Hai giả định và <em>một định lý</em>", en: "Two assumptions and <em>one theorem</em>" },
  cols: [{ vi: "Giả định", en: "Assumption" }, { vi: "Nội dung", en: "Content" }, { vi: "Kiểm tra được?", en: "Testable?" }],
  rows: [[{ vi: "Độc lập có điều kiện: Y(0) ⊥ D | X", en: "Conditional independence: Y(0) ⊥ D | X" }, { vi: "Trong số người giống nhau về X, việc tham gia không liên quan tới Y(0). Còn gọi là lựa chọn dựa trên biến quan sát được", en: "Among people alike in X, participation is unrelated to Y(0). Also called selection on observables" }, { vi: "<span class='n'>Không</span>: phải biện luận bằng hiểu biết về cách người ta được chọn", en: "<span class='n'>No</span>: argue from how people are selected" }],
    [{ vi: "Chồng lấn: P(D = 1 | X) < 1", en: "Overlap: P(D = 1 | X) < 1" }, { vi: "Mỗi kiểu người tham gia phải có người không tham gia cùng kiểu", en: "Every type of participant has untreated counterparts" }, { vi: "<span class='y'>Có</span>: vẽ phân phối điểm xu hướng hai nhóm", en: "<span class='y'>Yes</span>: plot propensity score distributions" }],
    [{ vi: "Định lý", en: "Theorem" }, { vi: "Nếu Y(0) ⊥ D | X thì Y(0) ⊥ D | p(X), với p(X) = P(D = 1 | X). Không cần ghép theo 10 biến, chỉ cần một con số", en: "If Y(0) ⊥ D | X then Y(0) ⊥ D | p(X), with p(X) = P(D = 1 | X). One number replaces ten covariates" }, { vi: "Điểm xu hướng là điểm cân bằng: X ⊥ D | p(X)", en: "The score is a balancing score: X ⊥ D | p(X)" }]],
  tcls: "sm",
  pts: [
    { vi: "Hệ quả thực hành: đánh giá điểm xu hướng bằng mức cân bằng của X sau ghép, không bằng R² hay ý nghĩa của mô hình logit.", en: "Practical consequence: judge the score by covariate balance after matching, not by the logit's R² or significance." },
    { vi: "Đặc tả của Dehejia và Wahba: logit với tuổi đến bậc ba, học vấn bậc hai, hôn nhân, bằng cấp, dân tộc, thu nhập 1974 và 1975, hai biến không có thu nhập, học vấn × thu nhập 1974. Chỉ dùng biến có trước chương trình; biến quan trọng nhất là thu nhập quá khứ.", en: "Dehejia and Wahba's logit: age to the cube, schooling squared, marriage, degree, race, 1974 and 1975 earnings, two zero-earnings dummies, schooling × 1974 earnings. Only pre-program variables; past earnings matter most." }] },

{ type: "text", chap: { vi: "Phần 2 · Điểm xu hướng", en: "Part 2 · The propensity score" }, fig: "overlap",
  kick: { vi: "Kiểm tra chồng lấn", en: "Checking overlap" },
  h: { vi: "Phần lớn người CPS <em>không giống ai</em> trong NSW", en: "Most CPS respondents <em>resemble no one</em> in NSW" },
  pts: [
    { vi: "12.136 trên 15.992 người CPS có điểm xu hướng thấp hơn điểm thấp nhất của nhóm tham gia. Còn 3.856 người trong vùng chồng lấn.", en: "12,136 of 15,992 CPS respondents have scores below the lowest participant score. 3,856 remain in the region of overlap." },
    { vi: "Ở vùng điểm từ 0,8 trở lên có 36 người tham gia nhưng chỉ 8 người CPS, nên những người CPS ấy sẽ được ghép nhiều lần.", en: "Above a score of 0.8 there are 36 participants but only 8 CPS respondents, who will be matched many times." },
    { vi: "Người tham gia nằm ngoài vùng chồng lấn không có ai để so; bỏ họ thì kết quả chỉ nói về những người còn lại.", en: "Participants outside the overlap have no comparison; dropping them changes whom the estimate describes." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 3 · Ghép cặp", en: "Part 3 · Matching" },
  kick: { vi: "Phần 3", en: "Part 3" }, h: { vi: "Nhiều cách ghép, <em>nhiều kết quả</em>", en: "Many ways to match, <em>many answers</em>" } },

{ type: "table", chap: { vi: "Phần 3 · Ghép cặp", en: "Part 3 · Matching" },
  kick: { vi: "Thuật toán", en: "Algorithms" },
  h: { vi: "Các cách dùng <em>điểm xu hướng</em>", en: "Ways to use the <em>propensity score</em>" },
  cols: [{ vi: "Cách", en: "Method" }, { vi: "Làm gì", en: "What it does" }, { vi: "Đánh đổi", en: "Trade-off" }],
  rows: [[{ vi: "Gần nhất 1:1", en: "Nearest neighbor 1:1" }, { vi: "Mỗi người tham gia lấy một người có điểm gần nhất", en: "Each participant takes the closest score" }, { vi: "Ít thiên lệch, phương sai lớn", en: "Low bias, high variance" }],
    [{ vi: "Gần nhất 1:k", en: "Nearest neighbor 1:k" }, { vi: "Trung bình k người gần nhất", en: "Average of the k closest" }, { vi: "Phương sai nhỏ hơn, cặp xa hơn", en: "Lower variance, worse matches" }],
    [{ vi: "Giới hạn khoảng cách (caliper)", en: "Caliper" }, { vi: "Chỉ ghép nếu chênh lệch điểm dưới một mức", en: "Match only within a score distance" }, { vi: "Bỏ người không có cặp; tác động chỉ của người còn lại", en: "Drops unmatched; changes the population" }],
    [{ vi: "Có hoàn lại", en: "With replacement" }, { vi: "Một người đối chứng dùng nhiều lần", en: "A control can be reused" }, { vi: "Cặp gần hơn, phương sai lớn hơn", en: "Closer matches, more variance" }],
    [{ vi: "Trọng số nghịch đảo (IPW)", en: "Inverse probability weights" }, { vi: "Đối chứng có trọng số p(X)/(1 − p(X))", en: "Controls weighted by p(X)/(1 − p(X))" }, { vi: "Dùng mọi người, nhạy với điểm gần 1", en: "Uses everyone; sensitive to scores near 1" }],
    [{ vi: "Trọng số + hồi quy", en: "Weighting + regression" }, { vi: "Hồi quy có trọng số, thêm biến kiểm soát", en: "Weighted regression with controls" }, { vi: "Đúng nếu ít nhất một trong hai mô hình đúng (vững kép)", en: "Consistent if either model is right (doubly robust)" }]],
  tcls: "sm",
  note: { vi: "Sai số chuẩn: bootstrap thông thường không hợp lệ với ghép gần nhất (Abadie và Imbens 2008). Dùng sai số Abadie–Imbens có tính tới việc điểm xu hướng là ước lượng (2016), lệnh teffects psmatch; psmatch2 chỉ để tham khảo.", en: "Standard errors: the ordinary bootstrap is invalid for nearest-neighbor matching (Abadie and Imbens 2008). Use Abadie–Imbens errors that account for the estimated score (2016), teffects psmatch; psmatch2 is for reference only." } },

{ type: "text", chap: { vi: "Phần 3 · Ghép cặp", en: "Part 3 · Matching" }, fig: "match",
  kick: { vi: "Kết quả thay đổi theo cách ghép", en: "Results move with the matching rule" },
  h: { vi: "Có cách tìm lại 1.794, nhưng <em>không biết trước</em> là cách nào", en: "Some rule recovers 1,794, but <em>no one knows which</em> in advance" },
  pts: [
    { vi: "Với CPS, các cách cho từ 730 tới 1.782 USD; siết caliper xuống 0,001 còn 260 USD và phải bỏ 79 người tham gia.", en: "With CPS, estimates range from $730 to $1,782; a 0.001 caliper gives $260 and drops 79 participants." },
    { vi: "Với PSID, vùng chồng lấn mỏng: kết quả phụ thuộc vào một nhóm nhỏ người đối chứng được ghép nhiều lần (bài gốc có hoàn lại chỉ dùng 56 người PSID).", en: "With PSID, overlap is thin: results hinge on a few controls used repeatedly (the original with-replacement estimate uses only 56 PSID observations)." },
    { vi: "Smith và Todd (2005): kết quả nhạy với mẫu con và đặc tả. Bỏ thu nhập 1974 khỏi mô hình thì ghép 1:1 với CPS cho 1.203 thay vì 730; bỏ số hạng bậc cao cho 1.573. Ghép cặp kết hợp khác biệt kép ổn định hơn.", en: "Smith and Todd (2005): results depend on the subsample and specification. Dropping 1974 earnings moves 1:1 CPS matching from 730 to 1,203; dropping higher-order terms gives 1,573. Matching combined with DiD is more stable." }],
  src: { vi: "Tính bằng thuchanh_buoi7.do; dòng bài gốc theo Dehejia và Wahba (2002), Bảng 2 và 3. Đường đứt nét: đáp án thử nghiệm 1.794.", en: "Computed with thuchanh_buoi7.do; paper rows from Dehejia and Wahba (2002), Tables 2 and 3. Dashed line: the experimental answer, 1,794." } },

{ type: "text", chap: { vi: "Phần 3 · Ghép cặp", en: "Part 3 · Matching" }, fig: "balance",
  kick: { vi: "Chênh lệch chuẩn hóa · ghép 1:1 có hoàn lại", en: "Standardized differences · 1:1 with replacement" },
  h: { vi: "Kiểm tra <em>cân bằng</em> sau ghép", en: "Check <em>balance</em> after matching" },
  pts: [
    { vi: "Chênh lệch chuẩn hóa = chênh lệch trung bình chia độ lệch chuẩn; trị tuyệt đối dưới 0,1 thường được coi là cân bằng tốt.", en: "Standardized difference = mean difference divided by the standard deviation; below 0.1 in absolute value is usually considered balanced." },
    { vi: "Sau ghép, bốn biến vẫn lệch trên 0,1; riêng gốc Mỹ Latinh lệch hơn trước khi ghép.", en: "After matching, four variables remain above 0.1; Hispanic origin is less balanced than before." },
    { vi: "King và Nielsen (2019): ghép theo điểm xu hướng mô phỏng bốc thăm đơn giản, ghép trực tiếp theo X mô phỏng bốc thăm theo khối; cân nhắc khoảng cách Mahalanobis, ghép chính xác sau khi gộp nhóm (CEM) hoặc ước lượng vững kép.", en: "King and Nielsen (2019): score matching mimics simple randomization, direct matching on X mimics blocked randomization; consider Mahalanobis distance, coarsened exact matching or doubly robust estimators." }],
  src: { vi: "tebalance summarize sau teffects psmatch.", en: "tebalance summarize after teffects psmatch." } },

{ type: "table", chap: { vi: "Phần 4 · Giới hạn", en: "Part 4 · Limits" },
  kick: { vi: "Phần 4 · Giới hạn của ghép cặp", en: "Part 4 · Limits of matching" },
  h: { vi: "Điều ghép cặp <em>không làm được</em>", en: "What matching <em>cannot do</em>" },
  cols: [{ vi: "Vấn đề", en: "Issue" }, { vi: "Nội dung", en: "Content" }],
  rows: [[{ vi: "Biến không quan sát được", en: "Unobservables" }, { vi: "Ghép cặp chỉ cân bằng những gì đo được. Động lực, sức khỏe tâm thần, quan hệ xã hội vẫn có thể khác. Về nhận dạng, ghép cặp không mạnh hơn hồi quy: chỉ tránh ngoại suy và giảm phụ thuộc dạng hàm", en: "Matching balances only measured traits. Motivation, mental health and networks may still differ. For identification, matching is no stronger than regression: it only avoids extrapolation and reduces reliance on functional form" }],
    [{ vi: "Cú sụt Ashenfelter (1978)", en: "Ashenfelter's dip (1978)" }, { vi: "Người đi học nghề thường vừa mất việc: NSW có 2.096 USD năm 1974, còn 1.532 USD năm 1975. Ghép theo một năm có thể ghép người tạm sa sút với người nghèo lâu dài; phần hồi phục bị tính nhầm thành tác động. Cần kết quả của nhiều năm trước", en: "Trainees often just lost jobs: NSW earnings were $2,096 in 1974 and $1,532 in 1975. Matching on one year can pair a temporary drop with long-run poverty; recovery is mistaken for impact. Several pre-years are needed" }],
    [{ vi: "Phân tích độ nhạy", en: "Sensitivity analysis" }, { vi: "Một biến ẩn phải mạnh tới đâu mới làm kết quả mất ý nghĩa? Cận Rosenbaum (2002) cho ghép cặp; Oster (2019) cho hồi quy", en: "How strong must a hidden confounder be to overturn the result? Rosenbaum bounds (2002) for matching; Oster (2019) for regression" }],
    [{ vi: "Câu hỏi đầu tiên khi đọc", en: "The first question when reading" }, { vi: "Người ta được chọn vào chương trình thế nào; tác giả có đo được các yếu tố quyết định việc chọn không", en: "How were people selected; do the authors measure what drove selection" }]],
  tcls: "sm" },

{ type: "sec", dark: true, chap: { vi: "Phần 5 · Đối chứng tổng hợp", en: "Part 5 · Synthetic control" },
  kick: { vi: "Phần 5 · Abadie, Diamond và Hainmueller (2010), JASA", en: "Part 5 · Abadie, Diamond and Hainmueller (2010), JASA" },
  h: { vi: "California tăng thuế thuốc lá năm 1988: <em>chỉ một bang</em>", en: "California's 1988 tobacco tax: <em>a single state</em>" },
  lead: { vi: "Đề xuất 99 tăng thuế 25 cent mỗi bao, dành tiền cho giáo dục sức khỏe và truyền thông chống hút thuốc. Trước 1988, doanh số ở California đã giảm nhanh hơn trung bình 38 bang: khác biệt kép với trung bình (−27,3 bao/người) gồm cả phần hai xu hướng đã khác từ trước.", en: "Proposition 99 added 25 cents per pack and funded health education and anti-smoking media. Before 1988, California's sales were already falling faster than the 38-state average: DiD against that average (−27.3 packs per person) includes the pre-existing trend gap." } },

{ type: "text", chap: { vi: "Phần 5 · Đối chứng tổng hợp", en: "Part 5 · Synthetic control" }, fig: "weights",
  kick: { vi: "Một California giả", en: "A fake California" },
  h: { vi: "Năm bang tạo nên <em>California tổng hợp</em>", en: "Five states make <em>synthetic California</em>" },
  pts: [
    { vi: "California tổng hợp = Σ w<sub>j</sub>Y<sub>j</sub>, trọng số không âm và cộng bằng 1: nằm trong phạm vi các bang thật, không ngoại suy.", en: "Synthetic California = Σ w<sub>j</sub>Y<sub>j</sub>, weights non-negative and summing to 1: it stays within the range of real states, no extrapolation." },
    { vi: "Trọng số chọn để khớp California trước 1989 về doanh số thuốc lá và các biến dự báo: thu nhập, giá thuốc lá, tỷ lệ dân 15–24 tuổi, tiêu thụ bia.", en: "Weights match California before 1989 on cigarette sales and predictors: income, cigarette prices, share aged 15–24, beer consumption." },
    { vi: "Nhóm cho: bỏ 4 bang có chương trình kiểm soát lớn, 7 bang tăng thuế từ 50 cent trở lên và Washington D.C.; còn 38 bang.", en: "Donor pool: drop 4 states with large control programs, 7 with tax rises of 50 cents or more, and Washington D.C.; 38 states remain." }],
  src: { vi: "Tính bằng synth (tùy chọn nested); trọng số bài gốc: 0,334; 0,234; 0,199; 0,164; 0,069. Abadie và cộng sự (2010), Bảng 1 và 2.", en: "Computed with synth (nested option); paper weights: 0.334; 0.234; 0.199; 0.164; 0.069. Abadie et al. (2010), Tables 1 and 2." } },

{ type: "text", chap: { vi: "Phần 5 · Đối chứng tổng hợp", en: "Part 5 · Synthetic control" }, fig: "fit",
  kick: { vi: "Độ khớp trước và khoảng cách sau", en: "Pre-period fit and post-period gap" },
  h: { vi: "Khớp sát trước 1989, <em>mở rộng dần</em> sau 1988", en: "Close fit before 1989, a <em>widening gap</em> after 1988" },
  pts: [
    { vi: "Trước 1989, hai đường gần như trùng: sai số dự báo bình phương trung bình (MSPE) chỉ khoảng 3.", en: "Before 1989 the two series nearly coincide: mean squared prediction error (MSPE) of about 3." },
    { vi: "Sau 1988, khoảng cách mở rộng dần, tới −25,7 bao/người năm 2000; trung bình 1989–2000 là −19,0 bao, khoảng 24% mức tiêu thụ của California tổng hợp (bài gốc: khoảng 25%).", en: "After 1988 the gap widens to −25.7 packs per person in 2000; the 1989–2000 average is −19.0 packs, about 24% of synthetic California's consumption (paper: about 25%)." },
    { vi: "Trung bình 38 bang khớp kém hơn ở mọi năm trước can thiệp: đó là lý do không dùng khác biệt kép với trung bình.", en: "The 38-state average fits worse in every pre-period year: the reason not to use DiD against the average." }] },

{ type: "text", chap: { vi: "Phần 6 · Suy luận", en: "Part 6 · Inference" }, fig: "placebo",
  kick: { vi: "Phần 6 · Bang nào cũng có thể là California", en: "Part 6 · Any state could be California" },
  h: { vi: "Suy luận bằng <em>phép thử giả dược</em>", en: "Inference by <em>placebo tests</em>" },
  pts: [
    { vi: "Lần lượt coi từng bang trong 38 bang như thể có Đề xuất 99, tạo bản tổng hợp từ các bang còn lại, ghi khoảng cách. Đây là suy luận hoán vị của Buổi 3.", en: "Treat each of the 38 states in turn as if it passed Proposition 99, build its synthetic version, record the gap. This is Session 3's permutation inference." },
    { vi: "Phải tính độ khớp trước: chia MSPE sau cho MSPE trước. California có tỷ số lớn nhất trong 39 bang (khoảng 130): p = 1/39 ≈ 0,026.", en: "Account for pre-fit by dividing post-MSPE by pre-MSPE. California has the largest ratio of 39 states (about 130): p = 1/39 ≈ 0.026." },
    { vi: "Giả dược theo thời gian (can thiệp giả năm 1980): khoảng cách gần 0 trong 1980–1984 nhưng −3 đến −9 bao trong 1985–1988. Có thể bản tổng hợp từ dữ liệu thập niên 1970 không theo kịp California, cũng có thể California đã thay đổi trước 1988.", en: "In-time placebo (fake treatment in 1980): the gap is near zero in 1980–1984 but −3 to −9 packs in 1985–1988. Either a 1970s-based synthetic control drifts, or California changed before 1988." }] },

{ type: "table", chap: { vi: "Phần 6 · Suy luận", en: "Part 6 · Inference" },
  kick: { vi: "Điều kiện theo Abadie (2021) và các mở rộng", en: "Conditions per Abadie (2021) and extensions" },
  h: { vi: "Khi nào đối chứng tổng hợp <em>đáng tin</em>", en: "When synthetic control is <em>credible</em>" },
  cols: [{ vi: "Điều kiện hoặc mở rộng", en: "Condition or extension" }, { vi: "Nội dung", en: "Content" }],
  rows: [[{ vi: "Chuỗi trước dài, khớp tốt", en: "Long, well-fitted pre-period" }, { vi: "Khớp tốt trong nhiều năm thì khó là do may mắn", en: "A good fit over many years is unlikely to be luck" }],
    [{ vi: "Nhóm cho phù hợp, không lan tỏa", en: "Suitable donors, no spillovers" }, { vi: "Không bị can thiệp tương tự, không cú sốc riêng lớn; can thiệp ở California không làm thay đổi doanh số ở bang cho", en: "No similar treatment or large idiosyncratic shock; California's policy does not move donor sales" }],
    [{ vi: "Không phản ứng đón trước", en: "No anticipation" }, { vi: "Nếu hành vi đổi trước hiệu lực thì lấy mốc sớm hơn", en: "If behavior changes early, move the treatment date" }],
    [{ vi: "Trong phạm vi nhóm cho", en: "Within the donors' range" }, { vi: "Đơn vị được can thiệp không được quá cực đoan, như New Hampshire về doanh số thuốc lá", en: "The treated unit cannot be extreme, as New Hampshire is for cigarette sales" }],
    [{ vi: "SCM bổ sung; SDiD", en: "Augmented SCM; synthetic DiD" }, { vi: "Ben-Michael, Feller và Rothstein (2021) hiệu chỉnh thiên lệch khi khớp kém; Arkhangelsky và cộng sự (2021) kết hợp trọng số đơn vị và thời gian", en: "Ben-Michael, Feller and Rothstein (2021) bias-correct poor fits; Arkhangelsky et al. (2021) combine unit and time weights" }]],
  tcls: "sm" },

{ type: "table", chap: { vi: "Phần 7 · Hai phương pháp", en: "Part 7 · Two methods" },
  kick: { vi: "Phần 7 · So sánh", en: "Part 7 · Comparison" },
  h: { vi: "Đặt hai phương pháp <em>cạnh nhau</em>", en: "The two methods <em>side by side</em>" },
  cols: ["", { vi: "Ghép cặp điểm xu hướng", en: "Propensity score matching" }, { vi: "Đối chứng tổng hợp", en: "Synthetic control" }],
  rows: [[{ vi: "Số đơn vị được can thiệp", en: "Treated units" }, { vi: "Nhiều", en: "Many" }, { vi: "Một hoặc vài", en: "One or a few" }],
    [{ vi: "Dữ liệu cần", en: "Data needed" }, { vi: "Nhiều biến trước can thiệp, nhiều đơn vị đối chứng", en: "Rich pre-treatment covariates, many controls" }, { vi: "Chuỗi thời gian dài trước can thiệp", en: "A long pre-treatment series" }],
    [{ vi: "Giả định chính", en: "Key assumption" }, { vi: "Lựa chọn dựa trên biến quan sát được; chồng lấn", en: "Selection on observables; overlap" }, { vi: "Khớp tốt trước thì tiếp tục khớp nếu không có can thiệp; không lan tỏa", en: "A good pre-fit would persist without treatment; no spillovers" }],
    [{ vi: "Suy luận", en: "Inference" }, { vi: "Sai số Abadie–Imbens; bootstrap với trọng số", en: "Abadie–Imbens errors; bootstrap for weighting" }, { vi: "Giả dược, hoán vị", en: "Placebos, permutation" }],
    [{ vi: "Kiểm tra chính", en: "Main checks" }, { vi: "Cân bằng, chồng lấn", en: "Balance, overlap" }, { vi: "Độ khớp trước, giả dược, bỏ một đơn vị", en: "Pre-fit, placebos, leave-one-out" }]],
  note: { vi: "Bài học: thiết kế quan trọng hơn kỹ thuật. Một nhóm đối chứng tốt (cùng thị trường, cùng nguồn dữ liệu, có kết quả quá khứ) đáng giá hơn mọi thuật toán ghép. Khi bốc thăm được thì ưu tiên bốc thăm.", en: "The lesson: design beats technique. A good comparison group (same market, same data source, past outcomes) is worth more than any matching algorithm. When a lottery is possible, prefer it." } },

{ type: "code", chap: { vi: "Phần 8 · Stata", en: "Part 8 · Stata" }, cw: 940,
  kick: { vi: "Phần 8 · Tái lập", en: "Part 8 · Replication" },
  h: { vi: "Do-file <em>thuchanh_buoi7.do</em>", en: "Do-file <em>thuchanh_buoi7.do</em>" },
  code: `use data_b07/raw/nsw_dw, clear
regress re78 treat                      <span class="c">// experiment: 1,794</span>
ghep cps                                <span class="c">// NSW treated + CPS controls</span>
regress re78 treat                      <span class="c">// naive: -8,498</span>
teffects psmatch (re78) (treat age age2 age3 education educ2 married ///
    nodegree black hispanic re74 re75 u74 u75 educ_re74, logit), ///
    atet nneighbor(1)                   <span class="c">// 730 (886)</span>
tebalance summarize
gen w = cond(treat == 1, 1, ps/(1 - ps))
regress re78 treat [pw = w]             <span class="c">// IPW: 1,782</span>

use data_b07/raw/smoking, clear
tsset state year                        <span class="c">// California: state == 3</span>
synth cigsale lnincome(1980(1)1988) age15to24(1980(1)1988) ///
    retprice(1980(1)1988) beer(1984(1)1988) cigsale(1988) cigsale(1980) ///
    cigsale(1975), trunit(3) trperiod(1989) nested allopt
synth_runner ..., trunit(3) trperiod(1989) gen_vars <span class="c">// 38 placebos</span>`,
  pts: [
    { vi: "Khớp bài gốc: thử nghiệm, so sánh thô, hồi quy, trọng số Utah và Nevada (0,335; 0,235), tỷ số MSPE (129 so với khoảng 130), p = 0,026.", en: "Matches the papers: experiment, naive, regression, Utah and Nevada weights (0.335; 0.235), MSPE ratio (129 vs about 130), p = 0.026." },
    { vi: "Lệch: ghép 1:1 có hoàn lại với CPS cho 730 (886), bài gốc 1.360 (974).", en: "Differs: 1:1 with replacement on CPS gives 730 (886), paper 1,360 (974)." },
    { vi: "Bài tập: ghép không hoàn lại; hồi quy trên vùng chồng lấn; ghép kết hợp DiD với re78 − re75; giả dược năm 1985; bỏ Nevada khỏi nhóm cho.", en: "Exercises: matching without replacement; regression on the overlap region; matching + DiD with re78 − re75; a 1985 placebo; dropping Nevada from donors." }] },

{ type: "table", chap: { vi: "Phần 9 · Việt Nam", en: "Part 9 · Vietnam" },
  kick: { vi: "Phần 9 · Thiết kế của anh chị", en: "Part 9 · Your own design" },
  h: { vi: "Chương trình tự đăng ký và <em>tỉnh thí điểm</em>", en: "Self-selected programs and <em>pilot provinces</em>" },
  cols: ["", { vi: "Ghép cặp: hỗ trợ xúc tiến xuất khẩu", en: "Matching: export promotion support" }, { vi: "Đối chứng tổng hợp: một tỉnh thí điểm", en: "Synthetic control: one pilot province" }],
  rows: [[{ vi: "Dữ liệu", en: "Data" }, { vi: "Danh sách doanh nghiệp được hỗ trợ (Sở Công Thương) nối Điều tra doanh nghiệp theo mã số thuế; ít nhất 2–3 năm trước", en: "Supported-firm lists (provincial trade department) linked to the Enterprise Survey by tax code; at least 2–3 prior years" }, { vi: "Chuỗi cấp tỉnh từ niên giám thống kê, càng dài càng tốt; chú ý chia tách, sáp nhập địa giới", en: "Provincial series from statistical yearbooks, as long as possible; watch boundary splits and mergers" }],
    [{ vi: "Thiết kế", en: "Design" }, { vi: "Ngành, quy mô, tuổi, doanh thu và xuất khẩu các năm trước, sở hữu, huyện; ghép kết hợp khác biệt kép", en: "Industry, size, age, past revenue and exports, ownership, district; matching with DiD" }, { vi: "Bỏ tỉnh có chính sách tương tự hoặc chịu ảnh hưởng trực tiếp (giáp ranh, cùng chuỗi cung ứng)", en: "Drop provinces with similar policies or direct exposure (neighbors, shared supply chains)" }],
    [{ vi: "Mối lo lớn nhất", en: "Main worry" }, { vi: "Tiêu chí của hội đồng xét duyệt và năng lực quản lý không quan sát được", en: "Unobserved selection criteria and managerial ability" }, { vi: "Tỉnh thí điểm thường đặc biệt (lớn nhất, phát triển nhất), có thể nằm ngoài phạm vi các tỉnh khác", en: "Pilot provinces are often special (largest, richest) and may lie outside the donors' range" }],
    [{ vi: "Bài đọc", en: "Reading" }, { vi: "Nguyễn Việt Cường (2017), JID 29(6): lương tối thiểu 2005 và lợi nhuận doanh nghiệp tư nhân", en: "Nguyen Viet Cuong (2017), JID 29(6): the 2005 minimum wage and private firm profits" }, { vi: "Sun (2024), Economics Bulletin 44(1): xuất khẩu lao động từ 1991; khoảng cách GDP bình quân đầu người nới rộng khoảng 10 lần trong 1991–2000", en: "Sun (2024), Economics Bulletin 44(1): labor export from 1991; the per-capita GDP gap widened about tenfold in 1991–2000" }]],
  tcls: "sm" },

{ type: "take", dark: true, chap: { vi: "Khép lại", en: "Wrap-up" },
  kick: { vi: "Ghi nhớ", en: "Takeaways" }, h: { vi: "Năm thông điệp của Buổi 7", en: "Five messages from Session 7" },
  items: [
    { vi: "Không có bốc thăm thì phải tự tạo nhóm đối chứng; thử nghiệm NSW cho thấy so sánh thô có thể sai cả về dấu.", en: "Without a lottery the comparison group must be built; the NSW experiment shows a naive comparison can get even the sign wrong." },
    { vi: "Ghép cặp cần giả định lựa chọn dựa trên biến quan sát được. Nó tránh ngoại suy nhưng không xử lý được biến ẩn.", en: "Matching relies on selection on observables. It avoids extrapolation but cannot handle hidden confounders." },
    { vi: "Điểm xu hướng tốt là điểm làm cân bằng X; luôn báo cáo chồng lấn, cân bằng và nhiều cách ghép.", en: "A good propensity score is one that balances X; always report overlap, balance and several matching rules." },
    { vi: "Đối chứng tổng hợp tạo bản sao có trọng số của đơn vị được can thiệp; chỉ đáng tin khi khớp tốt trong một chuỗi dài trước can thiệp.", en: "Synthetic control builds a weighted copy of the treated unit; it is credible only with a close fit over a long pre-period." },
    { vi: "Với một đơn vị, suy luận bằng phép thử giả dược: California có tỷ số MSPE sau/trước lớn nhất trong 39 bang, p ≈ 0,026.", en: "With one unit, infer by placebo tests: California has the largest post/pre MSPE ratio of 39 states, p ≈ 0.026." }] },

{ type: "end", dark: true, chap: { vi: "Chuẩn bị", en: "Preparation" },
  kick: { vi: "Buổi 8 · chuyên đề", en: "Session 8 · special topic" },
  h: { vi: "Đánh giá tác động của chính sách trước khi ban hành (RIA)", en: "Regulatory impact assessment before a policy is adopted (RIA)" },
  lead: { vi: "Khách mời TS. Đặng Quang Vinh. Đọc lại các phần Việt Nam của Buổi 3–7: mỗi phương pháp trả lời câu hỏi gì cho người soạn chính sách. Working paper: chốt thiết kế nhận dạng, hình chồng lấn và bảng cân bằng hoặc chuỗi trước can thiệp, poster cho hội nghị giữa môn.", en: "Guest speaker Dr. Dang Quang Vinh. Revisit the Vietnam sections of Sessions 3–7: which question each method answers for policymakers. Working paper: fix the identification design, overlap plots and balance tables or pre-period series, and a poster for the mid-course conference." },
  links: [[{ vi: "../papers/abadie-diamond-hainmueller-2010.html", en: "../papers/abadie-diamond-hainmueller-2010-en.html" }, { vi: "Trình bày paper: Abadie, Diamond và Hainmueller (2010) →", en: "Paper presentation: Abadie, Diamond and Hainmueller (2010) →" }], ["../../teaching.html", { vi: "← Trang Giảng dạy", en: "← Teaching page" }], ["https://buiducthinh4869.github.io/econstat/", { vi: "EconStat: cú pháp Stata trên web →", en: "EconStat: Stata syntax on the web →" }]] }
]};

window.FIGINIT = function(){
const { T, F, SG, el, tx, clear, C, h, svgIn, arrowDefs, bars, hbars, forest, seg } = H;

FIG.naive = (box) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const R = [[{ vi: "Đối chứng bốc thăm (chuẩn)", en: "Randomized controls (benchmark)" }, 1794, 633, 1676, 639, "#1d2328"], [{ vi: "CPS, 15.992 người", en: "CPS, 15,992 people" }, -8498, 712, 1066, 554], [{ vi: "PSID, 2.490 người", en: "PSID, 2,490 people" }, -15205, 1155, 4, 1014]];
  const draw = m => { clear(s); tx(s, 10, 30, m === "n" ? T({ vi: "So sánh thô thu nhập 1978 (USD)", en: "Naive difference in 1978 earnings (USD)" }) : T({ vi: "Hồi quy có biến kiểm soát (USD)", en: "Regression with controls (USD)" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
    forest(s, R.map(r => [T(r[0]), m === "n" ? r[1] : r[3], m === "n" ? r[2] : r[4], "", r[5] || c.ac]), { L: 300, R: 700, T: 90, rh: 120, lo: -18000, hi: 4000, ticks: [-15000, -10000, -5000, 0], fmt: v => F(v, 0), fs: 17, ref: 1794 });
    tx(s, 360, 520, T({ vi: "Đường đứt nét: đáp án thử nghiệm 1.794 USD", en: "Dashed line: the experimental answer, $1,794" }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2 }); };
  seg(ctl, [["n", { vi: "So sánh thô", en: "Naive" }], ["r", { vi: "Hồi quy", en: "Regression" }]], draw, "n"); draw("n"); };

FIG.overlap = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  tx(s, 10, 30, T({ vi: "Người CPS theo vị trí điểm xu hướng", en: "CPS respondents by propensity score position" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
  const L = 30, R = 690, X = v => L + v / 15992 * (R - L);
  el("rect", { x: X(0), y: 70, width: X(12136) - X(0), height: 80, fill: "#c7c0b0", class: "growx" }, s); el("rect", { x: X(12136), y: 70, width: X(15992) - X(12136), height: 80, fill: c.ac, class: "growx", style: "animation-delay:.2s" }, s);
  tx(s, X(6068), 118, T({ vi: "12.136 dưới điểm thấp nhất của NSW", en: "12,136 below the lowest NSW score" }), { "text-anchor": "middle", "font-size": 17, fill: c.ink, "font-weight": 700 });
  tx(s, X(14064), 118, "3.856", { "text-anchor": "middle", "font-size": 17, fill: "#fff", "font-weight": 700 });
  tx(s, X(14064), 176, T({ vi: "trong vùng chồng lấn", en: "in the overlap" }), { "text-anchor": "middle", "font-size": 15, fill: c.ac, "font-weight": 600 });
  tx(s, 10, 260, T({ vi: "Vùng điểm từ 0,8 trở lên", en: "Scores of 0.8 and above" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
  bars(s, { lo: 0, hi: 40, ticks: [0, 10, 20, 30, 40], y0: 290, y1: 540, x0: 120, x1: 600, fmt: v => F(v, 0), items: [{ lab: T({ vi: "Người tham gia NSW", en: "NSW participants" }), v: 36, col: c.ac }, { lab: T({ vi: "Người CPS", en: "CPS respondents" }), v: 8, col: "#55606a" }], valFmt: v => F(v, 0) }); };

FIG.match = (box) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const draw = m => { clear(s);
    if (m === "c") { tx(s, 10, 30, T({ vi: "Đối chứng CPS: ước lượng ATT (USD)", en: "CPS controls: ATT estimates (USD)" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
      forest(s, [[T({ vi: "Gần nhất 1:1, có hoàn lại", en: "Nearest 1:1, with replacement" }), 730, 886], [T({ vi: "Bài gốc, có hoàn lại", en: "Original, with replacement" }), 1360, 974, "", "#55606a"], [T({ vi: "Trọng số nghịch đảo", en: "Inverse probability weighting" }), 1782, 0], [T({ vi: "Caliper 0,001 (bỏ 79 người)", en: "Caliper 0.001 (79 dropped)" }), 260, 0], [T({ vi: "Bỏ thu nhập 1974 (Smith–Todd)", en: "Drop 1974 earnings (Smith–Todd)" }), 1203, 0], [T({ vi: "Bỏ số hạng bậc cao", en: "Drop higher-order terms" }), 1573, 0]],
        { L: 320, R: 700, T: 70, rh: 68, lo: -2000, hi: 4000, ticks: [-2000, 0, 2000, 4000], fmt: v => F(v, 0), fs: 16, ref: 1794 }); }
    else { tx(s, 10, 30, T({ vi: "Đối chứng PSID: ước lượng ATT (USD)", en: "PSID controls: ATT estimates (USD)" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
      forest(s, [[T({ vi: "Gần nhất 1:1, có hoàn lại", en: "Nearest 1:1, with replacement" }), 2318, 1155], [T({ vi: "Gần nhất 1:5, có hoàn lại", en: "Nearest 1:5, with replacement" }), 1635, 949], [T({ vi: "Trọng số nghịch đảo", en: "Inverse probability weighting" }), 2869, 887], [T({ vi: "Bài gốc, không hoàn lại", en: "Original, without replacement" }), -916, 1002, "", "#55606a"], [T({ vi: "Bài gốc, có hoàn lại (56 người PSID)", en: "Original, with replacement (56 PSID)" }), 1890, 1791, "", "#55606a"]],
        { L: 320, R: 700, T: 70, rh: 80, lo: -4000, hi: 6000, ticks: [-4000, -2000, 0, 2000, 4000, 6000], fmt: v => F(v, 0), fs: 16, ref: 1794 }); }
    tx(s, 360, 535, T({ vi: "Đường đứt nét: đáp án thử nghiệm 1.794. Không có chấm khoảng: slide gốc không báo sai số.", en: "Dashed line: experimental answer 1,794. Rows without an interval have no reported standard error." }), { "text-anchor": "middle", "font-size": 14.5, fill: c.ink3 }); };
  seg(ctl, [["c", { vi: "CPS", en: "CPS" }], ["p", { vi: "PSID", en: "PSID" }]], draw, "c"); draw("c"); };

FIG.balance = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  const B = [[{ vi: "Tuổi", en: "Age" }, -.80, .02], [{ vi: "Số năm đi học", en: "Schooling" }, -.68, -.23], [{ vi: "Người da đen", en: "Black" }, 2.43, -.09], [{ vi: "Gốc Mỹ Latinh", en: "Hispanic" }, -.05, .16], [{ vi: "Đã kết hôn", en: "Married" }, -1.23, .01], [{ vi: "Không bằng phổ thông", en: "No high-school degree" }, .90, .24], [{ vi: "Thu nhập 1974", en: "Earnings 1974" }, -1.57, .05], [{ vi: "Thu nhập 1975", en: "Earnings 1975" }, -1.75, .02], [{ vi: "Không thu nhập 1974", en: "Zero earnings 1974" }, 1.49, -.14]];
  tx(s, 10, 30, T({ vi: "Chênh lệch chuẩn hóa: trước ghép (xám) và sau ghép 1:1 (màu)", en: "Standardized differences: before (grey) and after 1:1 matching (color)" }), { "font-size": 17, fill: c.ink, "font-weight": 600 });
  const L = 250, R = 700, T0 = 70, rh = 52, X = v => L + (v + 2) / 4.5 * (R - L), Bt = T0 + B.length * rh;
  el("rect", { x: X(-.1), y: T0 - 10, width: X(.1) - X(-.1), height: Bt - T0 + 10, fill: c.ok, opacity: .12 }, s);
  H.vgrid(s, X, [-2, -1, 0, 1, 2], T0 - 10, Bt, v => F(v, 0));
  B.forEach((b, i) => { const y = T0 + i * rh + rh / 2, bad = Math.abs(b[2]) > .1;
    tx(s, L - 14, y + 6, T(b[0]), { "text-anchor": "end", "font-size": 16, fill: c.ink, "font-weight": bad ? 700 : 400 });
    el("line", { x1: X(b[1]), x2: X(b[2]), y1: y, y2: y, stroke: "#c7c0b0", "stroke-width": 3 }, s);
    el("circle", { cx: X(b[1]), cy: y, r: 7, fill: "#c7c0b0" }, s); el("circle", { cx: X(b[2]), cy: y, r: 8, fill: bad ? c.no : c.ok, class: "fadein", style: `animation-delay:${.2 + i * .05}s` }, s); });
  tx(s, 360, Bt + 52, T({ vi: "Dải xanh: |chênh lệch| < 0,1. Chấm đỏ: vẫn lệch sau ghép.", en: "Green band: |difference| < 0.1. Red dots: still imbalanced after matching." }), { "text-anchor": "middle", "font-size": 15.5, fill: c.ink2 }); };

FIG.weights = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  hbars(s, { title: T({ vi: "Trọng số của California tổng hợp (33 bang khác bằng 0)", en: "Synthetic California weights (33 other states at 0)" }), lo: 0, hi: .4, ticks: [0, .1, .2, .3, .4], fmt: v => F(v, 1), L: 180, R: 680, T: 70, rh: 50, valFmt: v => F(v, 3),
    items: [["Utah", .335], ["Nevada", .235], ["Montana", .203], ["Colorado", .160], ["Connecticut", .067]].map(([l, v]) => ({ lab: l, v, col: c.ac })) });
  const rows = [[T({ vi: "Biến dự báo", en: "Predictor" }), "California", T({ vi: "Tổng hợp", en: "Synthetic" }), T({ vi: "TB 38 bang", en: "38-state avg" })], [T({ vi: "Thu nhập (log)", en: "Income (log)" }), 10.08, 9.86, 9.86], [T({ vi: "Giá thuốc lá (cent)", en: "Cigarette price (cents)" }), 89.4, 89.4, 87.3], [T({ vi: "Bia bình quân đầu người", en: "Beer per capita" }), 24.3, 24.2, 23.8]];
  const X = [30, 360, 480, 600]; rows.forEach((r, i) => { const y = 380 + i * 52; if (i) el("rect", { x: 20, y: y - 32, width: 680, height: 44, rx: 8, fill: i % 2 ? "#fff" : "#f6e9ee" }, s);
    r.forEach((v, j) => tx(s, X[j], y, typeof v === "number" ? F(v, j ? (i === 1 ? 2 : 1) : 0) : v, { "font-size": i ? 17 : 14, fill: i ? c.ink : c.ink3, "font-weight": i && j ? 400 : 700, "text-anchor": j ? "middle" : "start" })); }); };

FIG.fit = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  tx(s, 10, 30, T({ vi: "Doanh số thuốc lá trước can thiệp (bao/người/năm)", en: "Pre-period cigarette sales (packs per person per year)" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
  const Y = [[1975, 127.1, 127.1, 132.8], [1980, 120.2, 120.4, 136.6], [1988, 90.1, 91.6, 114.2]];
  const L = 80, R = 690, T0 = 70, B = 380, YY = v => B - (v - 60) / 90 * (B - T0); H.hgrid(s, YY, [60, 90, 120, 150], L, R, v => F(v, 0));
  const cols = [c.ac, "#e7ad62", "#9a8f7c"], names = ["California", T({ vi: "Tổng hợp", en: "Synthetic" }), T({ vi: "TB 38 bang", en: "38-state avg" })];
  Y.forEach((r, i) => { const x = L + (i + .5) * (R - L) / 3; [1, 2, 3].forEach(k => { const xx = x - 75 + (k - 1) * 52; el("rect", { x: xx, y: YY(r[k]), width: 44, height: B - YY(r[k]), fill: cols[k - 1], rx: 4, class: "grow", style: `animation-delay:${.1 + i * .15 + k * .05}s` }, s);
      tx(s, xx + 22, YY(r[k]) - 8, F(r[k], 1), { "text-anchor": "middle", "font-size": 13.5, fill: c.ink, "font-weight": 600 }); }); tx(s, x, B + 26, String(r[0]), { "text-anchor": "middle", "font-size": 17, fill: c.ink, "font-weight": 700 }); });
  names.forEach((n, i) => { el("rect", { x: 100 + i * 190, y: 424, width: 18, height: 18, rx: 4, fill: cols[i] }, s); tx(s, 126 + i * 190, 439, n, { "font-size": 16, fill: c.ink2 }); });
  el("rect", { x: 20, y: 470, width: 680, height: 150, rx: 12, fill: "#1d2328" }, s);
  tx(s, 40, 508, T({ vi: "Sau 1988", en: "After 1988" }), { "font-size": 16, fill: "#e7ad62", "font-weight": 700 });
  tx(s, 40, 546, T({ vi: "Khoảng cách năm 2000: −25,7 bao/người", en: "Gap in 2000: −25.7 packs per person" }), { "font-size": 21, fill: "#f1ede3", "font-weight": 600 });
  tx(s, 40, 584, T({ vi: "Trung bình 1989–2000: −19,0 bao, khoảng 24% mức tổng hợp", en: "Average 1989–2000: −19.0 packs, about 24% of the synthetic level" }), { "font-size": 18, fill: "#d6d0c3" }); };

FIG.placebo = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  hbars(s, { title: T({ vi: "Bỏ một bang: khoảng cách năm 2000 (bao/người)", en: "Leave one out: gap in 2000 (packs per person)" }), lo: -30, hi: 0, ticks: [-30, -20, -10, 0], fmt: v => F(v, 0), L: 290, R: 680, T: 70, rh: 54, valFmt: v => F(v, 1),
    items: [[{ vi: "Bản chính (lồng nhau)", en: "Main (nested)" }, -25.7, "#1d2328"], [{ vi: "Không lồng nhau (mốc)", en: "Not nested (reference)" }, -24.5, "#55606a"], [{ vi: "Bỏ Colorado", en: "Drop Colorado" }, -25.5], [{ vi: "Bỏ Connecticut", en: "Drop Connecticut" }, -24.7], [{ vi: "Bỏ Montana", en: "Drop Montana" }, -24.6], [{ vi: "Bỏ Nevada", en: "Drop Nevada" }, -27.4], [{ vi: "Bỏ Utah", en: "Drop Utah" }, -26.5]].map(([l, v, col]) => ({ lab: T(l), v, col: col || c.ac })) });
  el("rect", { x: 20, y: 500, width: 680, height: 120, rx: 12, fill: "#1d2328" }, s);
  tx(s, 40, 540, T({ vi: "Tỷ số MSPE sau/trước: California lớn nhất trong 39 bang", en: "Post/pre MSPE ratio: California ranks first of 39 states" }), { "font-size": 18, fill: "#f1ede3" });
  tx(s, 40, 584, "p = 1/39 ≈ " + F(.026, 3), { "font-size": 26, fill: "#e7ad62", "font-weight": 700 }); };
};
