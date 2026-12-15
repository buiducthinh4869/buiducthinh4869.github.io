/* E-commerce atlas v2.0, Shopify chapter: page glue. Chapter navigation, tabs, the numbers inside the text (EC.facts over meta,
   seller.json and research.json) and the table of store statuses in About. */
(function () {
  "use strict";
  var E = window.EC, S = E && E.sh;
  if (!E || !S) return;
  E.add({
    sh_st_h: "Status of the web addresses tried", sh_st_c: "Hosts", sh_st_k_ok: "ok: working product list", sh_st_k_401: "product list needs a login (HTTP 401)",
    sh_st_k_404: "product list not found (HTTP 404)", sh_st_k_json: "product list not in the expected format", sh_st_k_nf: "store not found", sh_st_k_closed: "store closed",
    sh_st_k_err: "connection or server error", sh_st_k_other: "other"
  }, {
    sh_st_h: "Trạng thái của các địa chỉ web đã thử", sh_st_c: "Địa chỉ", sh_st_k_ok: "ok: có danh sách sản phẩm dùng được", sh_st_k_401: "danh sách sản phẩm yêu cầu đăng nhập (HTTP 401)",
    sh_st_k_404: "không tìm thấy danh sách sản phẩm (HTTP 404)", sh_st_k_json: "danh sách sản phẩm không đúng định dạng", sh_st_k_nf: "không tìm thấy cửa hàng", sh_st_k_closed: "cửa hàng đã đóng",
    sh_st_k_err: "lỗi kết nối hoặc máy chủ", sh_st_k_other: "khác"
  });
  function statusKey(k) {
    return k === "ok" ? "ok" : /401/.test(k) ? "401" : /404/.test(k) ? "404" : /JSON|json/.test(k) ? "json" : k === "not_found" ? "nf" : k === "closed" ? "closed" : /error/.test(k) ? "err" : "other";
  }
  var meta = null;
  function statusTable() {
    var host = document.getElementById("sh-status"); if (!host || !meta) return;
    host.textContent = ""; var acc = {}, order = [];
    Object.keys(meta.counts.status).forEach(function (k) { var c = statusKey(k); if (!(c in acc)) { acc[c] = 0; order.push(c); } acc[c] += meta.counts.status[k]; });
    var tb = S.el("table", "sh-tab"), hd = S.el("tr"); hd.appendChild(S.el("th", null, E.t("sh_st_h"))); hd.appendChild(S.el("th", "n", E.t("sh_st_c")));
    tb.appendChild(S.el("thead")).appendChild(hd); var bd = S.el("tbody"); tb.appendChild(bd);
    order.sort(function (a, b) { return acc[b] - acc[a]; }).forEach(function (c) { var tr = S.el("tr"); tr.appendChild(S.el("td", null, E.t("sh_st_k_" + c))); tr.appendChild(S.el("td", "n", E.int(acc[c]))); bd.appendChild(tr); });
    host.appendChild(tb);
  }
  E.navAll("shopify");
  E.tabs(document.getElementById("ec-tabs"));
  Promise.all([E.data("shopify", "meta.json"), E.data("shopify", "seller.json"), E.data("shopify", "research.json")]).then(function (a) {
    meta = a[0];
    var obj = {}, k; for (k in meta) obj[k] = meta[k];
    obj.seller = a[1]; obj.research = a[2]; obj.s1 = a[1].s1; obj.s2 = a[1].s2; obj.s3 = a[1].s3;
    E.facts(obj); statusTable(); E.onLang(function () { E.facts(obj); statusTable(); });
  }).catch(E.warn);
})();
