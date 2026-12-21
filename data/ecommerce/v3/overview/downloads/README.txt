Overview chapter of the E-commerce atlas, version 3. Etsy data to 21 December 2026, Tiki daily panel to 21 December 2026; other tables are single readings (26 November to 14 December 2026).

figures.csv: one row per number shown in the version 3 figures (scatter plots and tables are left out).
Columns: figure, view (options chosen, joined by |), row, series, value, low and high (95% interval, where computed), n (units behind the number).
Shares are between 0 and 1. Times are in days, prices in US dollars unless the row says otherwise.

Figures:
- ov_wait: Tiki promises delivery in 3 days; Etsy sellers state 5 just to ship; Amazon quoted 12 to 22 to reach Vietnam
  One row per platform on the same axis of days. The dot is the median, the small columns show how listings are spread; the second button adds the range from the 10th to the 90th percentile.
  What platforms and sellers state, not measured deliveries, and the stretches differ, so this is not a race. Tiki: 6,157 items, daily readings 14 December to 21 December 2026, one address. Etsy: 73,232 listings on 21 December, upper end of handling time; the grey row is 6,962 listings of established shops that also state transit, not Etsy at large. Amazon: 6,431 search results on 26 November, most naming the same day; 61 product pages on 14 December said 22 days. Shopify is not drawn: its public store data hold no times.
- ov_steer: On Amazon, 22% of the first four results carry the Amazon's Choice badge, against 0.3% of all results
  Each group of bars is a part of the results list; a bar is the share of results in it that carry the mark. Whiskers are 95% intervals over search terms.
  8,609 Amazon results for 32 search terms, read from Vietnam on 26 November 2026; the first four places hold 128 results. Paid places are a lower bound: banners and carousels are not counted. Tiki's data have a high-price flag that would mark dear items, but in our daily panel it was set for only 4 of 6,857 items. Shopify has no shared search, so no platform ranks its stores.
- ov_rank: Etsy's top 100 results look much like its newest listings: no trait differs by more than 0.19 standard deviations
  Each dot is how far the average top-100 listing sits from the comparison group within the same search term, in standard deviations; zero means no difference. Lines are 95% intervals.
  3,239 top listings in 32 search terms, relevance order of 18 December against newest-first order of 19 December 2026. Both orders come from Etsy's API, not from a buyer's personalised page, and photos, titles and reviews of single listings are not compared here.
- ov_refprice: 80% of Lazada results show a struck-through price, against 38% on Etsy, 24% on Tiki and 12% in Shopify stores
  Bars show the share of items whose price stands below a higher reference price; the second button shows the median cut among them. Whiskers are 95% intervals.
  Search results of 26 November 2026, the eve of Black Friday, for Lazada (2,607), Tiki (2,637) and Amazon (6,037 priced results); Shopify is 3,026,889 products of 22,147 stores, 26 November to 14 December. Amazon's two references are different claims and are not added up. Etsy is 36,314 listings as a buyer in the United States saw them on 21 December, in the days before Christmas, so the dates differ from the rest.
- ov_refcheck: New Tiki discounts strike through the last price charged in 46 of 51 cases; over a longer window, in 25 of 33
  Items that go from no discount to a discount: the bar splits them by whether the struck-through price equals, exceeds or undercuts the price charged before.
  Only Tiki is read daily with both prices, so only Tiki can be checked. This covers discounts that started while we were watching; 82% of the 1,713 panel items with a struck-through price were discounted at every reading, and for them the higher price may or may not ever have been charged. The counts are small, one seller makes 17 of the 51, and many are restarts of an earlier discount.
- ov_lorenz: Among 34,873 Etsy shops, the top 1% made 38% of sales; on Tiki the top 1% of items hold 91%
  Line up shops or items from the smallest to the largest seller; the line shows the share of all sales made up to that point. The dashed line is a world where everyone sells the same.
  Units differ, so do not rank the platforms: single items on Tiki (17,301) and Lazada (5,015), whole shops on Etsy (34,873), and products listed, not sales, in Shopify stores (22,558). Sold counts are running totals since listing or opening; items with no count are taken as zero. The shops come from search results, not all of Etsy. On Tiki the share of the top 1% has a 95% interval of 54% to 92%, and is 83% among items with a sale. Amazon is left out: its sales labels are wide steps with no ceiling.
- ov_top: Everywhere the top tenth holds at least 81% of the total, against 10% if all were equal
  Two bars per platform: the share of the total held by the largest 1% and by the largest 10%. Whiskers, where computed, are 95% intervals.
  Units differ, so do not rank the platforms: single items on Tiki (17,301) and Lazada (5,015), whole shops on Etsy (34,873), and products listed, not sales, in Shopify stores (22,558). Sold counts are running totals since listing or opening; items with no count are taken as zero. The shops come from search results, not all of Etsy. On Tiki the share of the top 1% has a 95% interval of 54% to 92%, and is 83% among items with a sale. Amazon is left out: its sales labels are wide steps with no ceiling.

Descriptive statistics of public pages; no shop, seller, product or buyer can be identified. Non-commercial use.
The term 'Etsy' is a trademark of Etsy, Inc. This Application uses Etsy's API, but is not endorsed or certified by Etsy.
