window.DECK = {
n: 1, accent: "#1f5f7a", accentL: "#cfe0e7", accentXL: "#eaf2f5", accent2: "#e0b25c",
title: { vi: "Tổng quan về đánh giá tác động chính sách", en: "An introduction to policy impact evaluation" },
lead: { vi: "Đánh giá tác động đo tác động nhân quả của một chính sách. Buổi này đặt nền: lý thuyết thay đổi, khung kết quả tiềm năng, các tham số nhân quả và sơ đồ nhân quả (DAG).",
  en: "Impact evaluation measures the causal effect of a policy. This session lays the foundation: theory of change, potential outcomes, causal parameters and causal diagrams (DAGs)." },
slides: [
{ type: "title", chap: "" },

{ type: "text", chap: { vi: "Mở đầu", en: "Opening" },
  kick: { vi: "Khởi động · Đề thi tốt nghiệp THPT môn tiếng Anh, 2023", en: "Warm-up · Vietnam's 2023 high-school English exam" },
  h: { vi: "Câu này sai ở <em>đâu</em>?", en: "Where is the <em>error</em>?" },
  lead: { vi: "<i>Their pioneering (A) research showed that the learning motivation of the two groups of learners was quite distinctive (B) from each other, and the comparative (C) group whose learning motivation was stronger performed better than the control (D) group.</i>", en: "<i>Their pioneering (A) research showed that the learning motivation of the two groups of learners was quite distinctive (B) from each other, and the comparative (C) group whose learning motivation was stronger performed better than the control (D) group.</i>" },
  pts: [
    { vi: "Về ngữ pháp: (B) <b>distinctive</b> (đặc trưng) nên là <b>different</b> (khác nhau).", en: "Grammar: (B) <b>distinctive</b> should be <b>different</b>." },
    { vi: "Về thuật ngữ đánh giá tác động: (C) <b>comparative group</b> nên là <b>treatment group</b>, nhóm được can thiệp, đối lập với <b>control group</b>, nhóm đối chứng.", en: "Impact evaluation vocabulary: (C) <b>comparative group</b> should be <b>treatment group</b>, the group that receives the intervention, as opposed to the <b>control group</b>." },
    { vi: "Câu này còn một vấn đề thứ ba: nhóm có động lực mạnh hơn làm tốt hơn. Đó là tương quan hay nhân quả?", en: "The sentence has a third problem: the more motivated group did better. Is that correlation or causation?" }] },

{ type: "table", chap: { vi: "Phần 1 · Đánh giá tác động là gì", en: "Part 1 · What impact evaluation is" },
  kick: { vi: "Định nghĩa · White và Raitzer (2017), ADB", en: "Definition · White and Raitzer (2017), ADB" },
  h: { vi: "Đo <em>tác động nhân quả</em> trên một đối tượng xác định", en: "Measure <em>causal effects</em> for a defined population" },
  cols: [{ vi: "Từ khóa", en: "Key term" }, { vi: "Nghĩa", en: "Meaning" }],
  rows: [["Causal effects", { vi: "Quan hệ nhân quả, không phải tương quan", en: "Cause and effect, not correlation" }],
    ["Defined population", { vi: "Đối tượng xác định rõ: ai được hưởng, ở đâu", en: "A clearly defined group: who benefits, where" }],
    ["Treatment", { vi: "Việc tiếp xúc với can thiệp (chính sách, chương trình)", en: "Exposure to the intervention (policy, program)" }],
    ["Effects", { vi: "Khác biệt về kết quả so với tình trạng không có can thiệp", en: "The difference in outcomes relative to no intervention" }]],
  note: { vi: "Vì sao cần: chính sách tốn ngân sách lớn nhưng hiệu quả thật thường không rõ; so sánh trước–sau hay so với nơi khác đều dễ thiên lệch. Đánh giá tác động là căn cứ để <b>nhân rộng</b> cái hiệu quả và <b>dừng</b> cái không hiệu quả.", en: "Why it matters: policies cost large budgets but their real effect is often unknown; before–after or cross-place comparisons are easily biased. Impact evaluation is the basis to <b>scale up</b> what works and <b>stop</b> what does not." } },

{ type: "table", chap: { vi: "Phần 1 · Đánh giá tác động là gì", en: "Part 1 · What impact evaluation is" },
  kick: { vi: "Phân biệt", en: "Distinctions" },
  h: { vi: "Ba hoạt động <em>hay bị nhầm</em> với nhau", en: "Three activities that are <em>often confused</em>" },
  cols: [{ vi: "Tiêu chí", en: "Criterion" }, { vi: "Đánh giá tác động", en: "Impact evaluation" }, { vi: "Đánh giá quá trình", en: "Process evaluation" }, { vi: "Phân tích kinh tế", en: "Economic analysis" }],
  rows: [
    [{ vi: "Bản chất", en: "Nature" }, { vi: "Thực chứng, ước lượng nhân quả", en: "Positive, causal estimation" }, { vi: "Chuẩn tắc: triển khai có đúng không", en: "Normative: was delivery correct" }, { vi: "Dự báo trước khi làm (ex-ante)", en: "Forecast before doing (ex ante)" }],
    [{ vi: "Câu hỏi", en: "Question" }, { vi: "Can thiệp tạo ra tác động bao nhiêu?", en: "How large is the effect?" }, { vi: "Triển khai có đúng thiết kế, quy trình?", en: "Was the design followed?" }, { vi: "Dự án có đáng làm về kinh tế?", en: "Is the project worth it?" }],
    [{ vi: "Phương pháp", en: "Methods" }, "RCT, DiD, RDD, IV, PSM, SCM", { vi: "Khảo sát, phỏng vấn, quan sát", en: "Surveys, interviews, observation" }, "NPV, IRR, CBA"],
    [{ vi: "Trả lời", en: "Answers" }, "What works?", "How and why?", "Is it worth it?"]],
  hl: [3],
  pts: [{ vi: "Gertler và cộng sự (2016) nêu sáu câu hỏi thực hành: có tác động không; lớn đến đâu; khác nhau giữa các nhóm không; cơ chế là gì; chi phí so với hiệu quả; nhân rộng được không.", en: "Gertler et al. (2016) list six practical questions: is there an effect; how large; does it differ across groups; through which mechanism; at what cost per unit of effect; can it scale." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 2 · Lý thuyết thay đổi", en: "Part 2 · Theory of change" },
  kick: { vi: "Phần 2", en: "Part 2" }, h: { vi: "Lý thuyết thay đổi là <em>điểm xuất phát</em> bắt buộc", en: "The theory of change is the <em>required starting point</em>" },
  lead: { vi: "Mô tả cách chương trình dự kiến tạo ra tác động và nêu rõ các giả định nhân quả cần đúng, nhất là giả định về hành vi của người hưởng lợi.", en: "It describes how a program is expected to produce its impact and states the causal assumptions that must hold, especially about beneficiaries' behavior." } },

{ type: "text", chap: { vi: "Phần 2 · Lý thuyết thay đổi", en: "Part 2 · Theory of change" }, fig: "chain",
  kick: { vi: "Chuỗi kết quả · ví dụ dự án nước sạch", en: "Results chain · a clean-water project" },
  h: { vi: "Năm mắt xích, mỗi bước một <em>giả định</em>", en: "Five links, one <em>assumption</em> at each step" },
  pts: [
    { vi: "Theo dõi và đánh giá (M&E) đo từ đầu vào tới đầu ra: phần nằm trong tầm kiểm soát của chương trình.", en: "Monitoring and evaluation (M&E) measures inputs through outputs: the part the program controls." },
    { vi: "Đánh giá tác động đo kết quả và tác động: phần phụ thuộc vào hành vi người hưởng lợi.", en: "Impact evaluation measures outcomes and impact: the part that depends on beneficiaries' behavior." },
    { vi: "Bấm từng mắt xích để xem giả định phải đúng để đi tiếp. Mỗi giả định sai làm tác động hao dần dọc chuỗi.", en: "Click each link to see the assumption that must hold to move on. Each failed assumption shrinks the effect along the chain." }] },

{ type: "table", chap: { vi: "Phần 2 · Lý thuyết thay đổi", en: "Part 2 · Theory of change" },
  kick: { vi: "Thời điểm và chỉ số", en: "Timing and indicators" },
  h: { vi: "Đánh giá <em>trước</em> hay <em>sau</em> khi triển khai?", en: "Evaluate <em>before</em> or <em>after</em> rollout?" },
  cols: [{ vi: "Khía cạnh", en: "Aspect" }, { vi: "Thiết kế trước triển khai (ex-ante)", en: "Designed before rollout (ex ante)" }, { vi: "Đánh giá sau triển khai (ex-post)", en: "Evaluated after rollout (ex post)" }],
  rows: [[{ vi: "Dữ liệu nền", en: "Baseline data" }, { vi: "Có, thu cả hai nhóm", en: "Yes, for both groups" }, { vi: "Thường không có, dựa vào dữ liệu thứ cấp", en: "Usually absent; rely on secondary data" }],
    [{ vi: "Bốc thăm ngẫu nhiên", en: "Randomization" }, { vi: "Có thể: RCT", en: "Possible: RCT" }, { vi: "Không thể: dùng giả thử nghiệm", en: "Impossible: quasi-experiments" }],
    [{ vi: "Cỡ mẫu", en: "Sample size" }, { vi: "Tính trước sức mạnh thống kê", en: "Power calculated in advance" }, { vi: "Nhận cỡ mẫu có sẵn", en: "Take what exists" }],
    [{ vi: "Ví dụ", en: "Example" }, { vi: "RCT của J-PAL về giáo dục", en: "J-PAL education RCTs" }, { vi: "DiD về EVFTA; RDD theo điểm chuẩn", en: "DiD on EVFTA; RDD on admission cut-offs" }]],
  pts: [
    { vi: "Nghiên cứu sinh thường ở thế ex-post: chính sách đã chạy, phải tìm nguồn biến thiên giống như ngẫu nhiên.", en: "PhD students are usually ex post: the policy has run, so they search for as-good-as-random variation." },
    { vi: "Chỉ số kết quả theo tiêu chí SMART (cụ thể, đo được, đạt được, liên quan, có mốc thời gian) và chốt trước khi nhìn dữ liệu.", en: "Outcome indicators follow SMART (specific, measurable, achievable, relevant, time-bound) and are fixed before seeing the data." }] },

{ type: "sec", dark: true, chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" },
  kick: { vi: "Phần 3", en: "Part 3" }, h: { vi: "Kịch bản phản chứng: <em>con đường không đi</em>", en: "The counterfactual: <em>the road not taken</em>" },
  lead: { vi: "Điều gì đã xảy ra với chính những người ấy nếu không có chính sách? Tác động bằng kết quả có chính sách trừ kết quả trên con đường không đi.", en: "What would have happened to the same people without the policy? The effect is the outcome with the policy minus the outcome on the road not taken." } },

{ type: "table", chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" },
  kick: { vi: "Bốn cái bẫy", en: "Four traps" },
  h: { vi: "Tương quan chưa phải <em>nhân quả</em>", en: "Correlation is not <em>causation</em>" },
  cols: [{ vi: "Bẫy", en: "Trap" }, { vi: "Ví dụ", en: "Example" }],
  rows: [[{ vi: "Tương quan giả", en: "Spurious correlation" }, { vi: "Kem bán chạy và số vụ đuối nước cùng tăng vào mùa hè; kem không gây đuối nước", en: "Ice-cream sales and drownings both rise in summer; ice cream does not cause drowning" }],
    [{ vi: "Biến bị bỏ sót", en: "Omitted variable" }, { vi: "Trẻ có nhiều sách học giỏi hơn, phần lớn vì gia đình khá giả, không hẳn vì sách", en: "Children with more books do better, largely because of family income, not the books" }],
    [{ vi: "Nhân quả ngược", en: "Reverse causality" }, { vi: "Nơi nhiều vụ cháy có nhiều lính cứu hỏa; cứu hỏa không gây ra cháy", en: "Places with more fires have more firefighters; firefighters do not cause fires" }],
    [{ vi: "Nghịch lý Simpson", en: "Simpson's paradox" }, { vi: "Xu hướng trong toàn mẫu ngược với xu hướng trong từng nhóm con", en: "The pooled trend reverses the trend within every subgroup" }]] },

{ type: "text", chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" }, fig: "missing",
  kick: { vi: "Khung kết quả tiềm năng · Rubin (1974), Holland (1986)", en: "Potential outcomes · Rubin (1974), Holland (1986)" },
  h: { vi: "Một nửa bảng dữ liệu <em>luôn bị thiếu</em>", en: "Half the data table is <em>always missing</em>" },
  pts: [
    { vi: "Mỗi đơn vị i có hai kết quả tiềm năng Yᵢ(1) và Yᵢ(0), nhưng ta chỉ thấy một: Yᵢ = Dᵢ·Yᵢ(1) + (1 − Dᵢ)·Yᵢ(0).", en: "Each unit i has two potential outcomes Yᵢ(1) and Yᵢ(0), and only one is observed: Yᵢ = Dᵢ·Yᵢ(1) + (1 − Dᵢ)·Yᵢ(0)." },
    { vi: "Tác động cá nhân τᵢ = Yᵢ(1) − Yᵢ(0) không bao giờ quan sát được: vấn đề cơ bản của suy diễn nhân quả (Holland 1986).", en: "The individual effect τᵢ = Yᵢ(1) − Yᵢ(0) is never observed: the fundamental problem of causal inference (Holland 1986)." },
    { vi: "Mọi phương pháp là một cách điền có cơ sở vào các ô dấu hỏi. <b>Chọn phương pháp là chọn giả định.</b>", en: "Every method is a principled way to fill the question marks. <b>Choosing a method means choosing an assumption.</b>" }] },

{ type: "text", chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" }, fig: "six",
  kick: { vi: "Ví dụ số · sáu hộ, biết đủ hai kết quả", en: "A worked example · six households, both outcomes known" },
  h: { vi: "Ba con số từ <em>cùng sáu hộ</em>", en: "Three numbers from the <em>same six households</em>" },
  pts: [
    { vi: "Thu nhập triệu đồng/tháng. Ba hộ khá hơn (4, 5, 6) tự đăng ký tham gia.", en: "Income in million VND per month. The three better-off households (4, 5, 6) enrol themselves." },
    { vi: "So sánh thô = ATT + thiên lệch chọn: 6,67 = 3,67 + 3. Người chỉ có dữ liệu quan sát tính ra gần gấp đôi tác động thật.", en: "Naive difference = ATT + selection bias: 6.67 = 3.67 + 3. An analyst with observational data alone gets almost twice the true effect." },
    { vi: "Chế độ thứ ba liệt kê cả 20 cách bốc thăm 3 trong 6 hộ: từng lần có thể lệch, nhưng trung bình đúng bằng ATE.", en: "The third mode lists all 20 ways to draw 3 of the 6 households: each draw can miss, but the average equals the ATE." }] },

{ type: "table", chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" },
  kick: { vi: "Tham số nhân quả", en: "Causal parameters" },
  h: { vi: "Chọn tham số theo <em>câu hỏi chính sách</em>", en: "Pick the parameter that matches the <em>policy question</em>" },
  cols: [{ vi: "Tham số", en: "Parameter" }, { vi: "Định nghĩa", en: "Definition" }, { vi: "Câu hỏi chính sách", en: "Policy question" }, { vi: "Thiết kế thường dùng", en: "Typical design" }],
  rows: [["ATE", "E[Y(1) − Y(0)]", { vi: "Áp dụng cho mọi người thì tác động trung bình bao nhiêu?", en: "Average effect if applied to everyone?" }, "RCT"],
    ["ATT", "E[Y(1) − Y(0) | D=1]", { vi: "Với người đã tham gia, chính sách đem lại bao nhiêu?", en: "What did the policy do for participants?" }, { vi: "DiD, ghép cặp", en: "DiD, matching" }],
    ["ATU", "E[Y(1) − Y(0) | D=0]", { vi: "Mở rộng sang nhóm chưa được hưởng thì sao?", en: "What if extended to non-participants?" }, { vi: "Ít dùng, khó nhận dạng", en: "Rare, hard to identify" }],
    ["LATE", { vi: "E[Y(1) − Y(0) | tuân thủ]", en: "E[Y(1) − Y(0) | compliers]" }, { vi: "Với nhóm đổi hành vi nhờ chính sách?", en: "For those whose behavior the policy changes?" }, { vi: "IV, RDD mờ", en: "IV, fuzzy RDD" }],
    ["CATE", "E[Y(1) − Y(0) | X = x]", { vi: "Tác động khác nhau giữa nam và nữ, giàu và nghèo?", en: "Does the effect differ by gender, income?" }, { vi: "Phân tích không đồng nhất", en: "Heterogeneity analysis" }]],
  numCols: [1],
  note: { vi: "Ví dụ sáu hộ: ATE = 3,17; ATT = 3,67; ATU = 2,67. Ba con số khác nhau vì tác động <b>không đồng nhất</b>.", en: "Six-household example: ATE = 3.17; ATT = 3.67; ATU = 2.67. They differ because effects are <b>heterogeneous</b>." } },

{ type: "text", chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" }, fig: "dag",
  kick: { vi: "Sơ đồ nhân quả · Pearl (2009); Cunningham (2021), chương 3", en: "Causal diagrams · Pearl (2009); Cunningham (2021), ch. 3" },
  h: { vi: "Kiểm soát biến nào? <em>Tiêu chuẩn cửa sau</em>", en: "Which variables to control? The <em>back-door criterion</em>" },
  pts: [
    { vi: "Mỗi mũi tên là một giả định; thiếu mũi tên cũng là một giả định mạnh.", en: "Every arrow is an assumption; a missing arrow is a strong assumption too." },
    { vi: "Đường cửa sau: đường từ D tới Y bắt đầu bằng mũi tên đi vào D. Còn mở thì tương quan giữa D và Y lẫn phần không nhân quả.", en: "A back-door path runs from D to Y starting with an arrow into D. While open, the D–Y correlation carries a non-causal part." },
    { vi: "Bộ biến X đủ để nhận dạng nếu chặn mọi đường cửa sau và không chứa hệ quả của D. Kiểm soát biến trung gian cắt mất tác động; kiểm soát biến va chạm mở ra thiên lệch.", en: "A set X identifies the effect if it blocks every back-door path and contains no consequence of D. Controlling a mediator removes part of the effect; controlling a collider opens a bias." }] },

{ type: "table", chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" },
  kick: { vi: "Ba giả định nhận dạng nền tảng", en: "Three core identification assumptions" },
  h: { vi: "SUTVA, không gây nhiễu, <em>chồng lấn</em>", en: "SUTVA, unconfoundedness, <em>overlap</em>" },
  cols: [{ vi: "Giả định", en: "Assumption" }, { vi: "Nội dung", en: "Content" }, { vi: "Ví dụ vi phạm", en: "Example of a violation" }],
  rows: [["SUTVA", { vi: "Can thiệp lên đơn vị này không ảnh hưởng kết quả đơn vị khác; can thiệp chỉ có một dạng", en: "Treating one unit does not change another's outcome; one version of treatment" }, { vi: "Hỗ trợ ở xã A làm giá nông sản xã B bên cạnh thay đổi", en: "Support in commune A moves crop prices in neighboring commune B" }],
    [{ vi: "Không gây nhiễu: (Y(0), Y(1)) ⊥ D | X", en: "Unconfoundedness: (Y(0), Y(1)) ⊥ D | X" }, { vi: "Khi đã biết X, việc được can thiệp không liên quan tới kết quả tiềm năng", en: "Given X, treatment is unrelated to potential outcomes" }, { vi: "Còn biến ẩn U, như năng lực quản lý, ảnh hưởng cả D và Y", en: "A hidden U, such as managerial skill, drives both D and Y" }],
    [{ vi: "Chồng lấn: 0 < P(D=1 | X) < 1", en: "Overlap: 0 < P(D=1 | X) < 1" }, { vi: "Với mỗi giá trị X có cả đơn vị được và không được can thiệp", en: "Every X value has both treated and untreated units" }, { vi: "Mọi hộ nghèo đều được hỗ trợ, không còn hộ nghèo nào để so sánh", en: "All poor households are treated, no poor household is left to compare" }]] },

{ type: "text", chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" }, fig: "varhs",
  kick: { vi: "Ví dụ Việt Nam · VARHS 2012 và 2014", en: "Vietnam example · VARHS 2012 and 2014" },
  h: { vi: "Một câu hỏi, <em>ba con số</em>", en: "One question, <em>three numbers</em>" },
  pts: [
    { vi: "Câu hỏi: mở doanh nghiệp phi nông nghiệp làm thu nhập hộ nông thôn tăng bao nhiêu?", en: "Question: how much does opening a non-farm enterprise raise rural household income?" },
    { vi: "Trước–sau lẫn xu hướng chung và lạm phát. So sánh có và không lẫn việc hộ mở doanh nghiệp vốn đã khá hơn.", en: "Before–after mixes in the common trend and inflation. With-versus-without mixes in the fact that enterprise households were already better off." },
    { vi: "Cùng dữ liệu, cùng câu hỏi: cách so sánh quyết định kết luận chính sách.", en: "Same data, same question: the comparison decides the policy conclusion." }] },

{ type: "table", chap: { vi: "Phần 3 · Suy diễn nhân quả", en: "Part 3 · Causal inference" },
  kick: { vi: "Lộ trình các buổi sau", en: "Roadmap for the course" },
  h: { vi: "Từ <em>giả định</em> tới phương pháp", en: "From <em>assumption</em> to method" },
  cols: [{ vi: "Nguồn kịch bản phản chứng", en: "Source of the counterfactual" }, { vi: "Giả định chính", en: "Key assumption" }, { vi: "Buổi", en: "Session" }],
  rows: [[{ vi: "Bốc thăm ngẫu nhiên", en: "Random assignment" }, { vi: "Hai nhóm giống nhau về trung bình", en: "The groups are equal on average" }, "3"],
    [{ vi: "Khuyến khích ngẫu nhiên, biến công cụ", en: "Random encouragement, instruments" }, { vi: "Z chỉ tác động lên Y qua D", en: "Z affects Y only through D" }, "4"],
    [{ vi: "Xu hướng của nhóm so sánh", en: "The comparison group's trend" }, { vi: "Không can thiệp thì hai nhóm đi song song", en: "Without treatment the groups move in parallel" }, "5"],
    [{ vi: "Ngưỡng của chính sách", en: "A policy threshold" }, { vi: "Sát ngưỡng, hai bên giống nhau", en: "Just around the cut-off, both sides are alike" }, "6"],
    [{ vi: "Đặc điểm quan sát được", en: "Observed characteristics" }, { vi: "Không còn biến gây nhiễu ngoài X", en: "No confounder beyond X" }, "7"]],
  numCols: [2],
  note: { vi: "<b>Hiệu lực nội bộ</b>: tác động có thật do chính sách tạo ra không. <b>Hiệu lực suy rộng</b>: kết quả có đúng ở nơi khác, lúc khác, khi mở rộng quy mô không. Kinh tế học thực nghiệm hiện đại đặt hiệu lực nội bộ lên trước.", en: "<b>Internal validity</b>: is the estimated effect caused by the policy? <b>External validity</b>: does it hold elsewhere, later, at scale? Modern empirical economics puts internal validity first." } },

{ type: "sec", dark: true, chap: { vi: "Phần 4 · Stata", en: "Part 4 · Stata" },
  kick: { vi: "Phần 4", en: "Part 4" }, h: { vi: "Mô phỏng: <em>biết trước sự thật</em> để kiểm phương pháp", en: "Simulation: <em>know the truth</em> to test the method" } },

{ type: "text", chap: { vi: "Phần 4 · Stata", en: "Part 4 · Stata" }, fig: "sim",
  kick: { vi: "Do-file mophong_buoi1.do · 5.000 quan sát", en: "Do-file mophong_buoi1.do · 5,000 observations" },
  h: { vi: "Kiểm soát X <em>cứu</em> được ước lượng, nhưng chỉ khi X là biến gây nhiễu duy nhất", en: "Controlling X <em>rescues</em> the estimate, but only if X is the only confounder" },
  pts: [
    { vi: "Y(0) = 2 + 1,5X + U; Y(1) = Y(0) + 3 + 0,5X. Tác động thật trung bình 3,00.", en: "Y(0) = 2 + 1.5X + U; Y(1) = Y(0) + 3 + 0.5X. True average effect 3.00." },
    { vi: "A: gán ngẫu nhiên. B: tự chọn, X càng cao càng dễ tham gia: D = 1 nếu u < invlogit(1,5X).", en: "A: random assignment. B: self-selection, higher X makes take-up likelier: D = 1 if u < invlogit(1.5X)." },
    { vi: "Kịch bản B: 4,83 = ATT 3,26 + thiên lệch chọn 1,58, khớp đúng công thức phân rã.", en: "Scenario B: 4.83 = ATT 3.26 + selection bias 1.58, matching the decomposition." },
    { vi: "Bài tập: cho D phụ thuộc cả U rồi xem hồi quy có X lệch ra sao.", en: "Exercise: let D depend on U as well and see how far the regression with X drifts." }] },

{ type: "take", dark: true, chap: { vi: "Khép lại", en: "Wrap-up" },
  kick: { vi: "Ghi nhớ", en: "Takeaways" }, h: { vi: "Năm thông điệp của Buổi 1", en: "Five messages from Session 1" },
  items: [
    { vi: "Đánh giá tác động đo tác động nhân quả, khác đánh giá quá trình và phân tích kinh tế.", en: "Impact evaluation measures causal effects; it differs from process evaluation and economic analysis." },
    { vi: "Lý thuyết thay đổi và chuỗi kết quả là điểm xuất phát bắt buộc.", en: "The theory of change and the results chain are the required starting point." },
    { vi: "Kịch bản phản chứng là trung tâm: điều gì xảy ra nếu không có chính sách?", en: "The counterfactual is central: what would have happened without the policy?" },
    { vi: "Tác động cá nhân không quan sát được; chỉ ước lượng được tác động trung bình như ATE, ATT, LATE.", en: "Individual effects are unobservable; only averages such as ATE, ATT and LATE can be estimated." },
    { vi: "Mọi phương pháp điền kết quả bị thiếu dựa trên một giả định; chọn phương pháp là chọn giả định đáng tin nhất.", en: "Every method fills in missing outcomes under an assumption; choosing a method means choosing the most credible assumption." }] },

{ type: "end", dark: true, chap: { vi: "Chuẩn bị", en: "Preparation" },
  kick: { vi: "Chuẩn bị cho Buổi 2", en: "Preparing for Session 2" },
  h: { vi: "Vẽ chuỗi kết quả và một DAG cho đề tài working paper của mình", en: "Draw a results chain and a DAG for your own working paper" },
  lead: { vi: "Đọc: Gertler và cộng sự (2016), phần 1; Cunningham (2021), chương 1–4; Holland (1986), JASA 81(396); Angrist và Pischke (2009), chương 1–2. Bắt đầu kế hoạch phân tích trước 2 trang, nộp sau Buổi 2.", en: "Read: Gertler et al. (2016), part 1; Cunningham (2021), ch. 1–4; Holland (1986), JASA 81(396); Angrist and Pischke (2009), ch. 1–2. Start the two-page pre-analysis plan, due after Session 2." },
  links: [["buoi-02.html", { vi: "Buổi 2 →", en: "Session 2 →" }], ["https://buiducthinh4869.github.io/econstat/", { vi: "EconStat: kinh tế lượng trên web →", en: "EconStat: econometrics on the web →" }]] }
]};

window.FIGINIT = function(){
const { T, F, SG, el, tx, clear, C, h, svgIn, arrowDefs, bars, hbars, forest, seg } = H;

FIG.chain = (box, sc) => { const c = C(), s = svgIn(box, "0 0 720 640"); arrowDefs(s, "ca1", c.ink3);
  const L = [[{ vi: "Đầu vào", en: "Inputs" }, { vi: "ngân sách, thiết kế kỹ thuật", en: "budget, engineering design" }, ""],
    [{ vi: "Hoạt động", en: "Activities" }, { vi: "xây giếng, tập huấn vệ sinh", en: "build wells, hygiene training" }, ""],
    [{ vi: "Đầu ra", en: "Outputs" }, { vi: "hộ có nước sạch, nhà vệ sinh", en: "households with clean water, latrines" }, { vi: "Hộ dùng giếng mới thay nguồn nước quen thuộc, và bảo dưỡng giếng sau khi dự án kết thúc.", en: "Households use the new well instead of their usual source, and maintain it after the project ends." }],
    [{ vi: "Kết quả", en: "Outcomes" }, { vi: "rửa tay, ít phơi nhiễm mầm bệnh", en: "handwashing, less exposure to pathogens" }, { vi: "Tập huấn đổi được hành vi, không chỉ đổi hiểu biết.", en: "Training changes behavior, not just knowledge." }],
    [{ vi: "Tác động", en: "Impact" }, { vi: "trẻ ít tiêu chảy, đi học đều hơn", en: "less child diarrhoea, steadier school attendance" }, { vi: "Mầm bệnh lây chủ yếu qua nước, không phải qua thức ăn.", en: "Pathogens spread mainly through water, not food." }]];
  let cur = 3; const msg = sc.querySelector("[data-msg]");
  const draw = () => { clear(s); arrowDefs(s, "ca1", c.ink3);
    el("rect", { x: 20, y: 30, width: 680, height: 214, rx: 14, fill: "rgba(107,111,114,.07)" }, s);
    el("rect", { x: 20, y: 262, width: 680, height: 214, rx: 14, fill: c.acl, opacity: .55 }, s);
    tx(s, 690, 56, T({ vi: "M&E: chương trình kiểm soát", en: "M&E: within program control" }), { "text-anchor": "end", "font-size": 15, fill: c.ink3, "font-weight": 600 });
    tx(s, 690, 288, T({ vi: "Đánh giá tác động: phụ thuộc hành vi", en: "Impact evaluation: depends on behavior" }), { "text-anchor": "end", "font-size": 15, fill: c.ac, "font-weight": 700 });
    const P = [[40, 80, 190], [265, 80, 190], [490, 80, 190], [120, 312, 220], [400, 312, 220]];
    L.forEach((l, i) => { const [x, y, w] = P[i], on = i === cur;
      const g = el("g", { class: "ix" }, s);
      el("rect", { x, y, width: w, height: 132, rx: 12, fill: on ? c.ac : "#fff", stroke: c.ac, "stroke-width": 2 }, g);
      tx(g, x + w / 2, y + 40, T(l[0]), { "text-anchor": "middle", "font-size": 20, "font-weight": 700, fill: on ? "#fff" : c.ink });
      const words = T(l[1]).split(" "); let line = "", ln = 0, lim = w > 200 ? 24 : 20; words.forEach(wd => { if ((line + " " + wd).trim().length > lim) { tx(g, x + w / 2, y + 72 + ln * 21, line.trim(), { "text-anchor": "middle", "font-size": 15.5, fill: on ? "#fff" : c.ink2 }); line = wd; ln++; } else line += " " + wd; });
      tx(g, x + w / 2, y + 72 + ln * 21, line.trim(), { "text-anchor": "middle", "font-size": 15.5, fill: on ? "#fff" : c.ink2 });
      g.onclick = e => { e.stopPropagation(); cur = i; draw(); }; });
    [[232, 146, 263, 146], [457, 146, 488, 146], [585, 214, 300, 310], [342, 378, 398, 378]].forEach(([a, b, cc, d]) => el("path", { d: `M${a} ${b} L${cc} ${d}`, stroke: c.ink3, "stroke-width": 2.5, "marker-end": "url(#ca1)" }, s));
    const l = L[cur]; el("rect", { x: 20, y: 500, width: 680, height: 120, rx: 12, fill: "#1d2328" }, s);
    tx(s, 40, 534, T({ vi: "Giả định phải đúng để đi tiếp từ ", en: "Assumption needed to move on from " }) + T(l[0]).toLowerCase(), { "font-size": 17, fill: "#e0b25c", "font-weight": 700 });
    const a = T(l[2]) || T({ vi: "Mắt xích này nằm trong tầm kiểm soát của chương trình; theo dõi bằng M&E.", en: "This link is under program control; track it with M&E." });
    const ws = a.split(" "); let ln2 = "", k = 0; ws.forEach(wd => { if ((ln2 + " " + wd).length > 70) { tx(s, 40, 566 + k * 24, ln2.trim(), { "font-size": 17, fill: "#f1ede3" }); ln2 = wd; k++; } else ln2 += " " + wd; }); tx(s, 40, 566 + k * 24, ln2.trim(), { "font-size": 17, fill: "#f1ede3" });
    if (msg) msg.innerHTML = T({ vi: "Phễu thoái hóa: nếu 80% hộ có giếng, 60% trong số đó dùng giếng và 50% đổi thói quen rửa tay, chỉ còn 24% hộ thực sự thay đổi. (Số minh họa.)", en: "The attrition funnel: if 80% of households get a well, 60% of them use it and 50% change handwashing, only 24% of households actually change. (Illustrative numbers.)" }); };
  draw(); };

FIG.missing = (box) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const D = [[null, 8, 1], [5, null, 0], [null, 7, 1], [6, null, 0], [null, 9, 1]];
  const draw = m => { clear(s); const cols = [T({ vi: "Đơn vị i", en: "Unit i" }), "Yᵢ(0)", "Yᵢ(1)", "Dᵢ", T({ vi: "Yᵢ quan sát", en: "Yᵢ observed" }), "τᵢ"], X = [70, 190, 300, 400, 520, 640];
    cols.forEach((t, j) => tx(s, X[j], 50, t, { "text-anchor": "middle", "font-size": 18, "font-weight": 700, fill: c.ink }));
    D.forEach((r, i) => { const y = 100 + i * 70; el("rect", { x: 20, y: y - 30, width: 680, height: 56, rx: 10, fill: i % 2 ? "rgba(35,39,43,.04)" : "#fff" }, s);
      const obs = r[2] ? r[1] : r[0];
      const cells = [i + 1, r[0] == null ? "?" : r[0], r[1] == null ? "?" : r[1], r[2], obs, "?"];
      cells.forEach((v, j) => { const q = v === "?"; if (q && m === "q") { el("rect", { x: X[j] - 34, y: y - 24, width: 68, height: 44, rx: 8, fill: c.acl }, s); }
        tx(s, X[j], y + 6, String(v), { "text-anchor": "middle", "font-size": 22, "font-weight": q ? 700 : 500, fill: q ? c.ac : c.ink, "font-family": q ? "Newsreader, serif" : "" }); }); });
    tx(s, 360, 470, m === "q" ? T({ vi: "Dᵢ = 1 thì thấy Yᵢ(1), mất Yᵢ(0); Dᵢ = 0 thì ngược lại.", en: "Dᵢ = 1 reveals Yᵢ(1) and hides Yᵢ(0); Dᵢ = 0 does the reverse." }) : T({ vi: "Phương pháp nào cũng phải đoán các ô màu bằng một giả định.", en: "Every method must guess the shaded cells through an assumption." }), { "text-anchor": "middle", "font-size": 17, fill: c.ink2 }); };
  seg(ctl, [["q", { vi: "Bảng quan sát được", en: "Observed table" }], ["a", { vi: "Ghi nhớ", en: "Takeaway" }]], draw, "q"); draw("q"); };

FIG.six = (box, sc) => { const c = C(); const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const Y0 = [4, 5, 6, 7, 8, 9], Y1 = [7, 7, 9, 11, 11, 13], Dsel = [0, 0, 0, 1, 1, 1];
  const msg = sc.querySelector("[data-msg]");
  const mean = a => a.reduce((p, q) => p + q, 0) / a.length;
  const draw = m => { clear(s);
    if (m !== "rand") { const X = [60, 170, 280, 390, 490, 600];
      [T({ vi: "Hộ", en: "HH" }), "Y(0)", "Y(1)", "τ", "D", T({ vi: "Y quan sát", en: "Y observed" })].forEach((t, j) => tx(s, X[j], 40, t, { "text-anchor": "middle", "font-size": 17, "font-weight": 700, fill: c.ink }));
      for (let i = 0; i < 6; i++) { const y = 80 + i * 46, d = Dsel[i]; el("rect", { x: 20, y: y - 26, width: 680, height: 40, rx: 8, fill: d ? c.acl : "#fff", opacity: d ? .6 : 1 }, s);
        const hide = m === "obs"; const v = [i + 1, hide && d ? "?" : Y0[i], hide && !d ? "?" : Y1[i], hide ? "?" : Y1[i] - Y0[i], d, d ? Y1[i] : Y0[i]];
        v.forEach((q, j) => tx(s, X[j], y, String(q), { "text-anchor": "middle", "font-size": 19, fill: q === "?" ? c.ac : c.ink, "font-weight": q === "?" ? 700 : 400 })); }
      const g = el("g", {}, s); el("rect", { x: 20, y: 360, width: 680, height: 180, rx: 12, fill: "#1d2328" }, g);
      const rows = m === "obs" ? [[T({ vi: "So sánh thô", en: "Naive difference" }), "11,67 − 5 = 6,67"], [T({ vi: "Tác động thật trên người tham gia", en: "True effect on participants" }), "?"], [T({ vi: "Thiên lệch chọn", en: "Selection bias" }), "?"]]
        : [["ATE", "(3+2+3+4+3+4)/6 = 3,17"], ["ATT", "(4+3+4)/3 = 3,67"], [T({ vi: "Thiên lệch chọn", en: "Selection bias" }), "(7+8+9)/3 − (4+5+6)/3 = 3"], [T({ vi: "So sánh thô = ATT + thiên lệch", en: "Naive = ATT + bias" }), "6,67 = 3,67 + 3"]];
      rows.forEach((r, i) => { tx(g, 40, 396 + i * 38, r[0], { "font-size": 17.5, fill: "#f1ede3" }); tx(g, 680, 396 + i * 38, H.lang === "en" ? r[1].replace(/(\d),(\d)/g, "$1.$2") : r[1], { "text-anchor": "end", "font-size": 18, fill: "#e0b25c", "font-weight": 700, "font-family": "IBM Plex Mono, monospace" }); });
      if (msg) msg.innerHTML = m === "obs" ? T({ vi: "Nhà phân tích chỉ thấy cột Y quan sát.", en: "The analyst sees only the observed column." }) : T({ vi: "Biết cả hai cột, ta tách được tác động khỏi thiên lệch.", en: "With both columns, the effect separates from the bias." });
    } else { const all = []; for (let a = 0; a < 6; a++) for (let b = a + 1; b < 6; b++) for (let k = b + 1; k < 6; k++) { const tr = [a, b, k]; const co = [0, 1, 2, 3, 4, 5].filter(x => !tr.includes(x)); all.push(mean(tr.map(x => Y1[x])) - mean(co.map(x => Y0[x]))); }
      const L = 70, R = 690, X = v => L + (v + 2) / 12 * (R - L);
      tx(s, 10, 34, T({ vi: "20 cách bốc thăm 3 trong 6 hộ: ước lượng so sánh hai nhóm", en: "20 ways to draw 3 of 6 households: difference-in-means estimate" }), { "font-size": 18, fill: c.ink, "font-weight": 600 });
      H.vgrid(s, X, [-2, 0, 2, 4, 6, 8, 10], 60, 380, v => F(v, 0));
      const cnt = {}; all.sort((p, q) => p - q).forEach(v => { const k = Math.round(v * 3) / 3; cnt[k] = (cnt[k] || 0) + 1; el("circle", { cx: X(v), cy: 370 - (cnt[k] - 1) * 24, r: 10, fill: c.ac, opacity: .85, class: "fadein" }, s); });
      const mu = mean(all); el("line", { x1: X(mu), x2: X(mu), y1: 60, y2: 380, stroke: c.ink, "stroke-width": 3 }, s);
      tx(s, X(mu) + 8, 84, T({ vi: "trung bình = ", en: "average = " }) + F(mu, 2) + " = ATE", { "font-size": 18, fill: c.ink, "font-weight": 700 });
      el("line", { x1: X(6.67), x2: X(6.67), y1: 60, y2: 380, stroke: "#9a8f7c", "stroke-width": 2, "stroke-dasharray": "6 6" }, s);
      tx(s, X(6.67) + 8, 120, T({ vi: "tự chọn: 6,67", en: "self-selection: 6.67" }), { "font-size": 16, fill: "#6b6f72" });
      tx(s, 360, 450, T({ vi: "Từng lần bốc thăm có thể lệch vì mẫu chỉ có 6 hộ; bốc thăm không thiên lệch về trung bình.", en: "Each draw can miss with only 6 households; on average the lottery is unbiased." }), { "text-anchor": "middle", "font-size": 16.5, fill: c.ink2 });
      if (msg) msg.innerHTML = T({ vi: "Đây là ý nghĩa chính xác của câu bốc thăm loại bỏ thiên lệch chọn: không thiên lệch về kỳ vọng, chưa chắc chính xác trong một lần.", en: "This is the precise meaning of randomization removing selection bias: unbiased in expectation, not exact in any one draw." }); } };
  seg(ctl, [["obs", { vi: "Dữ liệu quan sát", en: "Observed data" }], ["truth", { vi: "Sự thật đầy đủ", en: "Full truth" }], ["rand", { vi: "Nếu bốc thăm", en: "If randomized" }]], draw, "obs"); draw("obs"); };

FIG.dag = (box, sc) => { const c = C(); const st = { x: false };
  const ctl = h("div", "", null, box); ctl.style.cssText = "padding:6px 8px"; const s = svgIn(box, "0 0 720 560"); s.style.height = "88%";
  const msg = sc.querySelector("[data-msg]");
  const N = { Z: [90, 260], D: [270, 260], Y: [600, 260], X: [435, 90], U: [435, 430] };
  const draw = () => { clear(s); arrowDefs(s, "dg", c.ink); arrowDefs(s, "dgr", c.no); arrowDefs(s, "dgg", c.ok);
    const edge = (a, b, col, mk, dash) => { const [x1, y1] = N[a], [x2, y2] = N[b], dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy), r = 42;
      el("path", { d: `M${x1 + dx / L * r} ${y1 + dy / L * r} L${x2 - dx / L * (r + 6)} ${y2 - dy / L * (r + 6)}`, stroke: col, "stroke-width": 3.5, "marker-end": `url(#${mk})`, "stroke-dasharray": dash || "" }, s); };
    edge("Z", "D", c.ink, "dg"); edge("D", "Y", c.ink, "dg");
    const xc = st.x ? c.ok : c.no, xm = st.x ? "dgg" : "dgr"; edge("X", "D", xc, xm); edge("X", "Y", xc, xm);
    edge("U", "D", c.no, "dgr", "8 6"); edge("U", "Y", c.no, "dgr", "8 6");
    Object.entries(N).forEach(([k, [x, y]]) => { const ctrl = k === "X" && st.x;
      el("circle", { cx: x, cy: y, r: 40, fill: ctrl ? c.acl : "#fff", stroke: k === "U" ? c.ink3 : c.ink, "stroke-width": 3, "stroke-dasharray": k === "U" ? "7 5" : "" }, s);
      if (ctrl) el("rect", { x: x - 46, y: y - 46, width: 92, height: 92, rx: 8, fill: "none", stroke: c.ac, "stroke-width": 3 }, s);
      tx(s, x, y + 9, k, { "text-anchor": "middle", "font-size": 28, "font-weight": 700, fill: c.ink, "font-family": "Newsreader, serif" }); });
    tx(s, 90, 330, T({ vi: "công cụ", en: "instrument" }), { "text-anchor": "middle", "font-size": 14, fill: c.ink3 });
    tx(s, 435, 30, T({ vi: "gây nhiễu, đo được", en: "observed confounder" }), { "text-anchor": "middle", "font-size": 14, fill: c.ink3 });
    tx(s, 435, 500, T({ vi: "gây nhiễu, không đo được", en: "unobserved confounder" }), { "text-anchor": "middle", "font-size": 14, fill: c.ink3 });
    const p1 = st.x ? T({ vi: "D ← X → Y: đã chặn", en: "D ← X → Y: blocked" }) : T({ vi: "D ← X → Y: còn mở", en: "D ← X → Y: open" });
    tx(s, 20, 545, p1, { "font-size": 16, fill: st.x ? c.ok : c.no, "font-weight": 700 });
    tx(s, 700, 545, T({ vi: "D ← U → Y: còn mở", en: "D ← U → Y: open" }), { "text-anchor": "end", "font-size": 16, fill: c.no, "font-weight": 700 });
    if (msg) msg.innerHTML = st.x ? T({ vi: "Kiểm soát X chặn một đường. Đường qua U vẫn mở: hồi quy còn thiên lệch. Lối ra là Z (Buổi 4) hoặc một thiết kế khác.", en: "Controlling X blocks one path. The path through U stays open: the regression is still biased. The way out is Z (Session 4) or another design." }) : T({ vi: "Hai đường cửa sau đều mở. Bấm nút để kiểm soát X.", en: "Both back-door paths are open. Press the button to control for X." }); };
  const b = h("button", "btn ix", T({ vi: "Kiểm soát X", en: "Control for X" }), ctl); b.style.marginTop = "0";
  b.onclick = e => { e.stopPropagation(); st.x = !st.x; b.textContent = st.x ? T({ vi: "Bỏ kiểm soát X", en: "Drop X" }) : T({ vi: "Kiểm soát X", en: "Control for X" }); draw(); };
  draw(); };

FIG.varhs = (box) => { const c = C(), s = svgIn(box, "0 0 720 620");
  bars(s, { title: T({ vi: "Chênh lệch thu nhập hộ theo ba cách so sánh", en: "Household income gap under three comparisons" }), lo: 0, hi: 80, ticks: [0, 20, 40, 60, 80], y0: 70, y1: 430,
    items: [{ lab: T({ vi: "Trước–sau", en: "Before–after" }), sub: T({ vi: "cùng hộ, 2012 → 2014", en: "same households, 2012 → 2014" }), v: 24, col: "#9a8f7c" },
      { lab: T({ vi: "Có và không", en: "With vs without" }), sub: T({ vi: "38,6 so với 22,0", en: "38.6 vs 22.0" }), v: 75, col: c.no },
      { lab: T({ vi: "Ghép cặp + DiD", en: "Matching + DiD" }), sub: T({ vi: "38,6 so với 31,1", en: "38.6 vs 31.1" }), v: 24, col: c.ac }],
    valFmt: v => "+" + F(v, 0) + "%" });
  tx(s, 360, 540, T({ vi: "Ghép cặp + DiD: +24%, tức 7,5 triệu, có ý nghĩa ở mức 10%.", en: "Matching + DiD: +24%, or 7.5 million, significant at the 10% level." }), { "text-anchor": "middle", "font-size": 17, fill: c.ink, "font-weight": 600 }); };

FIG.sim = (box) => { const c = C(), s = svgIn(box, "0 0 720 620");
  bars(s, { title: T({ vi: "Ước lượng tác động trong mô phỏng", en: "Estimated effect in the simulation" }), lo: 0, hi: 6, ticks: [0, 1, 2, 3, 4, 5, 6], y0: 70, y1: 440,
    items: [{ lab: T({ vi: "ATE thật", en: "True ATE" }), v: 3.00, col: "#1d2328" }, { lab: T({ vi: "ATT thật (B)", en: "True ATT (B)" }), v: 3.26, col: "#55606a" },
      { lab: T({ vi: "A: ngẫu nhiên", en: "A: random" }), sub: "Y ~ D", v: 2.97, col: c.ok }, { lab: T({ vi: "B: tự chọn", en: "B: self-selected" }), sub: "Y ~ D", v: 4.83, col: c.no },
      { lab: T({ vi: "B: thêm X", en: "B: add X" }), sub: "Y ~ D + X", v: 3.01, col: c.ac }] });
  tx(s, 360, 570, T({ vi: "Có thêm biến ẩn ảnh hưởng cả D và Y thì cột cuối cũng hỏng.", en: "With a hidden variable driving both D and Y, the last bar fails too." }), { "text-anchor": "middle", "font-size": 16.5, fill: c.ink2 }); };
};
