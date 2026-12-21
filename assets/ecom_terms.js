/* E-commerce atlas (Etsy chapter): definitions on hover or tap for every term the page uses.
   Same mechanism as trade_terms.js. Scans the text of <main> (static HTML and text drawn later by the figures, through a
   MutationObserver) and wraps the first use of each term in each block and language in <span class="tt" tabindex="0">.
   Pointing at it, focusing it or tapping it opens one shared card (.at-tip.tt-pop) with the definition in the reader's
   language. SVG, canvas, form controls, links, buttons, the glossary itself, the hero stage (.ec-hero) and anything with
   data-nocol are left alone. Also opens the folded guide (#ec-primer-fold) when a link points to #ec-primer. */
(function () {
  "use strict";
  var vi = function () { return document.documentElement.getAttribute("data-lang") === "vi"; };
  // key: [EN pattern, VI pattern, EN title, VI title, EN definition, VI definition]
  var D = {
    lst: [/\blistings?\b/i, /(?<![\p{L}])tin đăng(?![\p{L}])/iu, "Listing", "Tin đăng",
      "One item that a shop has put up for sale on Etsy, with its own page and price. The atlas counts each listing once.",
      "Một mặt hàng mà một cửa hàng đăng bán trên Etsy, có trang và giá riêng. Atlas chỉ đếm mỗi tin đăng một lần."],
    term: [/\bsearch terms?\b/i, /(?<![\p{L}])từ khóa tìm kiếm(?![\p{L}])/iu, "Search term", "Từ khóa tìm kiếm",
      "A phrase typed into the search box. The atlas uses a fixed list of everyday goods, the same on every platform, and collects what Etsy returns for each phrase. Some phrases drift on Etsy toward other things.",
      "Cụm từ gõ vào ô tìm kiếm. Atlas dùng một danh sách cố định các mặt hàng quen thuộc, giống nhau trên mọi nền tảng, và thu về những gì Etsy trả lại cho từng cụm. Một số cụm trên Etsy lệch sang những thứ khác."],
    price: [/\bprices? per listing\b|\bprices? in US\$|\bUS dollars?\b/i, /(?<![\p{L}])(giá mỗi tin đăng|giá (tính )?bằng US\$)/iu, "Price per listing", "Giá mỗi tin đăng",
      "The price shown on a listing, turned into US dollars with the reference rates of one day, so that prices set in different currencies can be compared.",
      "Mức giá ghi trên một tin đăng, quy đổi sang đô la Mỹ theo tỷ giá tham chiếu của một ngày, để so sánh được các giá đặt bằng những đồng tiền khác nhau."],
    med: [/\bmedians?\b/i, /(?<![\p{L}])trung vị(?![\p{L}])/iu, "Median", "Trung vị",
      "The middle value: half of the listings cost less and half cost more. A few very dear listings do not pull it up, as they would an average.",
      "Giá trị ở giữa: một nửa số tin đăng rẻ hơn và một nửa đắt hơn. Vài tin đăng rất đắt không kéo nó lên như kéo số trung bình."],
    pct: [/\b(?:\d+(?:st|nd|rd|th)(?: and \d+(?:st|nd|rd|th))? )?percentiles?\b/i, /(?<![\p{L}])phân vị(?![\p{L}])/iu, "Percentile", "Phân vị",
      "The price below which a given share of listings falls. The lower percentile marks the cheapest tenth of listings and the upper one the start of the dearest tenth.",
      "Mức giá mà một tỷ lệ nhất định số tin đăng nằm dưới. Phân vị thấp đánh dấu một phần mười tin đăng rẻ nhất, phân vị cao đánh dấu nơi bắt đầu của một phần mười đắt nhất."],
    spread: [/\bspreads?\b|\bp90 ?\/ ?p10\b|\bprices? (?:are )?[\d.,]+× apart/i, /(?<![\p{L}])(độ phân tán|giá cách nhau [\d.,]+×)/iu, "Spread", "Độ phân tán giá",
      "The upper end of a term's prices divided by its lower end: how many times dearer the dear end is than the cheap end. A larger number means prices lie further apart.",
      "Đầu giá cao của một từ khóa chia cho đầu giá thấp: đầu đắt gấp mấy lần đầu rẻ. Con số càng lớn thì giá càng cách xa nhau."],
    log: [/\blog(?:arithmic)? scale\b|\(log\)/i, /(?<![\p{L}])thang log(?:arit)?(?![\p{L}])|\(log(?:arit)?\)/iu, "Log scale", "Thang log",
      "An axis where each equal step multiplies the value, so cheap and dear items fit on one chart and equal distances mean equal ratios.",
      "Trục mà mỗi bước bằng nhau là một lần nhân giá trị, nên hàng rẻ và hàng đắt cùng nằm vừa một hình, và khoảng cách bằng nhau nghĩa là tỷ lệ bằng nhau."],
    sold: [/\blifetime (?:shop )?sales\b|\blifetime sold\b/i, /(?<![\p{L}])tổng đơn đã bán( từ trước tới nay)?(?![\p{L}])/iu, "Lifetime sales", "Tổng đơn đã bán từ trước tới nay",
      "The total number of orders a shop has filled since it opened, as Etsy shows it. It is not sales in a recent period, and large shops are over-represented because shops enter through search results.",
      "Tổng số đơn mà một cửa hàng đã giao từ khi mở, như Etsy hiển thị. Đó không phải doanh số của một kỳ gần đây, và cửa hàng lớn có mặt nhiều hơn vì cửa hàng vào mẫu qua kết quả tìm kiếm."],
    pos: [/\bsearch positions?\b|\bposition in (?:the )?search results?\b/i, /(?<![\p{L}])(vị trí trong kết quả tìm kiếm|vị trí tìm kiếm)(?![\p{L}])/iu, "Search position", "Vị trí trong kết quả tìm kiếm",
      "Where a listing appears among the results of a search term on the day of collection, in Etsy's default order. Zero is the top; one is the last row collected.",
      "Chỗ một tin đăng nằm trong kết quả của một từ khóa vào ngày thu thập, theo thứ tự mặc định của Etsy. Số không là đầu danh sách; số một là hàng cuối cùng thu được."],
    rho: [/\bSpearman(?:'s)?(?: (?:rank )?correlation)?|\brho\b|\brank correlation\b/i, /(?<![\p{L}])(tương quan Spearman|tương quan hạng|Spearman|rho)(?![\p{L}])/iu, "Spearman correlation", "Tương quan Spearman",
      "A number from minus one to plus one that says whether two things rank together: near zero, no clear pattern; positive, high goes with high; negative, high goes with low. It compares ranks, not sizes.",
      "Con số từ âm một đến một cho biết hai đại lượng có xếp hạng cùng chiều không: gần không là chưa thấy quy luật; dương là cao đi cùng cao; âm là cao đi cùng thấp. Nó so sánh thứ hạng chứ không so sánh độ lớn."],
    lor: [/\bLorenz curves?\b/i, /(?<![\p{L}])đường Lorenz(?![\p{L}])/iu, "Lorenz curve", "Đường Lorenz",
      "Shops lined up from smallest to largest along one axis, with their running share of all sales on the other. The further the curve bends below the straight diagonal, the more sales sit with a few shops.",
      "Các cửa hàng xếp từ nhỏ đến lớn dọc một trục, còn trục kia là tỷ trọng cộng dồn của họ trong toàn bộ doanh số. Đường cong càng võng xuống dưới đường chéo thẳng thì doanh số càng nằm ở vài cửa hàng."],
    gini: [/\bGini\b(?: (?:coefficient|index))?/i, /(?<![\p{L}])(hệ số Gini|Gini)(?![\p{L}])/iu, "Gini coefficient", "Hệ số Gini",
      "One number for how unequal a Lorenz curve is: zero when every shop sells the same amount, one when a single shop sells everything.",
      "Một con số cho biết đường Lorenz bất bình đẳng đến đâu: bằng không khi mọi cửa hàng bán như nhau, bằng một khi một cửa hàng bán tất cả."],
    pers: [/\bpersonali[sz]able\b/i, /(?<![\p{L}])(cho phép cá nhân hóa|có thể cá nhân hóa)(?![\p{L}])/iu, "Personalisable", "Cho phép cá nhân hóa",
      "A listing where the buyer can ask for a custom name, text or option, as the shop marks it on Etsy.",
      "Tin đăng mà người mua có thể đặt tên, chữ hoặc tùy chọn riêng, theo cách cửa hàng đánh dấu trên Etsy."],
    rest: [/\brest of the world\b/i, /(?<![\p{L}])phần còn lại của thế giới(?![\p{L}])/iu, "Rest of the world", "Phần còn lại của thế giới",
      "Every listing of the search term from a known seller country other than the one chosen, the United States included.",
      "Mọi tin đăng của từ khóa từ một nước người bán đã biết, khác với nước đang chọn, kể cả Hoa Kỳ."],
    sc: [/\bseller countr(?:y|ies)\b|\bshipping-from countr(?:y|ies)\b/i, /(?<![\p{L}])(nước người bán|nước của người bán|quốc gia của người bán)(?![\p{L}])/iu, "Seller country", "Nước người bán",
      "The country the listing ships from; when that is missing, the location of the shop. It is neither the buyer's country nor where the goods were made.",
      "Nước mà tin đăng giao hàng đi; nếu thiếu thì là nơi đặt cửa hàng. Đó không phải nước của người mua, cũng không phải nơi sản xuất hàng."],
    ecb: [/\bECB(?: reference rates?)?\b|\bEuropean Central Bank\b/, /(?<![\p{L}])(tỷ giá tham chiếu (của )?ECB|ECB)(?![\p{L}])/u, "ECB reference rate", "Tỷ giá tham chiếu ECB",
      "The daily exchange rates of the euro that the European Central Bank publishes. The atlas converts every price with the rates of a single day.",
      "Tỷ giá hằng ngày của đồng euro do Ngân hàng Trung ương châu Âu công bố. Atlas quy đổi mọi mức giá theo tỷ giá của một ngày duy nhất."],
    disp: [/\bprice dispersion\b/i, /(?<![\p{L}])(?<!độ )phân tán giá(?![\p{L}])/iu, "Price dispersion", "Phân tán giá",
      "How far apart the prices of similar goods lie. In economics it tests how well a market works: if buyers could compare offers at no cost, identical goods would sell at one price.",
      "Mức độ cách xa nhau của giá các hàng hóa tương tự. Trong kinh tế học, đó là phép thử xem thị trường vận hành tốt đến đâu: nếu người mua so sánh các chào giá không tốn kém, hàng giống hệt nhau sẽ bán cùng một giá."],
    cost: [/\bsearch costs?\b/i, /(?<![\p{L}])chi phí tìm kiếm(?![\p{L}])/iu, "Search costs", "Chi phí tìm kiếm",
      "The time and effort a buyer spends finding and comparing offers. Theory says that when search is costly, sellers can keep different prices for the same good.",
      "Thời gian và công sức người mua bỏ ra để tìm và so sánh các chào giá. Lý thuyết cho rằng khi tìm kiếm tốn kém, người bán có thể giữ những mức giá khác nhau cho cùng một món hàng."]
  };
  var KEYS = Object.keys(D);
  var SKIP = "script,style,svg,canvas,button,a,input,select,option,textarea,label,summary,.tt,.tt-pop,.at-tip,.at-gloss,.ec-hero,.v3-t1,.v3-big,[data-nocol],[data-noterm],.toc,.atoc";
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
          if (m && m[0].length && (!best || m.index < best.m.index || (m.index === best.m.index && m[0].length > best.m[0].length))) best = { k: k, m: m };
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
    var f = document.getElementById("ec-primer-fold");
    if (f && (location.hash === "#ec-primer" || location.hash === "#ec-primer-fold")) f.open = true;
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href="#ec-primer"]');
    if (a) { var f = document.getElementById("ec-primer-fold"); if (f) f.open = true; }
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
