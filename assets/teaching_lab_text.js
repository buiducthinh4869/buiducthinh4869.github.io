/* Text of the teaching-page simulation (teaching_lab.js), EN and VI. Kept apart so each file stays
   under 40 KB. window.TL_TEXT(num, sgn) returns the table; the interpretation lines are functions of
   the numbers on screen. Loaded before teaching_lab.js. */
window.TL_TEXT = function (num, sgn) {
  "use strict";
  return {
    en: {
      naive: "Simple comparison", rct: "RCT", iv: "IV", did: "DID", rd: "RD", psm: "PSM", scm: "SCM",
      name: {
        naive: "Simple comparison of participants and non-participants",
        rct: "Randomized controlled trial",
        iv: "Instrumental variables: a lottery for places",
        did: "Difference-in-differences",
        rd: "Regression discontinuity at a test cutoff",
        psm: "Propensity score matching",
        scm: "Synthetic control"
      },
      story: {
        naive: "The program is open to everyone, and students decide for themselves whether to join. Students with higher prior ability join more often.",
        rct: "Places in the program are handed out by a coin toss, one toss per student.",
        iv: "Places are handed out by lottery, but not everyone follows it: some winners skip the program, and some strong students get in even without winning.",
        did: "One group of schools starts the program in year two; another group never does. Scores are measured in both years. The program schools already scored higher in year one.",
        rd: "Students who score 0 or more on an entry test get the program; students below 0 do not.",
        psm: "Students choose whether to join, and the school records their prior ability, which drives that choice. Motivation may also matter, but nobody measures it.",
        scm: "One province adopts the program in 2000; twenty other provinces never do. The outcome is the province's average score each year."
      },
      how: {
        naive: "subtract the average score of non-participants from that of participants.",
        rct: "same subtraction, but the coin decides who joins, so the two groups are alike on average in everything else.",
        iv: "divide the score gap between lottery winners and losers by the gap in the share who attend.",
        did: "take the change in program schools and subtract the change in comparison schools over the same years.",
        rd: "fit a line on each side of the cutoff, using students near it, and read the jump at 0.",
        psm: "predict each student's chance of joining from prior ability, then compare each participant with non-participants who had a similar chance.",
        scm: "weight the other provinces so their mix tracks the treated province before 2000; after 2000 the gap between the two is the estimate."
      },
      howL: "How it estimates",
      est: "Estimate", truth: "True effect", bias: "Bias",
      close: "Close to the true effect.", off: "Off by {d} points.",
      need: "What it needs", lecture: "Lecture", sess: "Session", paper: "Paper presentation",
      needs: {
        naive: "the two groups would score the same without the program. Here they would not: participants have higher ability.",
        rct: "the coin toss is the only reason a student gets the program, and one student's program does not change another's score.",
        iv: "the lottery changes who attends, affects scores only through attending, and no one attends because they lost.",
        did: "both groups of schools would have moved in parallel without the program.",
        rd: "students cannot place themselves just above the cutoff, and nothing else jumps at 0.",
        psm: "everything that drives both joining and scores is measured and used in the score.",
        scm: "a mix of other provinces can track the treated one before 2000, and nothing else hits it after."
      },
      tau: "True effect of the program (points)", tauH: "The simulation knows it. The designs only see the scores and have to estimate it.",
      sel: "How much prior ability drives joining", selH: "0 = joining is like a coin toss. Move right: stronger students join more often, and the simple comparison drifts away from the truth.",
      comp: "Share of students who follow the lottery", compH: "These students attend only if they win. The rest always attend (the strongest) or never attend (the weakest), whatever the lottery says.",
      delta: "Extra rise of the program schools without the program", deltaH: "0 = the two groups would have moved in parallel. Move right: the program schools were already rising faster, and DID takes that for an effect.",
      bw: "How far from the cutoff a student may be", bwH: "Narrow: few students, so the estimate is noisy. Wide: more students, and the estimate leans more on the straight lines.",
      hid: "How much unmeasured motivation matters", hidH: "0 = joining depends only on measured prior ability, and matching works. Move right: motivated students join more and score higher, and matching cannot see it.",
      ndraw: "Number of draws", run: "Run", clear: "Clear", running: "Running…",
      drawH: "Each draw tosses a new coin for each of the same 300 students and records the estimate. Type any number from 1 to 5,000.",
      hist: "Estimates of all draws so far", nd: "{n} draws · mean {m} · middle 95% from {a} to {b}",
      view: "Show", lv: "Scores", gp: "Gaps and placebos",
      viewH: "Scores: each province's average score. Gaps: real minus synthetic, for the treated province and for every other province run as if it had the policy (placebos).",
      inP: "In the program", outP: "Not in the program", won: "Won the lottery", lost: "Lost the lottery",
      filled: "filled = attends, hollow = does not",
      before: "Year 1", after: "Year 2", tg: "Program schools", cg: "Comparison schools", cf: "Program schools, no program",
      score: "Entry test score (cutoff at 0)", cutoff: "cutoff", outcome: "Test score", mean: "mean",
      ps: "Predicted chance of joining (propensity score)", matched: "matched", unmatched: "not used",
      unit: "Province with the program", synth: "Synthetic province", donors: "Other provinces", plac: "placebo", policy: "program starts",
      gap: "gap",
      rf: "Score gap, winners vs losers", fs: "Gap in the share attending", wald: "Score gap ÷ attendance gap", naiveAlso: "Attendees vs non-attendees",
      student: "Student", ability: "prior ability", y0: "score without the program", y1: "score with the program", seen: "observed",
      inT: "in the program", outT: "not in the program", complier: "follows the lottery", always: "always attends", never: "never attends", motiv: "motivation (not measured)",
      pre: "Pre-2000 fit, average miss (points)",
      interp: {
        naive: function (o) { return "Students in the program score " + num(o.est) + " points more on average, but the program itself adds " + num(o.tau) + ". The other " + sgn(o.bias) + " points come from who joined: their prior ability averages " + sgn(o.aT) + ", against " + sgn(o.aC) + " for the rest."; },
        rct: function (o) {
          var s = "In this draw, prior ability averages " + sgn(o.aT) + " in the program and " + sgn(o.aC) + " outside it, so the gap of " + num(o.est) + " points is mostly the program plus chance.";
          if (o.n >= 20) s += " Over " + num(o.n, 0) + " draws the estimates average " + num(o.hm) + ", against a true effect of " + num(o.tau) + ": single draws miss, but not in one direction.";
          else s += " Run many draws to see where the estimates land.";
          return s;
        },
        iv: function (o) { return "Winning raised the share attending by " + num(o.fs * 100, 0) + " percentage points and the average score by " + num(o.rf) + ". Only the lottery differs between winners and losers, so " + num(o.rf) + " ÷ " + num(o.fs, 2) + " = " + num(o.est) + " is the effect for students who follow the lottery. Comparing attendees with non-attendees directly gives " + num(o.naive) + ", because the strongest students attend whatever happens."; },
        did: function (o) {
          var s = "Program schools went from " + num(o.tp) + " to " + num(o.ta) + " (" + sgn(o.ta - o.tp) + "); comparison schools from " + num(o.cp) + " to " + num(o.ca) + " (" + sgn(o.ca - o.cp) + "). The comparison schools show how much scores would have risen anyway, so the effect is " + sgn(o.ta - o.tp) + " − " + sgn(o.ca - o.cp) + " = " + num(o.est) + ". The head start of the program schools cancels out.";
          if (o.delta > 0) s += " Here, though, the program schools were rising " + num(o.delta) + " points faster on their own, and DID counts that as part of the effect.";
          return s;
        },
        rd: function (o) { return "Just above the cutoff the fitted line reaches " + num(o.yr) + "; just below it, " + num(o.yl) + ". Students that close to 0 are alike in ability, so the jump of " + num(o.est) + " points is credited to the program. The band holds " + num(o.nb, 0) + " of 300 students."; },
        psm: function (o) {
          var s = "Comparing participants with everyone else gives " + num(o.naive) + ". Matching compares each participant with the five non-participants whose predicted chance of joining is closest; prior ability then averages " + sgn(o.aT) + " among participants and " + sgn(o.aM) + " among their matches. The matched gap is " + num(o.est) + ".";
          if (o.hid > 0.2) s += " Motivation also drove joining and scores, and the score cannot see it, so part of the gap is still motivation, not the program.";
          return s;
        },
        scm: function (o) { return "Before 2000 the synthetic province misses the real one by " + num(o.rmse, 2) + " points on average. After 2000 the real province sits " + num(o.est) + " points above it. " + num(o.k, 0) + " of " + num(o.m, 0) + " placebo provinces show a gap that large, so a gap of this size is " + (o.k <= 1 ? "rare by chance." : "not rare by chance."); }
      }
    },
    vi: {
      naive: "So sánh thô", rct: "RCT", iv: "IV", did: "DID", rd: "RD", psm: "PSM", scm: "SCM",
      name: {
        naive: "So sánh thô người tham gia và không tham gia",
        rct: "Thử nghiệm ngẫu nhiên có đối chứng",
        iv: "Biến công cụ: xổ số suất học",
        did: "Khác biệt kép",
        rd: "Hồi quy gián đoạn tại ngưỡng điểm",
        psm: "Ghép cặp điểm xu hướng",
        scm: "Đối chứng tổng hợp"
      },
      story: {
        naive: "Chương trình mở cho mọi người, học sinh tự quyết định có tham gia hay không. Học sinh có năng lực ban đầu cao hơn tham gia nhiều hơn.",
        rct: "Suất học được phát bằng tung đồng xu, mỗi học sinh một lần tung.",
        iv: "Suất học được phát bằng xổ số, nhưng không phải ai cũng làm theo: có người trúng mà không đi học, và có học sinh giỏi không trúng vẫn vào được.",
        did: "Một nhóm trường bắt đầu chương trình từ năm thứ hai; nhóm kia không bao giờ có. Điểm được đo cả hai năm. Nhóm trường có chương trình vốn đã điểm cao hơn từ năm thứ nhất.",
        rd: "Học sinh đạt từ 0 điểm trở lên trong bài kiểm tra đầu vào được tham gia; dưới 0 thì không.",
        psm: "Học sinh tự chọn tham gia, và nhà trường ghi lại năng lực ban đầu, yếu tố quyết định lựa chọn đó. Động lực học có thể cũng quan trọng, nhưng không ai đo.",
        scm: "Một tỉnh áp dụng chương trình từ năm 2000; hai mươi tỉnh khác không bao giờ áp dụng. Kết quả là điểm trung bình của tỉnh mỗi năm."
      },
      how: {
        naive: "lấy điểm trung bình của người tham gia trừ điểm trung bình của người không tham gia.",
        rct: "cùng phép trừ đó, nhưng đồng xu quyết định ai tham gia, nên hai nhóm giống nhau về trung bình ở mọi mặt khác.",
        iv: "chia chênh lệch điểm giữa người trúng và không trúng xổ số cho chênh lệch tỷ lệ đi học.",
        did: "lấy mức thay đổi của trường có chương trình trừ mức thay đổi của trường so sánh trong cùng khoảng thời gian.",
        rd: "khớp một đường thẳng ở mỗi bên ngưỡng, dùng học sinh gần ngưỡng, và đọc bước nhảy tại 0.",
        psm: "dự đoán xác suất tham gia của từng học sinh từ năng lực ban đầu, rồi so mỗi người tham gia với những người không tham gia có xác suất gần bằng.",
        scm: "gán trọng số cho các tỉnh khác để tổ hợp của chúng bám theo tỉnh có chương trình trước năm 2000; sau năm 2000, khoảng cách giữa hai đường là ước lượng."
      },
      howL: "Cách ước lượng",
      est: "Ước lượng", truth: "Tác động thật", bias: "Thiên lệch",
      close: "Sát với tác động thật.", off: "Lệch {d} điểm.",
      need: "Điều kiện cần", lecture: "Bài giảng", sess: "Buổi", paper: "Trình bày paper",
      needs: {
        naive: "hai nhóm lẽ ra có cùng điểm nếu không có chương trình. Ở đây không đúng: người tham gia có năng lực cao hơn.",
        rct: "đồng xu là lý do duy nhất để một học sinh được tham gia, và việc học sinh này tham gia không làm thay đổi điểm của học sinh khác.",
        iv: "xổ số làm thay đổi ai đi học, chỉ tác động lên điểm qua việc đi học, và không ai đi học vì đã không trúng.",
        did: "hai nhóm trường lẽ ra đi song song nếu không có chương trình.",
        rd: "học sinh không tự đặt mình ngay trên ngưỡng được, và không có gì khác nhảy bậc tại 0.",
        psm: "mọi yếu tố ảnh hưởng đến cả việc tham gia lẫn điểm số đều được đo và đưa vào điểm xu hướng.",
        scm: "tổ hợp các tỉnh khác bám được tỉnh có chương trình trước năm 2000, và sau đó tỉnh này không gặp cú sốc nào khác."
      },
      tau: "Tác động thật của chương trình (điểm)", tauH: "Mô phỏng biết con số này. Các thiết kế chỉ thấy điểm số và phải ước lượng nó.",
      sel: "Năng lực ban đầu quyết định việc tham gia tới mức nào", selH: "0 = tham gia như tung đồng xu. Kéo sang phải: học sinh giỏi tham gia nhiều hơn, và so sánh thô lệch dần khỏi giá trị thật.",
      comp: "Tỷ lệ học sinh làm theo xổ số", compH: "Những học sinh này chỉ đi học khi trúng. Số còn lại luôn đi học (giỏi nhất) hoặc không bao giờ đi (yếu nhất), bất kể kết quả xổ số.",
      delta: "Mức tăng thêm của nhóm trường có chương trình khi không có chương trình", deltaH: "0 = hai nhóm lẽ ra đi song song. Kéo sang phải: nhóm trường có chương trình vốn đã tăng nhanh hơn, và DID tính nhầm phần đó là tác động.",
      bw: "Học sinh được cách ngưỡng tối đa bao xa", bwH: "Hẹp: ít học sinh nên ước lượng nhiễu. Rộng: nhiều học sinh hơn, ước lượng dựa nhiều hơn vào các đường thẳng.",
      hid: "Động lực không đo được quan trọng tới mức nào", hidH: "0 = việc tham gia chỉ phụ thuộc năng lực ban đầu đã đo, và ghép cặp cho kết quả đúng. Kéo sang phải: học sinh có động lực tham gia nhiều hơn và điểm cao hơn, mà ghép cặp không thấy được.",
      ndraw: "Số lần rút", run: "Chạy", clear: "Xoá", running: "Đang chạy…",
      drawH: "Mỗi lần rút tung lại đồng xu cho từng học sinh trong cùng 300 học sinh và ghi lại ước lượng. Nhập số bất kỳ từ 1 đến 5.000.",
      hist: "Ước lượng của tất cả các lần rút", nd: "{n} lần rút · trung bình {m} · 95% ở giữa từ {a} đến {b}",
      view: "Xem", lv: "Điểm số", gp: "Khoảng cách và giả dược",
      viewH: "Điểm số: điểm trung bình của từng tỉnh. Khoảng cách: tỉnh thật trừ tỉnh tổng hợp, cho tỉnh có chương trình và cho từng tỉnh khác được chạy như thể có chính sách (giả dược).",
      inP: "Tham gia chương trình", outP: "Không tham gia", won: "Trúng xổ số", lost: "Không trúng",
      filled: "chấm đặc = đi học, chấm rỗng = không",
      before: "Năm 1", after: "Năm 2", tg: "Trường có chương trình", cg: "Trường so sánh", cf: "Nếu không có chương trình",
      score: "Điểm kiểm tra đầu vào (ngưỡng tại 0)", cutoff: "ngưỡng", outcome: "Điểm số", mean: "TB",
      ps: "Xác suất tham gia dự đoán (điểm xu hướng)", matched: "được ghép", unmatched: "không dùng",
      unit: "Tỉnh có chương trình", synth: "Tỉnh tổng hợp", donors: "Các tỉnh khác", plac: "giả dược", policy: "bắt đầu chương trình",
      gap: "chênh lệch",
      rf: "Chênh điểm, trúng so với không trúng", fs: "Chênh lệch tỷ lệ đi học", wald: "Chênh điểm ÷ chênh tỷ lệ đi học", naiveAlso: "Người đi học so với người không đi",
      student: "Học sinh", ability: "năng lực ban đầu", y0: "điểm nếu không tham gia", y1: "điểm nếu tham gia", seen: "quan sát được",
      inT: "tham gia chương trình", outT: "không tham gia", complier: "làm theo xổ số", always: "luôn đi học", never: "không bao giờ đi", motiv: "động lực (không đo)",
      pre: "Độ khớp trước 2000, sai lệch trung bình (điểm)",
      interp: {
        naive: function (o) { return "Học sinh tham gia có điểm trung bình cao hơn " + num(o.est) + " điểm, nhưng riêng chương trình chỉ cộng " + num(o.tau) + ". Phần " + sgn(o.bias) + " điểm còn lại đến từ việc ai tham gia: năng lực ban đầu trung bình của họ là " + sgn(o.aT) + ", của những người còn lại là " + sgn(o.aC) + "."; },
        rct: function (o) {
          var s = "Ở lần rút này, năng lực ban đầu trung bình là " + sgn(o.aT) + " trong nhóm tham gia và " + sgn(o.aC) + " ở nhóm còn lại, nên chênh lệch " + num(o.est) + " điểm chủ yếu là chương trình cộng với may rủi.";
          if (o.n >= 20) s += " Qua " + num(o.n, 0) + " lần rút, trung bình các ước lượng là " + num(o.hm) + ", so với tác động thật " + num(o.tau) + ": từng lần rút có thể trượt, nhưng không lệch về một phía.";
          else s += " Hãy chạy nhiều lần rút để xem các ước lượng rơi vào đâu.";
          return s;
        },
        iv: function (o) { return "Trúng xổ số làm tỷ lệ đi học tăng " + num(o.fs * 100, 0) + " điểm phần trăm và điểm trung bình tăng " + num(o.rf) + ". Người trúng và không trúng chỉ khác nhau ở xổ số, nên " + num(o.rf) + " ÷ " + num(o.fs, 2) + " = " + num(o.est) + " là tác động với những học sinh làm theo xổ số. So thẳng người đi học với người không đi cho ra " + num(o.naive) + ", vì học sinh giỏi nhất luôn đi học dù thế nào."; },
        did: function (o) {
          var s = "Trường có chương trình đi từ " + num(o.tp) + " lên " + num(o.ta) + " (" + sgn(o.ta - o.tp) + "); trường so sánh từ " + num(o.cp) + " lên " + num(o.ca) + " (" + sgn(o.ca - o.cp) + "). Trường so sánh cho biết điểm lẽ ra tăng bao nhiêu khi không có chương trình, nên tác động là " + sgn(o.ta - o.tp) + " − " + sgn(o.ca - o.cp) + " = " + num(o.est) + ". Lợi thế xuất phát của nhóm có chương trình bị trừ đi.";
          if (o.delta > 0) s += " Tuy nhiên ở đây nhóm có chương trình vốn đã tự tăng nhanh hơn " + num(o.delta) + " điểm, và DID tính phần đó vào tác động.";
          return s;
        },
        rd: function (o) { return "Ngay trên ngưỡng, đường khớp đạt " + num(o.yr) + "; ngay dưới ngưỡng là " + num(o.yl) + ". Học sinh sát điểm 0 có năng lực giống nhau, nên bước nhảy " + num(o.est) + " điểm được quy cho chương trình. Băng hiện có " + num(o.nb, 0) + " trên 300 học sinh."; },
        psm: function (o) {
          var s = "So người tham gia với tất cả những người còn lại cho ra " + num(o.naive) + ". Ghép cặp so mỗi người tham gia với năm người không tham gia có xác suất tham gia dự đoán gần nhất; khi đó năng lực ban đầu trung bình là " + sgn(o.aT) + " ở người tham gia và " + sgn(o.aM) + " ở người được ghép. Chênh lệch sau ghép cặp là " + num(o.est) + ".";
          if (o.hid > 0.2) s += " Động lực cũng ảnh hưởng đến việc tham gia và điểm số mà điểm xu hướng không thấy, nên một phần chênh lệch vẫn là động lực chứ không phải chương trình.";
          return s;
        },
        scm: function (o) { return "Trước năm 2000, tỉnh tổng hợp lệch tỉnh thật trung bình " + num(o.rmse, 2) + " điểm. Sau năm 2000, tỉnh thật cao hơn " + num(o.est) + " điểm. " + num(o.k, 0) + " trên " + num(o.m, 0) + " tỉnh giả dược có khoảng cách lớn như vậy, nên khoảng cách cỡ này " + (o.k <= 1 ? "hiếm khi xảy ra do ngẫu nhiên." : "không hiếm khi xảy ra do ngẫu nhiên."); }
      }
    }
  };
};
