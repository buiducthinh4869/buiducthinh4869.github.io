/* E-commerce atlas, chapter "Tiki and Lazada": text of the 3D hero (EN and VI tables for EC.add), loaded before ecom_vn_hero.js.
   Every figure answers: a question (the head), how to read it (the sub line), axis titles (drawn on the stage), a legend (the key
   under the stage). Numbers come from ridges.json and meta.json only. Wording is descriptive: nothing here says what a discount does. */
(function () {
  "use strict";
  var E = window.EC;
  if (!E) return;
  E.add({
    st1: "Original prices", st2: "The drop", st3: "Depth", st4: "What sells", st5: "Explore",
    h1: "What sellers say the price was",
    s1: "How to read: each ridge is one search term; the higher it is, the more items sit at that price. Left to right is the original price in US$ (the struck-through price, or the selling price when there is none) on a log scale; front to back are the {n} search terms, from the cheapest Tiki median to the dearest. Drag to turn.",
    s1f: "How to read: each ridge is one search term; the higher it is, the more items sit at that price. Left to right is the original price in US$ (the struck-through price, or the selling price when there is none) on a log scale; front to back runs from the cheapest Tiki median to the dearest. Shown: {k} of the {n} search terms, every third one in that order. Drag to turn.",
    c_fx: "Lights", fx_on: "On", fx_off: "Off", k_light: "One light = one item, at its price (the climb is only an effect)", k_fly: "One light = one item, flying from its original to its selling price", k_lsold: "One light = one item; larger = more units sold",
    c_rows: "Search terms", rows_few: "Every third", rows_all: "All {n}", ax_rowsf: "every third of {n} search terms, cheapest Tiki median in front", ax_both: "Tiki solid · Lazada hollow",
    h2: "On Lazada {lz} of items sell below an original price; on Tiki, {tk}",
    s2: "How to read: each ridge slides from the original-price curve to the selling-price curve; the outline stays behind. The floor arrow runs from the median original price to the median selling price, with the drop in per cent (the typical search term drops {dl} on Lazada and {dt} on Tiki). Spreads within a search term mix different goods.",
    h3: "A discounted item is marked down by a median {lz} on Lazada and {tk} on Tiki",
    s3: "How to read: each ridge is cut into bands by how deep the discount is, 1 minus selling price over original price: none, under 10%, 10 to 25%, 25 to 50%, 50% or more. Heights add up to the selling-price curve.",
    h4: "In the typical search, {lz} of Lazada units and {tk} of Tiki units sold below the term's median price",
    s4: "How to read: the stronger-coloured ridge counts each item by the units it has sold, over the paler ridge of all items; the tick is the term's median selling price. Sales are cumulative and Lazada's counts are rounded (for example 1.1K); a few best sellers often carry most units. This describes what sold at which price, not what would sell at another.",
    h5: "Choose a platform, a search term and a colour",
    s5: "How to read: hover a ridge for its numbers; click one for a link to that term's seller insights. Colour by search term, discount depth or, on Tiki only, seller type or origin.",
    big_items: "{n} items", big_disc: "{lz} vs {tk}", big_depth: "{lz} vs {tk}", big_ub: "{lz} vs {tk}", big_shown: "{n}",
    items_all: "items", lz_vs_tk: "Lazada vs Tiki",
    c_plat: "Platform", both: "Both", c_term: "Search term", c_col: "Colour by", all_terms: "All search terms",
    cb_term: "Search term", cb_band: "Discount depth", cb_kind: "Seller type (Tiki)", cb_org: "Origin (Tiki)",
    k_orig: "Original price", k_sell: "Selling price", k_ghost: "Original-price outline", k_arrow: "Median original → median selling price",
    k_solid: "Tiki: solid", k_dash: "Lazada: hollow, dashed edge, behind", k_one_t: "Tiki", k_one_l: "Lazada",
    k_all: "All items", k_w: "Weighted by units sold", k_med: "Term median selling price", k_term: "One hue per search term",
    k_note_l: "Lazada's seller type and origin are not in the data", k_none: "No discount", k_tl: "T −N%, L −N%: the drop on Tiki, on Lazada",
    kd0: "Other seller", kd1: "Official store", kd2: "Trusted store", o0: "Vietnam", o1: "China", o2: "South Korea", o3: "Japan", o4: "Other country", o5: "Not shown",
    zin: "Zoom in", zout: "Zoom out", reset: "Reset view", sel_link: "Seller insights for {t} ↓", sel_clear: "Show all terms", sel_hint: "Click a ridge for a link to its seller insights.",
    nogl: "The browser did not give this view WebGL 2 just now. Try again or reload the page. Below, the same figure as a still picture.",
    lost: "The graphics card paused this view. It comes back by itself, or reload the page.", drop_none: "no gap", n_terms: "{n} search terms",
    ax_usd: "price in US$, log scale; lower row: the same prices in dong →", ax_vnd: "same prices in dong", ax_usd_s: "rows: search terms; price in US$, log scale →", ax_rows: "search terms, cheapest Tiki median in front", fig_alt: "Price ridges of {n} search terms on Tiki and Lazada"
  }, {
    st1: "Giá gốc", st2: "Giá giảm", st3: "Mức giảm", st4: "Bán chạy", st5: "Khám phá",
    h1: "Người bán nói giá gốc là bao nhiêu",
    s1: "Cách đọc: mỗi dải là một từ khóa; càng cao thì càng nhiều sản phẩm ở mức giá đó. Từ trái sang phải là giá gốc bằng US$ (giá bị gạch ngang, hoặc giá bán nếu không có) trên thang log; từ trước ra sau là {n} từ khóa, từ giá trung vị Tiki rẻ nhất đến đắt nhất. Kéo để xoay.",
    s1f: "Cách đọc: mỗi dải là một từ khóa; càng cao thì càng nhiều sản phẩm ở mức giá đó. Từ trái sang phải là giá gốc bằng US$ (giá bị gạch ngang, hoặc giá bán nếu không có) trên thang log; từ trước ra sau là từ giá trung vị Tiki rẻ nhất đến đắt nhất. Đang hiện {k} trong {n} từ khóa, cứ ba từ khóa theo thứ tự đó lấy một. Kéo để xoay.",
    c_fx: "Đốm sáng", fx_on: "Bật", fx_off: "Tắt", k_light: "Mỗi đốm sáng là một sản phẩm, đặt đúng mức giá (bay lên chỉ là hiệu ứng)", k_fly: "Mỗi đốm sáng là một sản phẩm, bay từ giá gốc sang giá bán", k_lsold: "Mỗi đốm sáng là một sản phẩm; càng to thì bán càng nhiều",
    c_rows: "Từ khóa", rows_few: "Rút gọn", rows_all: "Cả {n}", ax_rowsf: "cứ ba trong {n} từ khóa lấy một, giá trung vị Tiki thấp nhất ở phía trước", ax_both: "Tiki tô đặc · Lazada rỗng",
    h2: "Trên Lazada {lz} sản phẩm bán dưới giá gốc; trên Tiki là {tk}",
    s2: "Cách đọc: mỗi dải trượt từ đường cong giá gốc xuống đường cong giá bán; đường viền cũ vẫn ở phía sau. Mũi tên trên sàn đi từ giá gốc trung vị đến giá bán trung vị, kèm mức giảm theo phần trăm (từ khóa điển hình giảm {dl} trên Lazada và {dt} trên Tiki). Độ phân tán trong một từ khóa trộn nhiều loại hàng.",
    h3: "Sản phẩm được giảm giá có mức giảm trung vị {lz} trên Lazada và {tk} trên Tiki",
    s3: "Cách đọc: mỗi dải được chia thành các lớp theo mức giảm giá, bằng 1 trừ giá bán chia giá gốc: không giảm, dưới 10%, 10 đến 25%, 25 đến 50%, từ 50% trở lên. Chiều cao cộng lại bằng đường cong giá bán.",
    h4: "Ở một từ khóa điển hình, {lz} số lượng bán trên Lazada và {tk} trên Tiki là ở giá dưới trung vị của từ khóa",
    s4: "Cách đọc: dải màu rõ hơn tính mỗi sản phẩm theo số lượng đã bán, đặt trên dải mờ hơn của mọi sản phẩm; vạch đứng là giá bán trung vị của từ khóa. Số đã bán là tích lũy và số của Lazada được làm tròn (ví dụ 1,1K); vài sản phẩm bán chạy thường chiếm phần lớn số lượng. Hình mô tả cái gì đã bán ở mức giá nào, không phải cái gì sẽ bán ở mức giá khác.",
    h5: "Chọn nền tảng, từ khóa và màu",
    s5: "Cách đọc: rê chuột lên một dải để xem số liệu; bấm vào một dải để có liên kết tới góc nhìn người bán của từ khóa đó. Tô màu theo từ khóa, mức giảm giá hoặc, chỉ trên Tiki, loại gian hàng hay xuất xứ.",
    big_items: "{n} sản phẩm", items_all: "sản phẩm", lz_vs_tk: "Lazada so với Tiki",
    big_disc: "{lz} so với {tk}", big_depth: "{lz} so với {tk}", big_ub: "{lz} so với {tk}",
    c_plat: "Nền tảng", both: "Cả hai", c_term: "Từ khóa", c_col: "Tô màu theo", all_terms: "Mọi từ khóa",
    cb_term: "Từ khóa", cb_band: "Mức giảm giá", cb_kind: "Loại gian hàng (Tiki)", cb_org: "Xuất xứ (Tiki)",
    k_orig: "Giá gốc", k_sell: "Giá bán", k_ghost: "Đường viền giá gốc", k_arrow: "Giá gốc trung vị → giá bán trung vị",
    k_solid: "Tiki: tô đặc", k_dash: "Lazada: rỗng, viền đứt, ở sau", k_one_t: "Tiki", k_one_l: "Lazada",
    k_all: "Mọi sản phẩm", k_w: "Tính theo số lượng đã bán", k_med: "Giá bán trung vị của từ khóa", k_term: "Mỗi từ khóa một màu",
    k_note_l: "Dữ liệu không có loại gian hàng và xuất xứ của Lazada", k_none: "Không giảm giá", k_tl: "T −N%, L −N%: mức giảm trên Tiki, trên Lazada",
    kd0: "Người bán khác", kd1: "Gian hàng chính hãng", kd2: "Gian hàng tin cậy", o0: "Việt Nam", o1: "Trung Quốc", o2: "Hàn Quốc", o3: "Nhật Bản", o4: "Nước khác", o5: "Không hiển thị",
    zin: "Phóng to", zout: "Thu nhỏ", reset: "Đặt lại góc nhìn", sel_link: "Góc nhìn người bán cho {t} ↓", sel_clear: "Hiện mọi từ khóa", sel_hint: "Bấm vào một dải để có liên kết tới góc nhìn người bán của nó.",
    nogl: "Trình duyệt chưa cấp WebGL 2 cho hình này. Hãy thử lại hoặc tải lại trang. Bên dưới là cùng hình đó dưới dạng ảnh tĩnh.",
    lost: "Card đồ họa tạm dừng hình này. Hình sẽ tự trở lại, hoặc hãy tải lại trang.", drop_none: "không chênh", n_terms: "{n} từ khóa",
    ax_usd: "giá bằng US$, thang log; hàng dưới: cùng mức giá bằng đồng →", ax_vnd: "cùng mức giá bằng đồng", ax_usd_s: "hàng: từ khóa; giá bằng US$, thang log →", ax_rows: "từ khóa, giá trung vị Tiki thấp nhất ở phía trước", fig_alt: "Các dải giá của {n} từ khóa trên Tiki và Lazada"
  });
})();
