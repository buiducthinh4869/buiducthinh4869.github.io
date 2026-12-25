Amazon chapter of the E-commerce atlas, version 3. Etsy data to 24 December 2026, Tiki daily panel to 25 December 2026; other tables are single readings (26 November to 14 December 2026).

figures.csv: one row per number shown in the version 3 figures (scatter plots and tables are left out).
Columns: figure, view (options chosen, joined by |), row, series, value, low and high (95% interval, where computed), n (units behind the number).
Shares are between 0 and 1. Times are in days, prices in US dollars unless the row says otherwise.

Figures:
- am_landed: For the typical item, shipping takes 45% of the total at the door in Vietnam; over all items added up, 38%
  Each bar is the total at the door, split into item price, shipping and import fee: the average of the shares of single items. The second bar adds up the money of all items first. Switch to US$ for the median amounts, or group the items by price.
  371 Amazon product pages that quoted delivery to Vietnam, read on 26 November and 14 December 2026. Two measures of shipping: averaged over items it is 45% of the total (median 45%) against 35% for the item (median 33%), and it exceeds the item price on 70% of the pages; with all money added up it is 38% against 41%, because dear items weigh more there. The import fee is Amazon's own deposit estimate; it is zero on 23% of the pages. The item price is the one inside Amazon's total, which on 21 pages is not the price printed on top. Medians in US$ do not add up to the median total. The items come from a sample of search results, not from all of Amazon.
- am_shipfee: Shipping to Vietnam starts near US$27 and rises by about US$13 per kilo; the median item costs US$25
  Each dot is one product page: weight across, shipping fee up. The line is fee = fixed part + rate × weight; it looks curved because the weight axis is a log scale.
  225 pages with a weight, read on 26 November and 14 December 2026. The weight is what the page states, usually for the bare item; the parcel weight Amazon bills is not shown. Robust line, 95% intervals: fixed part US$25.8 to US$29.0, per kilo US$9.7 to US$16.0. 72% of the fees lie within US$5 of the line.
- am_delivery: 86% of dated results promised Vietnam delivery within 12 days on 26 November; on 14 December the median was 22
  Each bar splits the results by the number of days from the day we looked to the latest promised delivery day. Switch to product pages to compare the two days.
  6,431 of 8,609 search results of 26 November 2026 gave a date, and 86% of those gave the very same one, 8 December. Product pages: 302 read on 26 November and 61 on 14 December, different items; of 57 items seen on both days (search, then page), 95% had a longer promise the second time. These are promises, not actual deliveries, and nearly all parcels ship from Amazon itself, so senders cannot be compared.
- am_rank: In clothing, 32% of items ranked in the top 10,000 show 500+ sales a month, against 2% below rank 30,000
  Each bar holds the items of one rank band and splits them by the "bought in past month" label on the page. The label is a minimum: 500+ means at least 500.
  185 clothing, shoes and jewellery pages with a rank (76 show a sales label), and 364 pages in all categories with at least 10; 26 November and 14 December 2026. No label can mean few sales or a label Amazon did not show. In clothing, a rank ten times better goes with roughly 2.6 to 3.4 times the sales, depending on how missing labels are treated.
- am_options: Same product, another colour: the dearest costs 36% more than the cheapest at the median of 117 products
  The dot is the median product, the thick bar the middle half, the thin line the middle 80%. Compare the dearest with the cheapest option, or two options taken at random.
  149 Amazon products with at least two priced options, 26 November and 14 December 2026; the options compared differ in one feature only. Amazon shows a price for just 1,207 of 27,285 options, and few in clothing. A "colour" can hide another pack or model. More options leave more room for a gap: two colours taken at random differ by 14% at the median.

Descriptive statistics of public pages; no shop, seller, product or buyer can be identified. Non-commercial use.
The term 'Etsy' is a trademark of Etsy, Inc. This Application uses Etsy's API, but is not endorsed or certified by Etsy.
