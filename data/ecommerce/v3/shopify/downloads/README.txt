Shopify chapter of the E-commerce atlas, version 3. Etsy data to 29 December 2026, Tiki daily panel to 30 December 2026; other tables are single readings (26 November to 14 December 2026).

figures.csv: one row per number shown in the version 3 figures (scatter plots and tables are left out).
Columns: figure, view (options chosen, joined by |), row, series, value, low and high (95% interval, where computed), n (units behind the number).
Shares are between 0 and 1. Times are in days, prices in US dollars unless the row says otherwise.

Figures:
- sh_gravity: Hand-picked lists name 62% of countries within 500 km, 6% of those 8,000-16,000 km away; like for like −3.4 points per doubling
  Dots: of all store and country pairs at that distance, the share where the store lists the country. Dashed line: the slope left after comparing the same store across countries and the same country across stores. The second button brings back every list.
  Shipping lists read 26 Nov to 14 Dec 2026, 211 foreign destinations, 100 store countries. The headline takes lists of 2 to 100 countries that are not a recurring default: 3,049 stores, average rate 9.9%, 95% interval of the slope −4.0 to −2.7 points. Choosing lists by their length is itself a selection, so this slope describes these stores, not all stores. Three recurring lists make up 28% of the stores without "rest of the world" and look like software defaults rather than a choice. Over all 15,869 lists, home-only stores included with zero foreign countries, the slope is −1.2 points, about 5% of an average rate of 23%. Among European stores alone the hand-picked slope is not clearly different from zero (−0.6 to 2.2). The 29% of stores that add "rest of the world" are left out. The nearest dots are mostly European stores; the line also holds shared border, language, colonial tie and EU membership fixed (US stores alone: destination GDP). Without the EU term the hand-picked slope is −4.8 points per doubling. A list is a setting, not parcels sent.
- sh_home_only: 34% of stores ship only at home: 61% in Japan, 17% in the Netherlands
  Bar: share of a country's stores whose shipping list is exactly their own country. The line is the share over all stores.
  22,212 stores with a list and at least one product, 26 Nov to 14 Dec 2026; the 14 largest store countries, each with 100 stores or more. Stores that name "rest of the world" (29%) count as shipping abroad. A crawled sample, not all Shopify.
- sh_list_length: Shipping lists are mostly very short or nearly complete: 44% name at most one country, 15% more than 200
  Each column is a group of list lengths; height is the share of all stores with a list.
  22,212 stores. Three lists that recur word for word in stores of many countries (237, 28, 41 countries long) make up 28% of the stores without "rest of the world": these look like defaults of the shop software rather than a choice.
- sh_gravity_coef: On hand-picked lists, shared EU membership goes with 21 points more chance of being listed; a doubling of distance, 3.4 less
  Each dot is the difference in the chance of being listed, in percentage points, with the other ties held fixed; the bar is the 95% interval. Right of zero = listed more often.
  Linear model with store and destination fixed effects, 3,049 stores with hand-picked lists (all lists: 15,869); intervals allow for errors shared within a store and within a destination. The row for the size of the economy comes from a model without destination fixed effects. CEPII GeoDist, World Bank GDP. Associations only: default lists in the shop software also name EU countries together.
- sh_fresh: 41% of stores created a product in the last 90 days: 18% of the smallest, 79% of the largest
  Bar: share of stores with at least one product created in the 90 days before the visit, by store size. The line is all stores.
  22,533 stores, read 26 Nov to 14 Dec 2026. The newest product is 164 days old in the median store. A store with many products has more chances to hold a new one, so part of the gap comes from counting. Quiet does not mean closed: old products may still sell.
- sh_vintage: 26% of listed products were created in 2026, but only 12% of stores have their oldest product from that year
  Stores are placed in the year their oldest product still on show was created; products in the year each one was created.
  21,322 stores and 1,958,163 products, read 26 Nov to 14 Dec 2026; stores at the collector's cap of 1,000 products are left out. Deleted products are not seen and a move to Shopify resets the date, so a store can be older than shown. No single day is the first day of more than 0.1% of stores, so dates copied from a theme are not a concern.
- sh_open: Older stores are open more often: 94% of the oldest fifth show their products, 79% of the newest
  Stores are ranked by when they signed up to Shopify and cut into five equal groups. Bar: share whose product list could be read.
  27,064 stores that still answered, 26 Nov to 14 Dec 2026. The others hide their product list, sit behind a password or use a custom front. A further 3.1% of the 29,634 addresses tried were closed or gone; their age is unknown, so this is not a survival rate. Years are read from the oldest products.
- sh_sales: 36% of EU stores have something on sale, 33% elsewhere; the median cut is 29% and 29%
  Dot: the value for stores based there; bar: 95% interval from resampling whole stores. The line is all stores.
  22,147 stores, 3,026,889 products with a real price, one visit between 26 Nov to 14 Dec 2026 (Black Friday was 27 Nov). On sale = a struck-through price above the selling price, as the store shows it; nobody checks that the higher price was ever charged. A few large catalogues weigh heavily in shares of products.

Descriptive statistics of public pages; no shop, seller, product or buyer can be identified. Non-commercial use.
The term 'Etsy' is a trademark of Etsy, Inc. This Application uses Etsy's API, but is not endorsed or certified by Etsy.
