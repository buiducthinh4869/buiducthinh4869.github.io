/* E-commerce atlas v2.0: old links to the Etsy page (ecommerce.html#c=..., rk=, top=, tab=, term=, t=, step=, v=, th=)
   now go to ecommerce-etsy.html with the same hash. Loaded first in the head of ecommerce.html (no defer). */
(function () {
  var h = location.hash;
  if (h && /(^#|&)(c|rk|top|tab|term|t|step|v|th)=/.test(h) && !/(^#|&)(kw|ov)=/.test(h)) location.replace("ecommerce-etsy.html" + h);
})();
