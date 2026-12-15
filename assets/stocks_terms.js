/* Stock atlas: definitions on hover or tap for the terms the page uses. Forked from trade_terms.js (same engine:
   wraps the first use of each term in each block of <main>, static text and text drawn later, in
   <span class="tt" tabindex="0">; one shared card with the definition in the reader's language). The hero, the page
   bar, SVG, canvas, controls, links and the glossary are left alone. Also opens the folded guide when a link points to it. */
(function () {
  "use strict";
  var vi = function () { return document.documentElement.getAttribute("data-lang") === "vi"; };
  // key: [EN pattern, VI pattern, EN title, VI title, EN definition, VI definition]
  var D = {
    xr: [/excess returns?|beat(s)? the market/i, /lợi suất vượt thị trường|vượt thị trường/i, "Excess return", "Lợi suất vượt thị trường",
      "A stock's return minus the return of the whole market over the same period. Positive: the stock did better than the market.",
      "Lợi suất của một mã trừ lợi suất của cả thị trường trong cùng kỳ. Dương: mã đó đi trên thị trường."],
    hz: [/\bhorizons?\b/i, /\btầm dự báo\b|\btầm\b/i, "Horizon", "Tầm dự báo",
      "How far ahead the model looks: the next month, quarter or year.",
      "Mô hình nhìn trước bao xa: tháng, quý hoặc năm tới."],
    cal: [/calibrated estimates?/i, /ước lượng đã hiệu chỉnh/i, "Calibrated estimate", "Ước lượng đã hiệu chỉnh",
      "The raw estimate shrunk by how much past rankings actually came true. Raw estimates tend to overstate the gaps between stocks.",
      "Ước lượng thô co lại theo mức xếp hạng quá khứ đã thành hiện thực. Ước lượng thô thường phóng đại khoảng cách giữa các mã."],
    raw: [/raw estimates?/i, /ước lượng thô/i, "Raw estimate", "Ước lượng thô",
      "What the model's equation gives before calibration.",
      "Con số phương trình của mô hình cho ra, trước khi hiệu chỉnh."],
    beat: [/beat rate/i, /tỷ lệ vượt/i, "Beat rate", "Tỷ lệ vượt",
      "Among past ranking dates up to 2022, the share of times stocks in the same rank group went on to beat the market.",
      "Trong các ngày xếp hạng quá khứ đến 2022, tỷ lệ số lần các mã cùng nhóm hạng sau đó vượt thị trường."],
    ic: [/\bIC\b|rank correlation/i, /\bIC\b|tương quan hạng/i, "IC (rank correlation)", "IC (tương quan hạng)",
      "How closely the model's ranking matches the ranking of what happened next. 0: no link; 1: the same order.",
      "Mức khớp giữa thứ hạng mô hình đưa ra và thứ hạng thực tế sau đó. 0: không liên quan; 1: trùng thứ tự."],
    fm: [/Fama.MacBeth/, /Fama.MacBeth/, "Fama–MacBeth", "Fama–MacBeth",
      "A method that estimates, date by date, how each signal lined up with later returns across stocks, then averages over dates.",
      "Cách ước lượng, theo từng ngày, mỗi tín hiệu đi cùng lợi suất sau đó của các mã ra sao, rồi lấy trung bình qua các ngày."],
    icc: [/\bICC\b|implied cost of capital/i, /\bICC\b|chi phí vốn ngầm định/i, "ICC (implied cost of capital)", "ICC (chi phí vốn ngầm định)",
      "The return that makes today's market value equal to the forecast stream of future earnings. Used by the struct-1.0 model.",
      "Mức lợi suất làm giá trị thị trường hôm nay bằng dòng lợi nhuận dự báo trong tương lai. Mô hình struct-1.0 dùng chỉ số này."],
    pe: [/\bP\/E\b/, /\bP\/E\b/, "P/E", "P/E", "Market value divided by the last four quarters of earnings.", "Giá trị thị trường chia lợi nhuận bốn quý gần nhất."],
    pb: [/\bP\/B\b/, /\bP\/B\b/, "P/B", "P/B", "Market value divided by book equity.", "Giá trị thị trường chia vốn chủ sở hữu trên sổ sách."],
    roe: [/\bROE\b/, /\bROE\b/, "ROE", "ROE", "Earnings of the last four quarters divided by equity.", "Lợi nhuận bốn quý gần nhất chia vốn chủ sở hữu."],
    cap: [/market cap(italisation|italization)?/i, /vốn hóa/i, "Market capitalisation", "Vốn hóa",
      "The market value of all the company's shares, in billion đồng.", "Giá trị thị trường của toàn bộ cổ phiếu công ty, tính bằng tỷ đồng."],
    hold: [/\bholdout\b/i, /\bholdout\b|dữ liệu giữ lại/i, "Holdout", "Holdout (dữ liệu giữ lại)",
      "Data from 2023 on, kept closed until the final test so the model cannot be tuned to it. No realised result after 2022 appears here.",
      "Dữ liệu từ 2023, đóng lại đến phép thử cuối để mô hình không thể chỉnh theo nó. Trang không có kết quả thực tế nào sau 2022."],
    dsr: [/\bDSR\b|deflated Sharpe/i, /\bDSR\b/, "DSR (deflated Sharpe ratio)", "DSR (Sharpe đã điều chỉnh)",
      "A Sharpe ratio corrected for the number of model versions tried, so that luck from many trials is not read as skill.",
      "Tỷ số Sharpe đã điều chỉnh theo số phiên bản mô hình đã thử, để may mắn từ nhiều lần thử không bị đọc thành năng lực."],
    gm: [/gross margins?/i, /biên lợi nhuận gộp/i, "Gross margin", "Biên lợi nhuận gộp",
      "Revenue minus the cost of goods sold, as a share of revenue.", "Doanh thu trừ giá vốn hàng bán, tính theo phần trăm doanh thu."],
    pi: [/pass.through/i, /hệ số chuyển chi phí|chuyển chi phí/i, "Cost pass-through (π)", "Hệ số chuyển chi phí (π)",
      "The share of an input-cost change a sector passes on to its selling prices. 1: all of it; 0: none, so the margin absorbs it.",
      "Phần thay đổi chi phí đầu vào mà ngành chuyển sang giá bán. 1: chuyển hết; 0: không chuyển, biên lợi nhuận gánh toàn bộ."],
    shock: [/cost shocks?/i, /cú sốc chi phí/i, "Cost shock", "Cú sốc chi phí",
      "The change in a firm's input-cost index from published commodity prices and the exchange rate, weighted by its cost share.",
      "Thay đổi chỉ số chi phí đầu vào của doanh nghiệp, tính từ giá hàng hóa đã công bố và tỷ giá, theo tỷ trọng chi phí."],
    expl: [/\bexploratory\b/i, /\bthăm dò\b/i, "Exploratory", "Thăm dò",
      "A result shown for learning that has not passed its pre-registered test. Not a basis for any conclusion.",
      "Kết quả để tham khảo, chưa qua phép thử đã đăng ký trước. Không dùng làm căn cứ kết luận."],
    bayes: [/\bposterior\b|\bprior\b/i, /hậu nghiệm|tiên nghiệm/i, "Prior and posterior", "Tiên nghiệm và hậu nghiệm",
      "The prior is what the model assumes before seeing a firm's data; the posterior is the updated view after the data.",
      "Tiên nghiệm là điều mô hình giả định trước khi thấy dữ liệu của doanh nghiệp; hậu nghiệm là nhận định đã cập nhật sau dữ liệu."],
    dec: [/\bdeciles?\b|\btenths\b/i, /nhóm mười|10 nhóm/i, "Deciles", "Mười nhóm",
      "Stocks split into ten equal groups by the model's estimate, from lowest to highest.",
      "Các mã chia thành mười nhóm bằng nhau theo ước lượng của mô hình, từ thấp nhất đến cao nhất."],
    icb: [/\bICB\b/, /\bICB\b/, "ICB", "ICB", "Industry Classification Benchmark, the sector list used here (level 2: 19 sectors).", "Chuẩn phân ngành ICB, danh sách ngành dùng ở đây (cấp 2: 19 ngành)."]
  };
  var KEYS = Object.keys(D);
  var SKIP = "script,style,svg,canvas,button,a,input,select,option,textarea,label,summary,.tt,.tt-pop,.at-tip,.at-gloss,.maplibregl-map,.cp-sky-map,[data-noterm],.toc,.atoc,.sa-gbar,.sa-hero,.sa-tip";
  var BLOCK = "p,li,td,th,dt,dd,h2,h3,h4,figcaption,div";
  var used = new WeakMap();

  function wrapIn(root) {
    if (!root || root.nodeType !== 1 || root.closest(SKIP)) return;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        if (!n.nodeValue || n.nodeValue.length < 2 || !/[A-Za-zÀ-ỹ]/.test(n.nodeValue)) return NodeFilter.FILTER_REJECT;
        var p = n.parentNode; return p && p.closest && !p.closest(SKIP) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    var list = []; while (walker.nextNode()) list.push(walker.currentNode);
    list.forEach(function (n) {
      var p = n.parentNode, lv = p.closest("[data-l]"), isVi = lv ? lv.getAttribute("data-l") === "vi" : vi();
      var blk = p.closest(BLOCK) || p, rec = used.get(blk);
      if (!rec) { rec = [{}, {}]; used.set(blk, rec); }
      var seen = rec[isVi ? 1 : 0];
      var node = n, guard = 0;
      while (node && node.parentNode && guard++ < 12) {
        // the earliest match of a term not yet used in this block, so terms are taken in text order
        var best = null;
        KEYS.forEach(function (k) {
          if (seen[k]) return;
          var m = (isVi ? D[k][1] : D[k][0]).exec(node.nodeValue);
          if (m && (!best || m.index < best.m.index || (m.index === best.m.index && m[0].length > best.m[0].length))) best = { k: k, m: m };
        });
        if (!best) break;
        seen[best.k] = 1;
        var after = node.splitText(best.m.index), rest = after.splitText(best.m[0].length), s = document.createElement("span");
        s.className = "tt"; s.tabIndex = 0; s.setAttribute("data-tt", best.k);
        after.parentNode.replaceChild(s, after); s.appendChild(after);
        node = rest;
      }
    });
  }

  // one shared card
  var pop = document.createElement("div"); pop.className = "at-tip tt-pop"; pop.hidden = true; pop.setAttribute("role", "tooltip");
  var cur = null;
  function show(el) {
    var d = D[el.getAttribute("data-tt")]; if (!d) return;
    if (!pop.parentNode) document.body.appendChild(pop);
    pop.textContent = "";
    var h = document.createElement("div"); h.className = "at-tip-h"; var st = document.createElement("strong"); st.textContent = vi() ? d[3] : d[2]; h.appendChild(st);
    var b = document.createElement("div"); b.textContent = vi() ? d[5] : d[4];
    pop.appendChild(h); pop.appendChild(b); pop.hidden = false; cur = el;
    var r = el.getBoundingClientRect(), w = pop.offsetWidth, hh = pop.offsetHeight, vw = document.documentElement.clientWidth;
    var x = Math.max(8, Math.min(r.left, vw - w - 8)), y = r.bottom + 6;
    if (y + hh > window.innerHeight - 8) y = Math.max(8, r.top - hh - 6);
    pop.style.left = x + "px"; pop.style.top = y + "px";
  }
  function hide() { pop.hidden = true; cur = null; }
  document.addEventListener("mouseover", function (e) { var t = e.target.closest && e.target.closest(".tt"); if (t) show(t); });
  document.addEventListener("mouseout", function (e) { var t = e.target.closest && e.target.closest(".tt"); if (t && !t.contains(e.relatedTarget)) hide(); });
  document.addEventListener("focusin", function (e) { if (e.target.classList && e.target.classList.contains("tt")) show(e.target); });
  document.addEventListener("focusout", function (e) { if (e.target.classList && e.target.classList.contains("tt")) hide(); });
  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest(".tt");
    if (t) { if (cur === t && !pop.hidden) hide(); else show(t); return; }
    if (!pop.hidden) hide();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") hide(); });
  window.addEventListener("scroll", function () { if (!pop.hidden) hide(); }, { passive: true });
  document.addEventListener("langchange", hide);

  // the folded guide opens when a link points to it
  function openGuide() {
    var f = document.getElementById("sa-primer-fold");
    if (f && (location.hash === "#sa-primer" || location.hash === "#sa-primer-fold")) f.open = true;
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href="#sa-primer"]');
    if (a) { var f = document.getElementById("sa-primer-fold"); if (f) f.open = true; }
  });
  window.addEventListener("hashchange", openGuide);

  function start() {
    var main = document.querySelector("main"); if (!main) return;
    openGuide();
    wrapIn(main);
    var queue = [], timer = 0;
    var mo = new MutationObserver(function (ms) {
      ms.forEach(function (m) {
        m.addedNodes.forEach(function (n) {
          if (n.nodeType === 1 && !(n.classList && n.classList.contains("tt"))) queue.push(n);
          else if (n.nodeType === 3 && m.target.nodeType === 1 && !m.target.closest(".tt")) { used.delete(m.target.closest(BLOCK) || m.target); queue.push(m.target); }
        });
      });
      if (queue.length && !timer) timer = setTimeout(function () {
        var q = queue; queue = []; timer = 0;
        q.forEach(function (n) { if (n.isConnected) wrapIn(n); });
        mo.takeRecords();   // our own wrapping adds nodes; they need no second pass
      }, 150);
    });
    mo.observe(main, { childList: true, subtree: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
