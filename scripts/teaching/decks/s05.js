window.DECK = {
n: 5, accent: "#24477a", accentL: "#d3dcec", accentXL: "#e9eef6", accent2: "#e2a64e",
title: { vi: "Khác biệt kép và nghiên cứu sự kiện", en: "Difference-in-differences and event studies" },
lead: { vi: "Năm 1992 New Jersey nâng lương tối thiểu lên 5,05 USD, Pennsylvania bên kia sông giữ 4,25 USD. Card và Krueger dùng hai bang ấy để chất vấn một dự đoán của sách giáo khoa. Ba mươi năm sau, cách ước lượng khác biệt kép đã thay đổi, nhất là khi chính sách đến các nơi vào những thời điểm khác nhau.",
  en: "In 1992 New Jersey raised its minimum wage to $5.05 while Pennsylvania, across the river, kept $4.25. Card and Krueger used the two states to question a textbook prediction. Thirty years on, DiD estimation has changed, above all when policies arrive at different times." },
slides: [
{ type: "title", chap: "" },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Mở đầu · Câu chuyện ở New Jersey", en: "Opening · A story from New Jersey" },
  h: { vi: "Tăng lương tối thiểu thì <em>mất việc làm</em>?", en: "Does a higher minimum wage <em>cost jobs</em>?" },
  pts: [
    { vi: "Mô hình cung cầu cạnh tranh (Stigler 1946): đẩy giá lao động lên trên mức cân bằng thì doanh nghiệp thuê ít người hơn; người chịu thiệt là chính người lương thấp.", en: "The competitive model (Stigler 1946): pushing the wage above equilibrium lowers hiring; low-wage workers bear the loss." },
    { vi: "New Jersey nâng lương tối thiểu lên 5,05 USD/giờ từ 1/4/1992, cao nhất nước Mỹ lúc đó; mức liên bang 4,25 USD. Kinh tế bang đang suy thoái; thống đốc phủ quyết đề xuất chia mức tăng làm hai bước.", en: "New Jersey raised its minimum to $5.05 an hour from 1 April 1992, the highest in the US at the time; the federal level was $4.25. The state was in recession; the governor vetoed a plan to phase the rise in two steps." },
    { vi: "Pennsylvania láng giềng giữ 4,25 USD. Hai bang chung một vùng kinh tế, chung mùa vụ, chung các chuỗi đồ ăn nhanh.", en: "Neighboring Pennsylvania kept $4.25. The two states share a regional economy, seasons and fast-food chains." },
    { vi: "Ở Việt Nam, mỗi lần Hội đồng Tiền lương quốc gia bàn lương tối thiểu vùng, câu hỏi ấy lại được đặt ra.", en: "In Vietnam the same question returns each time the National Wage Council sets regional minimum wages." }],
  src: { vi: "Card và Krueger (1994), American Economic Review 84(4): 772–793, mục I.", en: "Card and Krueger (1994), American Economic Review 84(4): 772–793, Section I." } },

{ type: "table", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Thiết kế", en: "Design" },
  h: { vi: "Hai nhà kinh tế học <em>gọi điện</em> cho 410 cửa hàng", en: "Two economists <em>phoned</em> 410 restaurants" },
  cols: ["", { vi: "Nội dung", en: "Content" }],
  rows: [[{ vi: "Đợt 1", en: "Wave 1" }, { vi: "15/2–4/3/1992: 410 cửa hàng Burger King, KFC, Wendy's, Roy Rogers trả lời (331 ở New Jersey, 79 ở đông Pennsylvania); tỷ lệ trả lời 86,7%", en: "15 Feb–4 Mar 1992: 410 Burger King, KFC, Wendy's and Roy Rogers outlets responded (331 in New Jersey, 79 in eastern Pennsylvania); response rate 86.7%" }],
    [{ vi: "Đợt 2", en: "Wave 2" }, { vi: "5/11–31/12/1992: phỏng vấn lại 399 cửa hàng; biết tình trạng 11 cửa hàng còn lại (6 đóng hẳn, 4 đóng tạm, 1 từ chối)", en: "5 Nov–31 Dec 1992: 399 re-interviewed; the status of the other 11 is known (6 closed, 4 temporarily closed, 1 refused)" }],
    [{ vi: "Vì sao đồ ăn nhanh", en: "Why fast food" }, { vi: "Ngành dùng nhiều lao động lương thấp nhất: khoảng 1/3 cửa hàng trả đúng 4,25 USD (New Jersey 32,2%, Pennsylvania 34,2%); sản phẩm và công nghệ giống nhau; các chuỗi tuân thủ luật lao động", en: "The largest employer of low-wage labor: about a third of outlets paid exactly $4.25 (NJ 32.2%, PA 34.2%); identical products and technology; chains comply with labor law" }],
    [{ vi: "Thước đo", en: "Outcome" }, { vi: "Lao động quy đổi toàn thời gian (FTE) = toàn thời gian + quản lý + 0,5 × bán thời gian", en: "Full-time equivalent employment (FTE) = full-time + managers + 0.5 × part-time" }]] },

{ type: "poll", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Bỏ phiếu trước khi xem dữ liệu", en: "Vote before seeing the data" },
  h: { vi: "Anh chị dự đoán thế nào?", en: "What is your prediction?" },
  q: { vi: "8 tháng sau khi New Jersey tăng lương tối thiểu gần 19%, so với cửa hàng ở Pennsylvania, việc làm ở cửa hàng New Jersey:", en: "Eight months after New Jersey raised its minimum wage by almost 19%, compared with Pennsylvania, employment at New Jersey outlets:" },
  opts: [["A", { vi: "Giảm từ 5% trở lên", en: "Fell by 5% or more" }], ["B", { vi: "Giảm 1–5%", en: "Fell by 1–5%" }], ["C", { vi: "Thay đổi trong khoảng ±1%", en: "Changed by less than ±1%" }], ["D", { vi: "Tăng trên 1%", en: "Rose by more than 1%" }]],
  ans: "D",
  reveal: { vi: "<b>Đáp án D.</b> Việc làm ở New Jersey tăng tương đối 2,76 FTE, khoảng 13%, t = 2,03. Khoảng tin cậy 95% là 0,1 đến 5,4: nên đọc thận trọng hơn câu chữ của tác giả.", en: "<b>Answer D.</b> Relative employment in New Jersey rose by 2.76 FTE, about 13%, t = 2.03. The 95% confidence interval runs from 0.1 to 5.4: read it more cautiously than the authors' wording." } },

{ type: "sec", dark: true, chap: { vi: "Phần 1–2 · Khác biệt kép", en: "Parts 1–2 · DiD" },
  kick: { vi: "Phần 1–2", en: "Parts 1–2" }, h: { vi: "Hai cách so sánh đơn giản <em>đều sai</em>. Ghép lại thì đúng", en: "Two simple comparisons are <em>both wrong</em>. Combined, they work" } },

{ type: "text", chap: { vi: "Phần 1–2 · Khác biệt kép", en: "Parts 1–2 · DiD" }, fig: "did",
  kick: { vi: "Bảng bốn ô của Card và Krueger", en: "Card and Krueger's four cells" },
  h: { vi: "Mỗi cách đơn giản sai <em>theo một kiểu</em>", en: "Each simple comparison fails <em>in its own way</em>" },
  pts: [
    { vi: "<b>Trước–sau trong New Jersey</b> (+0,59) giả định không có lương mới thì việc làm đứng yên; giữa hai đợt có suy thoái và mùa lễ.", en: "<b>Before–after in New Jersey</b> (+0.59) assumes employment would have stayed flat; between waves came recession and the holiday season." },
    { vi: "<b>New Jersey so với Pennsylvania sau tăng lương</b> (−0,14) giả định hai bang giống nhau về mức; cửa hàng New Jersey vốn nhỏ hơn 2,89 FTE.", en: "<b>New Jersey versus Pennsylvania after the rise</b> (−0.14) assumes equal levels; New Jersey outlets were already 2.89 FTE smaller." },
    { vi: "<b>Khác biệt kép</b> dùng mỗi cách để trừ thiên lệch của cách kia: Pennsylvania cho xu hướng chung, thời kỳ trước cho khác biệt sẵn có.", en: "<b>DiD</b> uses each comparison to remove the other's bias: Pennsylvania supplies the common trend, the pre-period the baseline gap." }] },

{ type: "table", chap: { vi: "Phần 1–2 · Khác biệt kép", en: "Parts 1–2 · DiD" },
  kick: { vi: "Tính tay và dạng hồi quy", en: "By hand and by regression" },
  h: { vi: "(21,03 − 20,44) − (21,17 − 23,33) = <em>2,76</em>", en: "(21.03 − 20.44) − (21.17 − 23.33) = <em>2.76</em>" },
  cols: [{ vi: "FTE mỗi cửa hàng", en: "FTE per outlet" }, "Pennsylvania", "New Jersey", { vi: "New Jersey − Pennsylvania", en: "New Jersey − Pennsylvania" }],
  numCols: [1, 2, 3],
  rows: [[{ vi: "Trước", en: "Before" }, { vi: "23,33 (1,35)", en: "23.33 (1.35)" }, { vi: "20,44 (0,51)", en: "20.44 (0.51)" }, { vi: "−2,89 (1,44)", en: "−2.89 (1.44)" }],
    [{ vi: "Sau", en: "After" }, { vi: "21,17 (0,94)", en: "21.17 (0.94)" }, { vi: "21,03 (0,52)", en: "21.03 (0.52)" }, { vi: "−0,14 (1,07)", en: "−0.14 (1.07)" }],
    [{ vi: "Sau − trước", en: "After − before" }, { vi: "−2,16 (1,25)", en: "−2.16 (1.25)" }, { vi: "+0,59 (0,54)", en: "+0.59 (0.54)" }, { vi: "+2,76 (1,36)", en: "+2.76 (1.36)" }]],
  hl: [2],
  pts: [
    { vi: "Dạng hồi quy: Y<sub>it</sub> = β₀ + β₁·NJ<sub>i</sub> + β₂·Sau<sub>t</sub> + δ·(NJ<sub>i</sub> × Sau<sub>t</sub>) + ε<sub>it</sub>. Tái lập: β₀ = 23,33; β₁ = −2,89; β₂ = −2,17; δ = 2,75 (1,31), sai số cụm theo cửa hàng.", en: "Regression form: Y<sub>it</sub> = β₀ + β₁·NJ<sub>i</sub> + β₂·Post<sub>t</sub> + δ·(NJ<sub>i</sub> × Post<sub>t</sub>) + ε<sub>it</sub>. Replication: β₀ = 23.33; β₁ = −2.89; β₂ = −2.17; δ = 2.75 (1.31), errors clustered by outlet." },
    { vi: "Lợi ích của dạng hồi quy: thêm biến kiểm soát, sai số cụm, hiệu ứng cố định cửa hàng (mẫu cân bằng: δ = 2,75, sai số 1,34). Khác biệt kép bằng khoảng 13% việc làm ban đầu ở New Jersey.", en: "The regression adds controls, clustered errors and outlet fixed effects (balanced sample: δ = 2.75, s.e. 1.34). The estimate equals about 13% of initial New Jersey employment." }],
  src: { vi: "Card và Krueger (1994), Bảng 3, hàng 1–3. Tái lập bằng thuchanh_buoi5.do khớp đến chữ số thứ hai; hàng 3 lệch 0,01 do làm tròn.", en: "Card and Krueger (1994), Table 3, rows 1–3. Replication with thuchanh_buoi5.do matches to two decimals; row 3 differs by 0.01 from rounding." } },

{ type: "sec", dark: true, chap: { vi: "Phần 3 · Xu hướng song song", en: "Part 3 · Parallel trends" },
  kick: { vi: "Phần 3", en: "Part 3" }, h: { vi: "Giả định nói về <em>thay đổi</em>, không nói về mức", en: "The assumption is about <em>changes</em>, not levels" },
  lead: { vi: "E[Y<sub>sau</sub>(0) − Y<sub>trước</sub>(0) | NJ] = E[Y<sub>sau</sub>(0) − Y<sub>trước</sub>(0) | PA]. Tham số ước lượng là ATT: tác động lên New Jersey.", en: "E[Y<sub>post</sub>(0) − Y<sub>pre</sub>(0) | NJ] = E[Y<sub>post</sub>(0) − Y<sub>pre</sub>(0) | PA]. The estimand is the ATT: the effect on New Jersey." } },

{ type: "text", chap: { vi: "Phần 3 · Xu hướng song song", en: "Part 3 · Parallel trends" }, fig: "scale",
  kick: { vi: "Mức hay logarit", en: "Levels or logs" },
  h: { vi: "Xu hướng song song <em>phụ thuộc thang đo</em>", en: "Parallel trends <em>depends on the scale</em>" },
  pts: [
    { vi: "Pennsylvania giảm 2,16 trên nền 23,33, tức −9,3%. Nếu New Jersey cũng giảm 9,3% trên nền 20,44, phản chứng là 18,55 chứ không phải 18,28.", en: "Pennsylvania fell by 2.16 from 23.33, or −9.3%. If New Jersey also fell 9.3% from 20.44, the counterfactual is 18.55, not 18.28." },
    { vi: "Theo mức: 2,76. Theo tỷ lệ: khoảng 2,5. Hai giả định song song này không thể cùng đúng khi hai nhóm khác nhau về mức ban đầu.", en: "In levels: 2.76. In proportions: about 2.5. The two parallel-trend assumptions cannot both hold when baseline levels differ." },
    { vi: "Roth và Sant'Anna (2023, Econometrica): song song đúng với mọi thang đo chỉ khi can thiệp gần như ngẫu nhiên hoặc phân phối Y(0) không đổi theo thời gian. Chọn thang đo trước khi xem kết quả.", en: "Roth and Sant'Anna (2023, Econometrica): parallel trends hold on every scale only if treatment is nearly random or the Y(0) distribution is stable over time. Choose the scale before seeing results." }] },

{ type: "table", chap: { vi: "Phần 3 · Xu hướng song song", en: "Part 3 · Parallel trends" },
  kick: { vi: "Năm tình huống hay gặp", en: "Five common threats" },
  h: { vi: "Khi nào xu hướng song song <em>bị vi phạm</em>?", en: "When do parallel trends <em>fail</em>?" },
  cols: [{ vi: "Tình huống", en: "Threat" }, { vi: "Cơ chế", en: "Mechanism" }, { vi: "Ví dụ", en: "Example" }],
  rows: [[{ vi: "Cú sốc riêng", en: "Group-specific shock" }, { vi: "Nhóm can thiệp gặp sự kiện khác cùng lúc", en: "Another event hits the treated group" }, { vi: "Suy thoái ở New Jersey sâu hơn Pennsylvania", en: "A deeper recession in New Jersey" }],
    [{ vi: "Chọn vì kết quả đang xấu", en: "Selection on a dip" }, { vi: "Đơn vị vào chương trình khi Y đang tụt", en: "Units enrol while Y is falling" }, { vi: "Người đi học nghề sau khi mất việc (Ashenfelter 1978)", en: "Trainees enrol after job loss (Ashenfelter 1978)" }],
    [{ vi: "Phản ứng trước", en: "Anticipation" }, { vi: "Đơn vị điều chỉnh khi biết chính sách sắp tới", en: "Units adjust before the policy starts" }, { vi: "Luật thông qua từ 1990, cửa hàng có hai năm chuẩn bị", en: "The law passed in 1990, giving outlets two years" }],
    [{ vi: "Thành phần thay đổi", en: "Changing composition" }, { vi: "Mẫu sau khác mẫu trước", en: "The sample changes" }, { vi: "Cửa hàng đóng cửa, người di cư", en: "Closures, migration" }],
    [{ vi: "Lan tỏa", en: "Spillovers" }, { vi: "Nhóm đối chứng cũng bị tác động", en: "Controls are affected too" }, { vi: "Lao động sang bang bên kia làm việc", en: "Workers commute across the border" }]] },

{ type: "text", chap: { vi: "Phần 3 · Xu hướng song song", en: "Part 3 · Parallel trends" }, fig: "checks",
  kick: { vi: "Ba phép kiểm tra gián tiếp", en: "Three indirect checks" },
  h: { vi: "Không bước nào chứng minh giả định. Mỗi bước <em>loại bớt một giải thích</em>", en: "No step proves the assumption. Each one <em>rules out an explanation</em>" },
  hs: 44,
  pts: [
    { vi: "<b>Nhóm đối chứng thứ hai</b>: cửa hàng New Jersey đã trả từ 5,00 USD gần như không chịu tác động; việc làm của họ giảm 2,16, gần đúng Pennsylvania (−2,28).", en: "<b>A second control group</b>: New Jersey outlets already paying $5.00+ were barely affected; their employment fell 2.16, close to Pennsylvania (−2.28)." },
    { vi: "<b>Bước một</b>: lương khởi điểm ở New Jersey tăng gần đúng tới mức sàn mới, ở Pennsylvania đứng yên. Không có bước này, tác động bằng 0 lên việc làm không nói lên điều gì.", en: "<b>First stage</b>: New Jersey starting wages rose to the new floor; Pennsylvania's did not move. Without this, a zero employment effect means nothing." },
    { vi: "<b>Liều lượng</b>: cửa hàng càng phải tăng lương nhiều, việc làm càng tăng tương đối (biến GAP, Bảng 4).", en: "<b>Dose–response</b>: the larger the required wage rise, the larger the relative employment gain (GAP, Table 4)." },
    { vi: "Thiếu: xu hướng trước can thiệp. Card và Krueger chỉ có một thời kỳ trước.", en: "Missing: pre-trends. Card and Krueger had only one pre-period." }] },

{ type: "text", chap: { vi: "Phần 4 · Suy luận", en: "Part 4 · Inference" }, fig: "bdm",
  kick: { vi: "Phần 4 · Bertrand, Duflo và Mullainathan (2004)", en: "Part 4 · Bertrand, Duflo and Mullainathan (2004)" },
  h: { vi: "Sai số chuẩn phải cụm ở <em>cấp ra chính sách</em>", en: "Cluster at the <em>level where policy is set</em>" },
  pts: [
    { vi: "Dữ liệu khác biệt kép có tự tương quan: bang việc làm cao năm nay thì năm sau cũng cao.", en: "DiD data are serially correlated: a high-employment state this year is high next year too." },
    { vi: "Tạo luật giả ngẫu nhiên trên 21 năm dữ liệu tiền lương: với sai số thông thường, luật giả có ý nghĩa ở mức 5% tới 45% số lần.", en: "Random placebo laws on 21 years of wage data: with conventional errors, a placebo law is significant at 5% in up to 45% of draws." },
    { vi: "Chỉ có hai bang thì sai số cụm cấp bang không dùng được. Sai số 1,36 của Card và Krueger giả định cửa hàng độc lập; cú sốc chung cho cả New Jersey không được phản ánh.", en: "With two states, state-clustered errors are unusable. Card and Krueger's 1.36 assumes independent outlets; a shock common to all of New Jersey is not reflected." },
    { vi: "Hướng xử lý: suy luận hoán vị; Conley và Taber (2011); bootstrap hoang dã theo cụm khi có vài chục cụm; thêm đơn vị can thiệp và đối chứng.", en: "Remedies: permutation inference; Conley and Taber (2011); wild cluster bootstrap with a few dozen clusters; more treated and control units." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 5 · Can thiệp so le", en: "Part 5 · Staggered adoption" },
  kick: { vi: "Phần 5", en: "Part 5" }, h: { vi: "Từ hai bang tới <em>nhiều bang, nhiều năm</em>", en: "From two states to <em>many states and years</em>" },
  lead: { vi: "Y<sub>it</sub> = α<sub>i</sub> + λ<sub>t</sub> + δ·D<sub>it</sub> + ε<sub>it</sub>. Hồi quy hiệu ứng cố định hai chiều (TWFE) là mặc định suốt hai thập kỷ. Với hai nhóm hai thời kỳ, δ đúng bằng khác biệt kép. Với thời điểm so le, δ trộn nhiều phép so sánh.", en: "Y<sub>it</sub> = α<sub>i</sub> + λ<sub>t</sub> + δ·D<sub>it</sub> + ε<sub>it</sub>. Two-way fixed effects (TWFE) was the default for two decades. With two groups and two periods, δ is the DiD. With staggered timing, δ mixes many comparisons." } },

{ type: "table", chap: { vi: "Phần 5 · Can thiệp so le", en: "Part 5 · Staggered adoption" },
  kick: { vi: "Phân rã Goodman-Bacon (2021)", en: "The Goodman-Bacon (2021) decomposition" },
  h: { vi: "TWFE là trung bình có trọng số của <em>nhiều phép so sánh 2 × 2</em>", en: "TWFE is a weighted average of <em>many 2 × 2 comparisons</em>" },
  cols: [{ vi: "Loại so sánh", en: "Comparison" }, { vi: "Nhóm đối chứng", en: "Control group" }, { vi: "Hợp lý?", en: "Valid?" }],
  rows: [[{ vi: "Can thiệp so với chưa bao giờ can thiệp", en: "Treated vs never treated" }, { vi: "Hạt không tăng lương", en: "Counties that never raise wages" }, { vi: "<span class='y'>Có</span>", en: "<span class='y'>Yes</span>" }],
    [{ vi: "Đợt sớm so với đợt muộn, trước khi đợt muộn tăng", en: "Early vs late, before the late group is treated" }, { vi: "Hạt chưa tăng", en: "Not-yet-treated counties" }, { vi: "<span class='y'>Có</span>", en: "<span class='y'>Yes</span>" }],
    [{ vi: "Đợt muộn so với đợt sớm, sau khi đợt sớm đã tăng", en: "Late vs early, after the early group is treated" }, { vi: "Hạt đã bị can thiệp", en: "Already-treated counties" }, { vi: "<span class='n'>Không</span>, nếu tác động thay đổi theo thời gian", en: "<span class='n'>No</span>, if effects change over time" }]],
  hl: [2],
  note: { vi: "Loại thứ ba là <b>so sánh cấm</b>: nếu tác động lớn dần, xu hướng của nhóm đối chứng chứa cả tác động và bị trừ đi. Trọng số phụ thuộc cỡ nhóm và phương sai của D, không phụ thuộc tầm quan trọng chính sách.", en: "The third type is the <b>forbidden comparison</b>: if effects grow, the control group's trend contains treatment effects that get subtracted. Weights depend on group size and the variance of D, not on policy relevance." } },

{ type: "text", chap: { vi: "Phần 5 · Can thiệp so le", en: "Part 5 · Staggered adoption" }, fig: "bacon",
  kick: { vi: "Mô phỏng và dữ liệu mpdta", en: "A simulation and the mpdta data" },
  h: { vi: "Khi tác động <em>lớn dần</em>, TWFE có thể sai xa", en: "When effects <em>grow</em>, TWFE can miss badly" },
  pts: [
    { vi: "Mô phỏng: 300 đơn vị, 10 năm, ba đợt ở năm 3, 6, 9; tác động tăng 0,3 mỗi năm kể từ can thiệp; mọi đơn vị rốt cuộc đều bị can thiệp.", en: "Simulation: 300 units, 10 years, cohorts treated in years 3, 6 and 9; effects grow 0.3 per year since treatment; all units end up treated." },
    { vi: "Dữ liệu mpdta (Callaway và Sant'Anna 2021): log việc làm thanh thiếu niên cấp hạt ở Mỹ, 2003–2007; 309 hạt không tăng lương. Khi có nhóm chưa bao giờ can thiệp chiếm 86% trọng số, TWFE gần với ước lượng mới.", en: "The mpdta data (Callaway and Sant'Anna 2021): log teen employment in US counties, 2003–2007; 309 counties never raise wages. With never-treated comparisons at 86% of the weight, TWFE is close to the new estimators." }] },

{ type: "table", chap: { vi: "Phần 5 · Can thiệp so le", en: "Part 5 · Staggered adoption" },
  kick: { vi: "Các ước lượng mới · chỉ dùng so sánh sạch", en: "New estimators · clean comparisons only" },
  h: { vi: "Không dùng đơn vị đã can thiệp <em>làm đối chứng</em>", en: "Never use already-treated units <em>as controls</em>" },
  cols: [{ vi: "Ước lượng", en: "Estimator" }, { vi: "Ý tưởng", en: "Idea" }, "Stata"],
  rows: [["Callaway & Sant'Anna (2021)", { vi: "ATT riêng từng đợt và từng năm, rồi gộp theo trọng số tự chọn", en: "ATT by cohort and year, then aggregated with chosen weights" }, "csdid"],
    ["Sun & Abraham (2021)", { vi: "Nghiên cứu sự kiện với tương tác đợt × thời gian tương đối", en: "Event study with cohort × relative-time interactions" }, "eventstudyinteract"],
    ["de Chaisemartin & D'Haultfœuille (2020)", { vi: "So đơn vị chuyển trạng thái với đơn vị chưa chuyển", en: "Compare switchers with not-yet switchers" }, "did_multiplegt"],
    ["Borusyak, Jaravel & Spiess (2024)", { vi: "Ước lượng Y(0) từ quan sát chưa bị can thiệp rồi trừ đi", en: "Impute Y(0) from untreated observations and subtract" }, "did_imputation"]],
  pts: [{ vi: "Cái giá: phải chọn nhóm đối chứng (chưa bao giờ hay chưa tới lượt) và cách gộp, rồi báo cáo rõ.", en: "The cost: choosing the control group (never or not yet treated) and the aggregation, and reporting both." }] },

{ type: "text", chap: { vi: "Phần 5 · Can thiệp so le", en: "Part 5 · Staggered adoption" }, fig: "mpdta",
  kick: { vi: "Kết quả trên mpdta", en: "Results on mpdta" },
  h: { vi: "Ba ước lượng, <em>một câu hỏi</em>", en: "Three estimators, <em>one question</em>" },
  pts: [
    { vi: "Việc làm thanh thiếu niên giảm khoảng 4% ở các hạt tăng lương tối thiểu so với các hạt không tăng.", en: "Teen employment falls by about 4% in counties that raise the minimum wage relative to those that do not." },
    { vi: "Tác động khác nhau theo đợt: đợt 2004 có thời gian quan sát dài nhất và tác động lớn nhất.", en: "Effects differ by cohort: the 2004 cohort, observed longest, shows the largest effect." },
    { vi: "Nghiên cứu sự kiện: việc làm giảm dần, tới khoảng −13% sau 2 năm.", en: "Event study: employment declines gradually, to about −13% after two years." }],
  src: { vi: "Tái lập bằng thuchanh_buoi5.do. Sai số cụm theo hạt (TWFE, BJS), bootstrap nhân (CS); CS dùng nhóm chưa bao giờ can thiệp. Ba hệ số theo đợt không kèm sai số trong slide gốc.", en: "Replicated with thuchanh_buoi5.do. Errors clustered by county (TWFE, BJS), multiplier bootstrap (CS); CS uses never-treated controls. The three cohort estimates carry no standard errors in the original slides." } },

{ type: "text", chap: { vi: "Phần 5 · Can thiệp so le", en: "Part 5 · Staggered adoption" },
  kick: { vi: "Đọc nghiên cứu sự kiện cho đúng", en: "Reading an event study correctly" },
  h: { vi: "Bốn lỗi <em>hay gặp</em>", en: "Four <em>common mistakes</em>" },
  pts: [
    { vi: "Kết luận xu hướng song song được chứng minh vì các hệ số trước không có ý nghĩa thống kê: kiểm định ấy thường thiếu sức mạnh; chỉ giữ nghiên cứu qua kiểm định có thể làm thiên lệch nặng thêm (Roth 2022).", en: "Declaring parallel trends proven because pre-period coefficients are insignificant: such tests are often underpowered, and keeping only studies that pass can worsen bias (Roth 2022)." },
    { vi: "Dùng TWFE có biến sớm, biến trễ khi thời điểm so le: hệ số của một năm có thể nhiễm tác động của các năm khác (Sun và Abraham 2021).", en: "Running TWFE with leads and lags under staggered timing: one year's coefficient can be contaminated by other years (Sun and Abraham 2021)." },
    { vi: "Bỏ quên mốc so sánh: mọi hệ số tính so với năm −1. Nếu năm −1 bất thường (phản ứng trước), cả đồ thị lệch theo.", en: "Forgetting the reference period: all coefficients are relative to year −1. If year −1 is unusual (anticipation), the whole plot shifts." },
    { vi: "Đọc các năm xa như năm gần: các năm cuối thường chỉ dựa vào vài đợt sớm, vừa nhiễu vừa có thể không đại diện.", en: "Reading distant years like near ones: late event times rest on a few early cohorts, so they are noisy and may be unrepresentative." }],
  note: { vi: "Thực hành tốt: báo cáo nghiên cứu sự kiện cùng phân tích độ nhạy của Rambachan và Roth (2023), lệnh honestdid.", en: "Good practice: report the event study with the Rambachan and Roth (2023) sensitivity analysis, command honestdid." } },

{ type: "table", chap: { vi: "Phần 6 · Tranh luận", en: "Part 6 · The debate" },
  kick: { vi: "Phần 6 · Một kết quả làm nổ ra tranh luận", en: "Part 6 · A result that started a debate" },
  h: { vi: "Neumark và Wascher đối đầu <em>Card và Krueger</em>", en: "Neumark and Wascher versus <em>Card and Krueger</em>" },
  cols: ["", "Neumark & Wascher (2000)", "Card & Krueger (2000)"],
  rows: [[{ vi: "Dữ liệu", en: "Data" }, { vi: "Sổ lương của khoảng 230 cửa hàng, thu thập sau", en: "Payroll records from about 230 outlets, collected later" }, { vi: "Hồ sơ bảo hiểm thất nghiệp của Cục Thống kê Lao động (ES-202)", en: "BLS unemployment-insurance records (ES-202)" }],
    [{ vi: "Kết quả", en: "Result" }, { vi: "Việc làm ở New Jersey giảm tương đối", en: "Relative employment fell in New Jersey" }, { vi: "Việc làm ở New Jersey tăng ngang hoặc nhanh hơn Pennsylvania một chút", en: "New Jersey employment grew as fast as or slightly faster than Pennsylvania" }],
    [{ vi: "Phê bình chính", en: "Main critique" }, { vi: "Khảo sát qua điện thoại đo việc làm nhiễu", en: "Phone surveys measure employment with noise" }, { vi: "Chênh lệch chủ yếu do một nhóm nhỏ cửa hàng của một chủ nhượng quyền ở Pennsylvania", en: "The gap comes mostly from a few outlets of one Pennsylvania franchisee" }]],
  pts: [
    { vi: "Hai bên cùng dùng khác biệt kép; họ bất đồng về đo lường kết quả và mẫu.", en: "Both sides used DiD; they disagreed on measurement and sample." },
    { vi: "Cengiz, Dube, Lindner và Zipperer (2019, QJE), 138 lần tăng lương cấp bang: số việc làm mất dưới mức lương mới gần bằng số tăng thêm ngay trên mức ấy. Quan điểm phổ biến hiện nay: mức tăng vừa phải thường có tác động nhỏ lên tổng việc làm; với mức tăng lớn, câu hỏi còn mở.", en: "Cengiz, Dube, Lindner and Zipperer (2019, QJE), 138 state increases: jobs lost below the new wage are close to jobs gained just above it. The common view today: moderate increases usually have small effects on total employment; for large increases the question is open." }],
  tcls: "sm" },

{ type: "code", chap: { vi: "Phần 7 · Stata", en: "Part 7 · Stata" }, cw: 900,
  kick: { vi: "Phần 7 · Tái lập", en: "Part 7 · Replication" },
  h: { vi: "Do-file <em>thuchanh_buoi5.do</em>", en: "Do-file <em>thuchanh_buoi5.do</em>" },
  code: `infile sheet chain ... nregs112 using public.dat, clear
gen fte  = empft  + nmgrs  + 0.5*emppt     <span class="c">// full-time equivalents</span>
gen fte2 = empft2 + nmgrs2 + 0.5*emppt2
replace fte2 = 0 if status2 == 3            <span class="c">// permanently closed</span>
rename (fte fte2) (y0 y1)
reshape long y, i(id) j(post)
reg y i.state i.post nj_post, vce(cluster id)   <span class="c">// DiD</span>
reg dfte state i.chain co_owned if mau4         <span class="c">// Table 4, col (ii)</span>

use mpdta.dta, clear                       <span class="c">// staggered adoption</span>
reghdfe lemp D, absorb(countyreal year) vce(cluster countyreal)
bacondecomp lemp D, ddetail
csdid lemp, ivar(countyreal) time(year) gvar(first_treat) never
estat simple
estat event
did_imputation lemp countyreal year Ei, autosample`,
  pts: [
    { vi: "Bảng 3 và Bảng 4 cột (i)–(iv) khớp bài gốc đến chữ số thứ hai.", en: "Table 3 and Table 4 columns (i)–(iv) match the paper to two decimals." },
    { vi: "Cột (v), thêm biến vùng: tái lập 11,98 (7,42), bài gốc 11,91 (7,39). Chưa rõ vì sao lệch: bài tập 1.", en: "Column (v), with region dummies: 11.98 (7.42) versus 11.91 (7.39). The gap is unexplained: exercise 1." },
    { vi: "Bài tập khác: khác biệt kép theo logarit; liều lượng với cửa hàng 4,26–4,99 USD; csdid với nhóm chưa tới lượt; honestdid.", en: "Other exercises: DiD in logs; dose–response with $4.26–4.99 outlets; csdid with not-yet-treated controls; honestdid." }] },

{ type: "table", chap: { vi: "Phần 8 · Việt Nam", en: "Part 8 · Vietnam" },
  kick: { vi: "Phần 8 · Thiết kế của anh chị", en: "Part 8 · Your own design" },
  h: { vi: "Lương tối thiểu vùng: một <em>phòng thí nghiệm</em> có sẵn", en: "Regional minimum wages: a ready-made <em>laboratory</em>" },
  cols: [{ vi: "Nghiên cứu", en: "Study" }, { vi: "Can thiệp", en: "Intervention" }, { vi: "Thiết kế", en: "Design" }],
  rows: [["McCaig (2011), JIE 85(1)", { vi: "Mỹ cắt thuế với hàng Việt Nam theo Hiệp định thương mại song phương 2001", en: "US tariff cuts on Vietnamese goods under the 2001 bilateral trade agreement" }, { vi: "Khác biệt kép với cường độ liên tục theo tỉnh; kết quả là tỷ lệ nghèo 2002–2004", en: "Continuous-intensity DiD by province; outcome: poverty 2002–2004" }],
    ["McCaig & Pavcnik (2018), AER 108(7)", { vi: "Cùng cú sốc thương mại", en: "The same trade shock" }, { vi: "Phân bổ lao động giữa khu vực chính thức và phi chính thức", en: "Labor reallocation between formal and informal sectors" }],
    [{ vi: "Nguyễn Việt Cường (2017), JID 29(6)", en: "Nguyen Viet Cuong (2017), JID 29(6)" }, { vi: "Tăng lương tối thiểu năm 2005", en: "The 2005 minimum wage increase" }, { vi: "Ghép điểm xu hướng kết hợp khác biệt kép; lợi nhuận doanh nghiệp tư nhân", en: "Propensity score matching with DiD; private firm profits" }]],
  pts: [
    { vi: "Lương tối thiểu chia 4 vùng, điều chỉnh định kỳ bằng nghị định, kèm danh sách địa bàn chuyển vùng: cùng một năm, huyện chuyển vùng chịu mức tăng lớn hơn huyện lân cận, giống biến GAP.", en: "Minimum wages vary across four regions, revised by decree with lists of districts changing region: in the same year a reclassified district faces a larger rise than its neighbors, much like GAP." },
    { vi: "Dữ liệu: Điều tra doanh nghiệp, Điều tra lao động việc làm, VHLSS. Thử thách: chọn nhóm đối chứng, đếm số cụm, xử lý thời điểm so le.", en: "Data: Enterprise Survey, Labor Force Survey, VHLSS. Challenges: choosing controls, counting clusters, handling staggered timing." }],
  tcls: "sm" },

{ type: "take", dark: true, chap: { vi: "Khép lại", en: "Wrap-up" },
  kick: { vi: "Ghi nhớ", en: "Takeaways" }, h: { vi: "Năm thông điệp của Buổi 5", en: "Five messages from Session 5" },
  items: [
    { vi: "Trước–sau lẫn tác động với xu hướng chung; so sánh hai nhóm sau can thiệp lẫn tác động với khác biệt sẵn có. Khác biệt kép trừ được cả hai nếu hai nhóm cùng xu hướng.", en: "Before–after mixes the effect with the common trend; post-period comparisons mix it with baseline gaps. DiD removes both if trends are parallel." },
    { vi: "Xu hướng song song nói về Y(0), không kiểm định trực tiếp được; biện luận bằng nhóm đối chứng hợp lý, giả dược, liều lượng, xu hướng trước. Giả định phụ thuộc thang đo.", en: "Parallel trends concern Y(0) and cannot be tested directly; argue them with sound controls, placebos, dose–response and pre-trends. The assumption depends on the scale." },
    { vi: "Sai số chuẩn phải cụm ở cấp ra chính sách; ít cụm thì cần cách suy luận khác.", en: "Cluster standard errors at the policy level; with few clusters use other inference." },
    { vi: "Thời điểm so le và tác động thay đổi theo thời gian làm TWFE sai lệch; dùng ước lượng mới và phân rã Goodman-Bacon.", en: "Staggered timing with time-varying effects biases TWFE; use the new estimators and the Goodman-Bacon decomposition." },
    { vi: "Nghiên cứu sự kiện cho thấy tác động theo thời gian; hệ số trước can thiệp gần 0 là dấu hiệu tốt, không phải chứng minh.", en: "Event studies trace effects over time; pre-period coefficients near zero are a good sign, not a proof." }] },

{ type: "end", dark: true, chap: { vi: "Đọc thêm", en: "Further reading" },
  kick: { vi: "Ví dụ đi sâu", en: "Deep dive" },
  h: { vi: "Bài trình bày đầy đủ về Card và Krueger (1994)", en: "The full presentation of Card and Krueger (1994)" },
  lead: { vi: "Chuẩn bị cho Buổi 6: Gertler và cộng sự (2016), chương 6; Cattaneo, Idrobo và Titiunik (2020); Palmer, Mitra, Mont và Groce (2015), Social Science & Medicine 145.", en: "For Session 6: Gertler et al. (2016), chapter 6; Cattaneo, Idrobo and Titiunik (2020); Palmer, Mitra, Mont and Groce (2015), Social Science & Medicine 145." },
  links: [[{ vi: "../papers/card-krueger-1994.html", en: "../papers/card-krueger-1994-en.html" }, { vi: "Mở bài trình bày Card và Krueger (1994) →", en: "Open the Card and Krueger (1994) presentation →" }], ["buoi-06.html", { vi: "Buổi 6 →", en: "Session 6 →" }]] }
]};

window.FIGINIT = function(){
const { T, F, SG, el, tx, clear, C, h, svgIn, arrowDefs, bars, hbars, forest, seg } = H;

FIG.did = (box, sc) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const nj = [20.44, 21.03], pa = [23.33, 21.17], cf = 20.44 + (21.17 - 23.33);
  const draw = m => { clear(s); arrowDefs(s, "d5a", c.ok); arrowDefs(s, "d5b", c.ink);
    const L = 90, R = 690, T0 = 50, B = 420, X = k => k ? 560 : 220, Y = v => B - (v - 17) / 8 * (B - T0);
    H.hgrid(s, Y, [17, 19, 21, 23, 25], L, R, v => F(v, 0));
    tx(s, X(0), B + 28, T({ vi: "2–3/1992", en: "Feb–Mar 1992" }), { "text-anchor": "middle", "font-size": 17, fill: c.ink2 }); tx(s, X(1), B + 28, T({ vi: "11–12/1992", en: "Nov–Dec 1992" }), { "text-anchor": "middle", "font-size": 17, fill: c.ink2 });
    el("line", { x1: 390, x2: 390, y1: T0, y2: B, stroke: c.no, "stroke-width": 2, "stroke-dasharray": "6 6" }, s); tx(s, 396, T0 + 16, T({ vi: "1/4: luật có hiệu lực", en: "1 Apr: law in force" }), { "font-size": 15, fill: c.no, "font-weight": 600 });
    const op = m === "a" ? .25 : 1;
    el("path", { d: `M${X(0)} ${Y(pa[0])} L${X(1)} ${Y(pa[1])}`, stroke: "#55606a", "stroke-width": 5, fill: "none", opacity: op }, s);
    el("path", { d: `M${X(0)} ${Y(nj[0])} L${X(1)} ${Y(nj[1])}`, stroke: c.ac, "stroke-width": 5, fill: "none" }, s);
    const pt = (k, v, col, lab, dy, o = 1) => { el("circle", { cx: X(k), cy: Y(v), r: 9, fill: "#fff", stroke: col, "stroke-width": 4, opacity: o }, s); tx(s, X(k) + (k ? 16 : -16), Y(v) + dy, lab, { "text-anchor": k ? "start" : "end", "font-size": 17, fill: col, "font-weight": 700, opacity: o }); };
    pt(0, pa[0], "#55606a", "PA " + F(pa[0]), 6, op); pt(1, pa[1], "#55606a", "PA " + F(pa[1]), -12, op); pt(0, nj[0], c.ac, "NJ " + F(nj[0]), 6); pt(1, nj[1], c.ac, "NJ " + F(nj[1]), 22);
    let banner;
    if (m === "a") { el("line", { x1: X(0), x2: X(1) + 30, y1: Y(nj[0]), y2: Y(nj[0]), stroke: c.ac, "stroke-dasharray": "5 6" }, s); banner = T({ vi: "Thay đổi ở New Jersey: +0,59 FTE", en: "Change in New Jersey: +0.59 FTE" }); }
    if (m === "b") banner = T({ vi: "NJ − PA tháng 11: −0,14 · tháng 2: −2,89", en: "NJ − PA in November: −0.14 · in February: −2.89" });
    if (m === "c") { el("path", { d: `M${X(0)} ${Y(nj[0])} L${X(1)} ${Y(cf)}`, stroke: c.ac, "stroke-width": 4, "stroke-dasharray": "10 8", fill: "none", opacity: .7 }, s);
      el("circle", { cx: X(1), cy: Y(cf), r: 7, fill: "#fff", stroke: c.ac, "stroke-width": 3 }, s); tx(s, X(1) + 16, Y(cf) + 6, T({ vi: "phản chứng 18,28", en: "counterfactual 18.28" }), { "font-size": 16, fill: c.ac });
      el("path", { d: `M${X(1) - 30} ${Y(cf) - 10} L${X(1) - 30} ${Y(nj[1]) + 14}`, stroke: c.ok, "stroke-width": 4, "marker-end": "url(#d5a)" }, s);
      banner = T({ vi: "Khác biệt kép: (+0,59) − (−2,16) = +2,76 FTE", en: "DiD: (+0.59) − (−2.16) = +2.76 FTE" }); }
    el("rect", { x: 20, y: 476, width: 680, height: 64, rx: 12, fill: m === "c" ? c.ok : "#1d2328" }, s);
    tx(s, 360, 516, banner, { "text-anchor": "middle", "font-size": 20, fill: "#fff", "font-weight": 700 }); };
  seg(ctl, [["a", { vi: "NJ trước–sau", en: "NJ before–after" }], ["b", { vi: "NJ với PA, sau", en: "NJ vs PA, after" }], ["c", { vi: "Khác biệt kép", en: "DiD" }]], draw, "a"); draw("a"); };

FIG.scale = (box) => { const c = C(), s = svgIn(box, "0 0 720 640");
  tx(s, 10, 30, T({ vi: "Phản chứng cho New Jersey theo hai thang đo", en: "New Jersey counterfactual on two scales" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
  bars(s, { lo: 17, hi: 22, ticks: [17, 18, 19, 20, 21, 22], y0: 70, y1: 430, fmt: v => F(v, 0),
    items: [{ lab: T({ vi: "Thực tế NJ, sau", en: "Actual NJ, after" }), v: 21.03, col: c.ac }, { lab: T({ vi: "Phản chứng theo mức", en: "Counterfactual, levels" }), sub: T({ vi: "20,44 − 2,16", en: "20.44 − 2.16" }), v: 18.28, col: "#55606a" }, { lab: T({ vi: "Phản chứng theo tỷ lệ", en: "Counterfactual, logs" }), sub: T({ vi: "20,44 × (1 − 9,3%)", en: "20.44 × (1 − 9.3%)" }), v: 18.55, col: "#9a8f7c" }] });
  el("rect", { x: 20, y: 520, width: 680, height: 96, rx: 12, fill: "#1d2328" }, s);
  tx(s, 40, 558, T({ vi: "Tác động theo mức: 2,76 FTE", en: "Effect in levels: 2.76 FTE" }), { "font-size": 19, fill: "#e2a64e", "font-weight": 700 });
  tx(s, 40, 592, T({ vi: "Tác động theo tỷ lệ: khoảng 2,5 FTE", en: "Effect in proportions: about 2.5 FTE" }), { "font-size": 19, fill: "#f1ede3" }); };

FIG.checks = (box, sc) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const draw = m => { clear(s);
    if (m === "a") bars(s, { title: T({ vi: "Thay đổi FTE mỗi cửa hàng, tháng 2 → 11 (mẫu cân bằng)", en: "Change in FTE per outlet, Feb → Nov (balanced sample)" }), lo: -3, hi: 2, ticks: [-3, -2, -1, 0, 1, 2], y0: 70, y1: 420, fmt: v => SG(v, 0),
        items: [{ lab: "Pennsylvania", v: -2.28, col: "#55606a" }, { lab: T({ vi: "NJ, lương ≥ 5,00", en: "NJ, wage ≥ 5.00" }), sub: T({ vi: "gần như không bị tác động", en: "barely affected" }), v: -2.16, col: "#9a8f7c" }, { lab: T({ vi: "NJ, đúng 4,25", en: "NJ, exactly 4.25" }), sub: T({ vi: "tăng lương 18,8%", en: "wage +18.8%" }), v: 1.21, col: c.ac }], valFmt: v => SG(v, 2) });
    if (m === "b") { tx(s, 10, 30, T({ vi: "Lương khởi điểm bình quân (USD/giờ)", en: "Mean starting wage (USD/hour)" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
      const L = 100, R = 680, T0 = 70, B = 420, X = k => k ? 520 : 260, Y = v => B - (v - 4.4) / .8 * (B - T0);
      H.hgrid(s, Y, [4.4, 4.6, 4.8, 5.0, 5.2], L, R, v => F(v, 1));
      [[4.63, 4.62, "#55606a", "PA"], [4.61, 5.08, c.ac, "NJ"]].forEach(([a, b, col, lab]) => { el("path", { d: `M${X(0)} ${Y(a)} L${X(1)} ${Y(b)}`, stroke: col, "stroke-width": 5 }, s);
        [[0, a], [1, b]].forEach(([k, v]) => { el("circle", { cx: X(k), cy: Y(v), r: 9, fill: "#fff", stroke: col, "stroke-width": 4 }, s); tx(s, X(k) + (k ? 16 : -16), Y(v) + 6, `${lab} ${F(v, 2)}`, { "text-anchor": k ? "start" : "end", "font-size": 17, fill: col, "font-weight": 700 }); }); });
      el("line", { x1: L, x2: R, y1: Y(5.05), y2: Y(5.05), stroke: c.no, "stroke-dasharray": "6 6" }, s); tx(s, R, Y(5.05) - 8, T({ vi: "mức sàn mới 5,05", en: "new floor 5.05" }), { "text-anchor": "end", "font-size": 15, fill: c.no });
      tx(s, X(0), B + 28, T({ vi: "Trước", en: "Before" }), { "text-anchor": "middle", "font-size": 17, fill: c.ink2 }); tx(s, X(1), B + 28, T({ vi: "Sau", en: "After" }), { "text-anchor": "middle", "font-size": 17, fill: c.ink2 });
      tx(s, 360, 500, T({ vi: "Giá một suất ăn sau thuế: NJ +2,0%, PA −1,1%; bài gốc: NJ tăng hơn PA 3,2%.", en: "Meal price after tax: NJ +2.0%, PA −1.1%; the paper: NJ up 3.2% relative to PA." }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2 }); }
    if (m === "c") { tx(s, 10, 30, T({ vi: "Bảng 4: hồi quy thay đổi việc làm (357 cửa hàng)", en: "Table 4: employment-change regressions (357 outlets)" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
      forest(s, [[T({ vi: "New Jersey (i)", en: "New Jersey (i)" }), 2.33, 1.19], [T({ vi: "New Jersey (ii), + chuỗi, sở hữu", en: "New Jersey (ii), + chain, ownership" }), 2.30, 1.20], [T({ vi: "GAP (iii) ÷ 10", en: "GAP (iii) ÷ 10" }), 1.565, .608, T({ vi: "hệ số gốc 15,65 (6,08), chia 10 để cùng thang", en: "original 15.65 (6.08), divided by 10 for scale" })], [T({ vi: "GAP (iv) ÷ 10", en: "GAP (iv) ÷ 10" }), 1.492, .621, T({ vi: "hệ số gốc 14,92 (6,21)", en: "original 14.92 (6.21)" })]],
        { L: 300, R: 700, T: 80, rh: 80, lo: -1, hi: 5, ticks: [-1, 0, 1, 2, 3, 4, 5], fs: 16 });
      tx(s, 360, 470, T({ vi: "GAP bình quân ở New Jersey 0,11: cột (iii) hàm ý thêm khoảng 1,72 lao động mỗi cửa hàng.", en: "Mean GAP in New Jersey is 0.11: column (iii) implies about 1.72 more workers per outlet." }), { "text-anchor": "middle", "font-size": 16, fill: c.ink2 }); } };
  seg(ctl, [["a", { vi: "Nhóm đối chứng thứ hai", en: "Second control" }], ["b", { vi: "Bước một: lương", en: "First stage: wages" }], ["c", { vi: "Liều lượng", en: "Dose–response" }]], draw, "a"); draw("a"); };

FIG.bdm = (box) => { const c = C(), s = svgIn(box, "0 0 720 620");
  bars(s, { title: T({ vi: "Tỷ lệ luật giả có ý nghĩa ở mức 5%", en: "Share of placebo laws significant at 5%" }), lo: 0, hi: 50, ticks: [0, 10, 20, 30, 40, 50], y0: 70, y1: 430, fmt: v => F(v, 0) + "%",
    items: [{ lab: T({ vi: "Mức danh nghĩa", en: "Nominal rate" }), v: 5, col: c.ok }, { lab: T({ vi: "Sai số thông thường", en: "Conventional errors" }), sub: T({ vi: "tới", en: "up to" }), v: 45, col: c.no }], valFmt: v => F(v, 0) + "%" });
  tx(s, 360, 540, "Bertrand, Duflo & Mullainathan (2004), QJE", { "text-anchor": "middle", "font-size": 15, fill: c.ink3 }); tx(s, 360, 564, T({ vi: "21 năm dữ liệu tiền lương; bang và năm ban hành chọn ngẫu nhiên", en: "21 years of wage data; random states and years" }), { "text-anchor": "middle", "font-size": 15, fill: c.ink3 }); };

FIG.bacon = (box, sc) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const draw = m => { clear(s);
    if (m === "sim") bars(s, { title: T({ vi: "Mô phỏng: tác động bình quân trên các ô bị can thiệp", en: "Simulation: average effect on treated cells" }), lo: 0, hi: 1.2, ticks: [0, .3, .6, .9, 1.2], y0: 70, y1: 400, fmt: v => F(v, 1),
        items: [{ lab: T({ vi: "Tác động thật", en: "True effect" }), v: 1.08, col: "#1d2328" }, { lab: "TWFE", sub: T({ vi: "sai số 0,03", en: "s.e. 0.03" }), v: .19, col: c.no }, { lab: "Callaway–Sant'Anna", sub: T({ vi: "năm 1–8; thật 0,90", en: "years 1–8; truth 0.90" }), v: .96, col: c.ac }] });
    else { tx(s, 10, 30, T({ vi: "mpdta: TWFE co lại khi thiếu nhóm chưa bao giờ can thiệp", en: "mpdta: TWFE shrinks without never-treated units" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
      forest(s, [[T({ vi: "TWFE · đủ 500 hạt", en: "TWFE · all 500 counties" }), -.037, .013, T({ vi: "so sánh cấm 5% trọng số", en: "forbidden comparisons 5% of weight" }), c.no], [T({ vi: "C–S · đủ 500 hạt", en: "C–S · all 500 counties" }), -.040, .012, "", c.ac],
        [T({ vi: "TWFE · bỏ 309 hạt không tăng", en: "TWFE · drop 309 never-treated" }), -.010, .015, T({ vi: "so sánh cấm 39% trọng số", en: "forbidden comparisons 39% of weight" }), c.no], [T({ vi: "C–S · bỏ 309 hạt, chưa tới lượt", en: "C–S · drop 309, not-yet-treated" }), -.042, .022, "", c.ac]],
        { L: 330, R: 700, T: 80, rh: 80, lo: -.1, hi: .04, ticks: [-.1, -.08, -.06, -.04, -.02, 0, .02, .04], fmt: v => F(v, 2), fs: 16 }); } };
  seg(ctl, [["sim", { vi: "Mô phỏng", en: "Simulation" }], ["mp", { vi: "Dữ liệu mpdta", en: "mpdta data" }]], draw, "sim"); draw("sim"); };

FIG.mpdta = (box) => { const c = C(), s = svgIn(box, "0 0 720 620");
  tx(s, 10, 30, T({ vi: "Tác động lên log việc làm thanh thiếu niên", en: "Effect on log teen employment" }), { "font-size": 19, fill: c.ink, "font-weight": 600 });
  forest(s, [["TWFE", -.037, .013], [T({ vi: "Callaway–Sant'Anna, trung bình", en: "Callaway–Sant'Anna, simple" }), -.040, .012], ["Borusyak–Jaravel–Spiess", -.048, .013],
    [T({ vi: "C–S, đợt 2004", en: "C–S, 2004 cohort" }), -.080, 0, "", "#55606a"], [T({ vi: "C–S, đợt 2006", en: "C–S, 2006 cohort" }), -.023, 0, "", "#55606a"], [T({ vi: "C–S, đợt 2007", en: "C–S, 2007 cohort" }), -.026, 0, "", "#55606a"]],
    { L: 320, R: 700, T: 80, rh: 70, lo: -.1, hi: .02, ticks: [-.1, -.08, -.06, -.04, -.02, 0, .02], fmt: v => F(v, 2), fs: 16.5 }); };
};
