Etsy chapter of the E-commerce atlas, version 3. Etsy data to 21 December 2026, Tiki daily panel to 21 December 2026; other tables are single readings (26 November to 14 December 2026).

figures.csv: one row per number shown in the version 3 figures (scatter plots and tables are left out).
Columns: figure, view (options chosen, joined by |), row, series, value, low and high (95% interval, where computed), n (units behind the number).
Shares are between 0 and 1. Times are in days, prices in US dollars unless the row says otherwise.

Figures:
- et_door: Shops selling 20+ items a day state 3 days to dispatch; shops with no sale state 5
  Each row is a group of listings: the thick mark is the median, the band holds the middle half, the thin line runs from the 10th to the 90th percentile.
  54,363 physical listings of 18,657 shops on 21 December 2026; sales are items the whole shop sold per day since 14 December, for shops seen over at least 3 days. Among listings of the same category, country and kind, those of the busiest shops are 26 points more likely to state 3 days or less (95% interval 19 to 34). The median is 5 days in every group below 20 items a day; only the busiest 543 shops differ. Days as Etsy records them; what sellers state, not measured delivery. The sample comes from search results, not all of Etsy.
- et_door_country: 9% of listings from Vietnam state dispatch within 3 days, against 43% from all other countries
  Each bar is all listings of one seller country, split by the number of days stated.
  Physical listings on 21 December 2026: 606 from 219 shops in Vietnam (95% interval 4% to 15%), 70,167 from 29,581 shops elsewhere; listings without a country are left out. The gap holds among made-to-order goods (4% against 27%). Days as Etsy records them.
- et_door_round: 57% of listings state one of three numbers: 2, 3 or 5 days
  Each column is the share of listings that state that number of days as the upper end of their handling time.
  73,232 physical listings of 30,655 shops on 21 December 2026. Benchmark: 20% state 5 days and 10% state 7, but only 5% state 6, so answers gather at familiar numbers. That is why this page compares bands of days.
- et_door_gap: Within the same goods, 3-day promises are 27 points rarer in Vietnam than elsewhere (Indonesia 36, Thailand 35)
  Each dot is the gap in the share of listings stating 3 days or less; left of zero means fewer fast promises. Lines are 95% intervals.
  70,408 listings on 21 December 2026; other countries exclude these three. The adjusted gap compares listings of the same Etsy category that are alike in being made to order and personalisable; intervals allow for listings of one shop moving together. Vietnam against Indonesia and Thailand together: −2.4 points, interval −12.0 to 7.3, so no clear difference.
- et_door_weighted: Where the sales are, the typical promise is 3 days, against 5 for the typical listing
  Two dots per seller country: the median over listings, and the median when each listing counts in proportion to its shop's sales. Lines are 95% intervals.
  54,363 listings, 21 December 2026. A shop's items per day are split evenly over its listings in the panel, because Etsy does not show sales by listing. Part of the gap is the mix of goods: among made-to-order listings the two medians are 5 and 5 days. In Vietnam ten shops hold 54% of the weight.
- et_door_transit: Among established shops that state it, transit to the US takes up to 5 working days from the US, 12 from the UK
  One row per seller country, one estimate per shop: the upper end of the transit time written in its shipping policy.
  Subgroup only: 2,345 established shops that state an estimate to the United States or North America, 21 December 2026. Just 7% of all shops state any estimate and they are older and larger, so do not read this as all of Etsy. One week counts as five working days. Countries with fewer than 30 such shops are not shown; Vietnam has 11.
- et_door_transit_who: Shops that state transit times are not typical: 3,828 items sold against 374
  Compare the two columns: the first is the subgroup used for transit times, the second is every other shop.
  34,873 shops on 21 December 2026. The estimates sit in an older Etsy policy form that new shops rarely have.
- et_rank_traits: Little separates Etsy's top results from its newest listings: at most 0.19 standard deviations on any trait
  Each dot compares the top results with another set of listings for the same search term; right of zero means the top results have more of that trait. Around 0.2 is small, 0.5 medium, 0.8 large.
  Top 100 positions per term in Etsy's relevance order (18 December 2026) against listings from its newest-first order (19 December 2026); traits and prices as of 21 December 2026. 3,239 top listings, 18,663 in comparison, 32 terms. Shop sales are 0.12 SD higher than behind lower-placed results. Both orders come from Etsy's API, not from a buyer's personalised page. Newest-first includes renewed listings, so it is not a random draw.
- et_rank_levels: Typical shop sales: 988 items behind top results, 1,001 behind the newest listings, 715 lower down
  Read across a row to compare the groups of listings.
  Top 100 positions per term in Etsy's relevance order (18 December 2026) against listings from its newest-first order (19 December 2026); traits and prices as of 21 December 2026. Pooled over terms, n = 3,239, 18,663, 16,341, 405 and 4,449 listings; the previous figure compares within terms.
- et_demand: Shops in the under US$10 band sell 5.0 items a day on average; those at US$100 or more, 1.2
  Choose a measure and a way to group. Each bar is a daily average; lines are 95% intervals.
  36,458 listings and 15,574 shops of the 14 December search sample, followed to 21 December 2026. A shop sits in the band of its median listing here; its sales cover everything it sells. Falls in the counters count as zero and the top 1% is capped, because a few counters jump by thousands. By handling time the averages are 3.5 items at 3 days or less and 2.8 at 14 days or more.
- et_track: Tracked daily: 1.9% of cohort shops were on vacation on 21 December, up from 0.3% on 15 December
  Choose a measure. The same listings and shops are followed every day; thin bands are 95% intervals.
  A fixed cohort: 36,770 listings and their 15,805 shops, in the panel on both 15 and 20 December 2026, followed to 21 December 2026. This is a tracker, not a finding about the season: it will be read after January. Shops enter through search, where few are on vacation, so some rise would show at any time of year. Sales are divided by the real time between snapshots; listings are not shown for days without a snapshot the day before.

Descriptive statistics of public pages; no shop, seller, product or buyer can be identified. Non-commercial use.
The term 'Etsy' is a trademark of Etsy, Inc. This Application uses Etsy's API, but is not endorsed or certified by Etsy.
