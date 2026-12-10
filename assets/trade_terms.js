/* Trade atlas: definitions on hover or tap for every term the page uses (Thinh, 2026-12-10).
   Scans the text of <main> (static HTML and text drawn later by the figures, through a MutationObserver) and wraps
   the first use of each term in each block in <span class="tt" tabindex="0">. Pointing at it, focusing it or tapping
   it opens one shared card (.at-tip.tt-pop) with the definition in the reader's language. SVG, canvas, form controls,
   links, buttons, the glossary itself and the map are left alone. Also opens the folded guide when a link points to it. */
(function () {
  "use strict";
  var vi = function () { return document.documentElement.getAttribute("data-lang") === "vi"; };
  // key: [EN pattern, VI pattern, EN title, VI title, EN definition, VI definition]
  var D = {
    rca: [/\bRCA\b/, /\bRCA\b/, "RCA (revealed comparative advantage)", "RCA (lợi thế so sánh hiện hữu)",
      "The product's share in the country's exports divided by its share in world exports. Above 1: the country specialises in the product.",
      "Tỷ trọng của sản phẩm trong xuất khẩu của nước đó chia cho tỷ trọng của nó trong xuất khẩu thế giới. Lớn hơn 1: nước đó chuyên môn hóa vào sản phẩm này."],
    hhi: [/\bHHI\b|market concentration/i, /\bHHI\b|mức tập trung (của )?thị trường/i, "HHI (market concentration)", "HHI (mức tập trung thị trường)",
      "The sum of all exporters' squared world shares. Near 0 when many countries share the market; 1 when one country sells it all.",
      "Tổng bình phương thị phần thế giới của mọi nước xuất khẩu. Gần 0 khi nhiều nước chia nhau thị trường; bằng 1 khi một nước bán toàn bộ."],
    spp: [/\bSPP\b|Strategic Product Position/, /\bSPP\b|Vị thế sản phẩm chiến lược/, "SPP (Strategic Product Position)", "SPP (Vị thế sản phẩm chiến lược)",
      "How hard a country would be to replace in a product: the average of three scores, scarcity, value-chain embeddedness and capability. The percentile ranks it among all positions of the year: 90 means stronger than nine in ten.",
      "Mức độ khó thay thế một nước ở một sản phẩm: trung bình của ba điểm số, độ khan hiếm, gắn kết chuỗi giá trị và năng lực. Phân vị xếp nó giữa mọi vị thế cùng năm: 90 nghĩa là mạnh hơn chín trên mười vị thế."],
    fit: [/\bFitness\b/, /\bFitness\b/, "Fitness", "Fitness",
      "A score of a country's export capability: high when it exports many products, especially complex ones (Tacchella and co-authors, 2012). Ranked among countries exporting at least US$ 1 billion.",
      "Điểm năng lực xuất khẩu của một nước: cao khi nước đó xuất khẩu nhiều sản phẩm, nhất là sản phẩm phức tạp (Tacchella và cộng sự, 2012). Xếp hạng giữa các nước xuất khẩu từ 1 tỷ US$."],
    cpx: [/\b[Cc]omplexity\b|\bcomplex\b/, /độ phức tạp|phức tạp/i, "Product complexity", "Độ phức tạp của sản phẩm",
      "High when even the least fit exporters of a product are fit countries; one weak exporter is enough to mark a product as simple.",
      "Cao khi ngay cả nước xuất khẩu yếu nhất của sản phẩm cũng có Fitness cao; chỉ cần một nước yếu xuất khẩu được là sản phẩm bị coi là đơn giản."],
    hs6: [/\bHS ?6\b|\bHS ?\d{6}\b/, /\bHS ?6\b|\bHS ?\d{6}\b/, "HS6 product", "Sản phẩm HS6",
      "A product at the six-digit level of the Harmonized System that customs use worldwide (2012 edition): about five thousand products.",
      "Một sản phẩm ở cấp sáu chữ số của Hệ thống hài hòa mà hải quan khắp thế giới dùng (bản 2012): khoảng năm nghìn sản phẩm."],
    ch: [/\b[Cc]hapters?\b/, /(?<![\p{L}])[Cc]hương(?![\p{L}])/u, "HS chapter", "Chương HS",
      "The first two digits of an HS code: a group of related products, for example 85, electrical machinery.",
      "Hai chữ số đầu của mã HS: một nhóm sản phẩm liên quan, ví dụ 85, máy móc và thiết bị điện."],
    choke: [/chokepoint( products?)?/i, /(sản phẩm )?điểm nghẽn/i, "Chokepoint product", "Sản phẩm điểm nghẽn",
      "A product where a single country sells at least half of world exports.",
      "Sản phẩm mà một nước bán từ một nửa xuất khẩu thế giới trở lên."],
    share: [/world share|share of world exports|world market/i, /thị phần (xuất khẩu )?thế giới|thị trường thế giới/i, "World share", "Thị phần thế giới",
      "A country's exports of a product divided by all countries' exports of it.",
      "Xuất khẩu một sản phẩm của một nước chia cho tổng xuất khẩu sản phẩm đó của mọi nước."],
    emb: [/(value-chain )?embeddedness/i, /gắn kết chuỗi giá trị/i, "Value-chain embeddedness", "Gắn kết chuỗi giá trị",
      "How much production in other countries rests on this country's supply: its world share times the value added abroad that depends on its industry (OECD input-output tables), weighted toward parts and materials.",
      "Mức độ sản xuất ở các nước khác dựa vào nguồn cung của nước này: thị phần thế giới nhân với giá trị gia tăng ở nước ngoài phụ thuộc vào ngành đó của nước này (bảng đầu vào–đầu ra của OECD), nghiêng về linh kiện và nguyên liệu."],
    scar: [/\bScarcity\b|\bscarce\b/i, /độ khan hiếm|khan hiếm/i, "Scarcity", "Độ khan hiếm",
      "Whether buyers could easily go elsewhere: the country's world share times the market's concentration (HHI).",
      "Người mua có dễ chuyển sang nơi khác không: thị phần thế giới của nước đó nhân với mức tập trung thị trường (HHI)."],
    cap: [/\b[Cc]apability\b/, /(?<![\p{L}])năng lực(?![\p{L}])/iu, "Capability", "Năng lực",
      "Whether a product is hard to make: its complexity, high when only countries that make many things export it.",
      "Sản phẩm có khó làm không: độ phức tạp của nó, cao khi chỉ những nước làm được nhiều thứ mới xuất khẩu được."],
    bec: [/end use|parts and materials|consumer goods|capital goods/i, /mục đích sử dụng|linh kiện và nguyên liệu|hàng tiêu dùng|tư liệu sản xuất/i, "End use (UN BEC)", "Mục đích sử dụng (BEC)",
      "What a product is used for: parts and materials that go into other goods, machines and equipment (capital goods), or goods households buy (consumer goods).",
      "Sản phẩm dùng để làm gì: linh kiện và nguyên liệu để làm hàng khác, máy móc và thiết bị (tư liệu sản xuất), hoặc hàng hộ gia đình mua (hàng tiêu dùng)."],
    reex: [/re-export(s|ed|ing)?( hubs?)?/i, /tái xuất/i, "Re-exports", "Tái xuất",
      "Goods that pass through a trading hub and are shipped on. Hubs such as the Netherlands, Belgium, Hong Kong and Singapore look like large exporters of goods made elsewhere.",
      "Hàng đi qua một trung tâm thương mại rồi được chuyển tiếp. Các trung tâm như Hà Lan, Bỉ, Hồng Kông và Singapore trông như nước xuất khẩu lớn của hàng làm ở nơi khác."],
    s301: [/Section 301|tariff lists?|listed products|products on the (tariff )?lists/i, /Section 301|Mục 301|danh sách thuế|sản phẩm trong danh sách/i, "Section 301 tariffs", "Thuế theo Section 301",
      "Extra US tariffs on goods from China, set in four lists between July 2018 and September 2019 under Section 301 of the US Trade Act of 1974. A product counts as listed if any of its US tariff lines is on a list.",
      "Các mức thuế bổ sung của Mỹ với hàng từ Trung Quốc, áp theo bốn danh sách từ tháng 7/2018 đến tháng 9/2019 theo Mục 301 Luật Thương mại năm 1974 của Mỹ. Một sản phẩm được tính là trong danh sách nếu có ít nhất một dòng thuế của nó bị đánh thuế."],
    pct: [/\bpercentile\b/i, /phân vị(?![\p{L}])/iu, "Percentile", "Phân vị",
      "A rank from 0 to 100 among all positions of the same year: 90 means stronger than nine in ten.",
      "Thứ hạng từ 0 đến 100 giữa mọi vị thế cùng năm: 90 nghĩa là mạnh hơn chín trên mười vị thế."],
    z: [/z-scores?/i, /điểm z/i, "z-score", "Điểm z",
      "How far a value sits from the average of all positions, in standard deviations: 0 is average, 1 is one standard deviation above.",
      "Khoảng cách của một giá trị so với trung bình của mọi vị thế, tính bằng độ lệch chuẩn: 0 là trung bình, 1 là cao hơn một độ lệch chuẩn."],
    pp: [/percentage points?/i, /điểm phần trăm/i, "Percentage points", "Điểm phần trăm",
      "The difference between two percentages: a share going from 2% to 5% rises by 3 percentage points.",
      "Hiệu số giữa hai tỷ lệ phần trăm: thị phần đi từ 2% lên 5% là tăng 3 điểm phần trăm."],
    log: [/log scale|\(log\)/i, /thang logarit|\(logarit\)/i, "Log scale", "Thang logarit",
      "An axis where each equal step multiplies the value, for example 0.1, 1, 10, so small and large values fit on one chart.",
      "Trục mà mỗi bước bằng nhau là một lần nhân giá trị, ví dụ 0,1, 1, 10, để giá trị nhỏ và lớn cùng nằm vừa một hình."],
    pos: [/\bpositions?\b/i, /(?<![\p{L}])vị thế(?![\p{L}])/iu, "Position", "Vị thế",
      "One country in one product, with its exports, world share, RCA and SPP.",
      "Một nước ở một sản phẩm, cùng xuất khẩu, thị phần thế giới, RCA và SPP của nó."],
    fl: [/forward linkages?/i, /liên kết xuôi/i, "Forward linkage abroad", "Liên kết xuôi ra nước ngoài",
      "From the OECD inter-country input-output tables: the value added in other countries that depends on one dollar of output of an industry, through the chain of inputs.",
      "Từ bảng đầu vào–đầu ra liên quốc gia của OECD: giá trị gia tăng ở các nước khác phụ thuộc vào một đô la sản lượng của một ngành, qua chuỗi đầu vào."],
    mirror: [/mirror data/i, /số liệu đối xứng/i, "Mirror data", "Số liệu đối xứng",
      "Each flow is reported by the exporter and by the importer; the source reconciles the two, so countries that report little still appear.",
      "Mỗi dòng hàng được nước xuất và nước nhập cùng báo cáo; nguồn dữ liệu đối chiếu hai báo cáo, nên các nước ít báo cáo vẫn có mặt."],
    idx: [/= 100\b/, /= 100\b/, "Index", "Chỉ số",
      "Each line is divided by its value in the base year and multiplied by 100: 150 means half as much again as in the base year.",
      "Mỗi đường được chia cho giá trị năm gốc rồi nhân 100: 150 nghĩa là gấp rưỡi năm gốc."],
    // import side (Trade atlas 1.1)
    ishare: [/(world )?import share|share of world imports/i, /(?<![\p{L}])thị phần nhập khẩu( thế giới)?(?![\p{L}])/iu, "World import share", "Thị phần nhập khẩu thế giới",
      "A country's imports of a product divided by all countries' imports of it. World imports equal world exports, since every flow is one country's export and another's import.",
      "Nhập khẩu một sản phẩm của một nước chia cho tổng nhập khẩu sản phẩm đó của mọi nước. Tổng nhập khẩu thế giới bằng tổng xuất khẩu thế giới, vì mỗi dòng hàng là xuất khẩu của nước này và nhập khẩu của nước kia."],
    ircam: [/import RCA/i, /(?<![\p{L}])RCA nhập khẩu(?![\p{L}])/u, "Import RCA", "RCA nhập khẩu",
      "The product's share in the country's imports divided by its share in world imports. Above 1: the product weighs more in this country's purchases than in the world's.",
      "Tỷ trọng của sản phẩm trong nhập khẩu của nước đó chia cho tỷ trọng của nó trong nhập khẩu thế giới. Lớn hơn 1: sản phẩm chiếm phần lớn hơn trong lượng mua của nước này so với của thế giới."],
    dep: [/largest supplier'?s share|depend\w* on one supplier|rest on one supplier/i, /(?<![\p{L}])(tỷ trọng nhà cung cấp lớn nhất|phụ thuộc (một|nhà) (nhà )?cung cấp)(?![\p{L}])/iu, "Largest supplier's share", "Tỷ trọng nhà cung cấp lớn nhất",
      "Of all a country buys of a product, the part that comes from its largest single supplier country. Near 1: one supplier sells almost all of it.",
      "Trong toàn bộ lượng một nước mua của một sản phẩm, phần đến từ nước cung cấp lớn nhất. Gần 1: một nhà cung cấp bán gần như toàn bộ."],
    imp: [/\bImports\b|buyer's side/, /(?<![\p{L}])(Nhập khẩu|phía người mua)(?![\p{L}])/u, "Imports", "Nhập khẩu",
      "Purchases from abroad, here the same BACI flows seen from the buyer. BACI values are close to free-on-board prices; customs import statistics include freight and insurance (CIF) and run a few per cent higher.",
      "Hàng mua từ nước ngoài, ở đây là cùng các dòng hàng của BACI nhìn từ phía người mua. Giá trị BACI gần với giá FOB; thống kê nhập khẩu của hải quan tính cả cước và bảo hiểm (CIF) nên cao hơn vài phần trăm."],
    bal: [/trade balance|\bsurplus\b|\bdeficit\b/i, /(?<![\p{L}])(cán cân thương mại|thặng dư|thâm hụt)(?![\p{L}])/iu, "Trade balance", "Cán cân thương mại",
      "Exports minus imports in a year: a surplus when positive, a deficit when negative. It describes the two flows, not how good or bad they are.",
      "Xuất khẩu trừ nhập khẩu trong một năm: thặng dư khi dương, thâm hụt khi âm. Đây là mô tả hai dòng hàng, không phải đánh giá tốt hay xấu."],
    flow: [/(main|bilateral|largest) flows?/i, /(?<![\p{L}])dòng hàng( chính| song phương| lớn nhất)?(?![\p{L}])/iu, "Bilateral flow", "Dòng hàng song phương",
      "The value of one product shipped from one country to another in a year: an export of the first and an import of the second.",
      "Giá trị một sản phẩm chuyển từ một nước sang một nước khác trong một năm: là xuất khẩu của nước thứ nhất và nhập khẩu của nước thứ hai."],
    pr: [/\bPageRank\b/, /(?<![\p{L}])PageRank(?![\p{L}])/u, "PageRank", "PageRank",
      "A score of a country's place in the trade network: high for a buyer whose suppliers are themselves large buyers. Computed on the country-to-country flows, with each flow weighted by its value.",
      "Điểm vị trí của một nước trong mạng lưới thương mại: cao với nước mua có các nhà cung cấp cũng là những nước mua lớn. Tính trên các dòng hàng giữa từng cặp nước, mỗi dòng có trọng số theo giá trị."],
    btw: [/\bbetweenness\b/i, /(?<![\p{L}])(độ trung gian|betweenness)(?![\p{L}])/iu, "Betweenness", "Độ trung gian (betweenness)",
      "How often a country lies on the shortest paths between other countries in the network of large flows, where a larger flow counts as a shorter step.",
      "Mức độ thường xuyên một nước nằm trên đường ngắn nhất giữa các nước khác trong mạng các dòng hàng lớn, trong đó dòng hàng càng lớn thì bước đi càng ngắn."]
  };
  var KEYS = Object.keys(D);
  var SKIP = "script,style,svg,canvas,button,a,input,select,option,textarea,label,summary,.tt,.tt-pop,.at-tip,.at-gloss,.maplibregl-map,.cp-sky-map,[data-noterm],.toc,.atoc";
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
    var f = document.getElementById("ta-primer-fold");
    if (f && (location.hash === "#ta-primer" || location.hash === "#ta-primer-fold")) f.open = true;
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href="#ta-primer"]');
    if (a) { var f = document.getElementById("ta-primer-fold"); if (f) f.open = true; }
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
