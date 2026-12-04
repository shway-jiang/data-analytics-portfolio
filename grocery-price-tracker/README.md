# Thunder Bay Grocery Price Tracker

**Status:** complete. 36 days of daily prices, Oct 29 to Dec 3, 2026.

A personal portfolio project on the cost of living in Thunder Bay, Ontario. The same 15-item grocery basket was priced every morning at five local grocery stores' websites, then the stores were compared with each other and over time.

## Key findings

1. **Walmart had the cheapest basket on every one of the 36 days.** The 15-item basket averaged $79.44 at Walmart, $88.36 at Superstore, $91.39 at No Frills, $96.90 at Metro and $103.68 at Safeway, about 30% more than Walmart.
2. **Prices change on Thursdays.** 66 of the 85 price changes (more than 2%) happened on a Thursday, the day the weekly flyers start. Walmart's prices barely moved: 2 changes and 1 sale in 36 days.
3. **Shopping around saves little.** Buying each item at whichever store was cheapest that day cost $74.68 on average, only about $5 (6%) less than buying everything at Walmart.
4. **Meat is where prices swing.** Sales cut chicken and beef prices by up to about half (Metro chicken: $20.92 to $10.76 per kg on Nov 19), then prices went back up.
5. **Staples cost about the same everywhere; produce and meat did not.** Milk, eggs and butter were within 6% across stores. Potatoes cost $0.87/kg at Walmart and $1.76/kg at Superstore, No Frills and Safeway.
6. **Safeway had the deepest sales but the highest regular prices.** Its sales averaged about 36% off, compared with about 22-23% at Superstore and Metro.

## Shopping tip: when other stores beat Walmart
Walmart is cheapest for the whole basket, but not for every item. Shoppers who buy a few things at a time can save by picking up certain items elsewhere, mostly when they're on sale. The table lists items that were at least 5% cheaper than Walmart on the same day.

| Item | Store | Days cheaper than Walmart | Average saving | Usually on sale? |
|---|---|---|---|---|
| Bread | Metro | 36 of 36 | 16% | No, cheaper at its regular price |
| Canned tomatoes | No Frills | 27 of 35 | 9% | Yes |
| Apples | Superstore | 20 of 35 | 20% | Mostly |
| Lean ground beef | Superstore | 18 of 35 | 20% | Mostly |
| Lean ground beef | Metro | 8 of 33 | 22% | Yes |
| Chicken breast | Metro | 7 of 36 | 15% | Yes |
| Chicken breast | Superstore | 7 of 35 | 15% | Not labelled as a sale |
| Butter | Safeway | 12 of 35 | 16% | Yes |
| Apples | Safeway | 8 of 35 | 24% | Yes |
| Carrots | Metro | 6 of 28 | 18% | Yes |

**In practice:** buy most of the basket at Walmart, and check the Thursday flyers for meat, apples and butter at the other stores. Metro's bread was cheaper every day.

How these basket totals compare, if every sale were caught (each item at its lowest price in the period, which can't all be bought on the same day): Superstore $76.02, Metro $76.78, Walmart $78.28, No Frills $86.86, Safeway $87.13. On their best real day, Superstore ($80.69) and Metro ($80.28) came close to Walmart's usual $79.47 but didn't beat it. Full table: [`analysis/cheaper_than_walmart.csv`](analysis/cheaper_than_walmart.csv).

![Average basket by store](charts/1_basket_by_store.png)

![Basket over time](charts/2_basket_over_time.png)

![Price changes by weekday](charts/3_price_changes_by_weekday.png)

![Meat price swings](charts/4_meat_price_swings.png)

![Gap to the cheapest store by item](charts/5_gap_to_cheapest_by_item.png)

## The stores
| Store | Location | Owner |
|---|---|---|
| Real Canadian Superstore | Carrick St | Loblaw |
| No Frills | Dawson Rd | Loblaw |
| Safeway | Dawson Rd | Sobeys |
| Metro | River St | Metro |
| Walmart | Thunder Bay | Walmart |

## The basket
2% milk 4 L, large eggs ×12, white bread, bananas, chicken breast, lean ground beef, white rice 2 kg, spaghetti 900 g, salted butter 454 g, cheddar 400 g, gala apples, potatoes, carrots, canned diced tomatoes 796 mL and smooth peanut butter 1 kg.

Each store tracks **one fixed product per item** for the whole period: the store's own brand where it sells one that fits the spec, otherwise the cheapest regular product. Organic, lactose-free and other specialty versions are excluded. The one exception is Safeway's bananas, which are organic because Safeway sells no regular bananas online.

## How the numbers are calculated
- **Unit price**: for fixed-size packs, the shelf price ÷ the pack size; for items sold by weight (bananas, chicken, beef), the per-kg price shown on the page.
- **Basket cost** = each item's unit price × a fixed quantity (for example 4 L of milk, 1 kg of chicken, 4.54 kg of potatoes), added up. Using unit prices means the stores are compared on the same amounts even when their pack sizes differ. A day counts only if all 15 items were read.
- **Price change** = a move of more than 2% in an item's unit price from one day to the next.
- **Gap to cheapest** = each store's median unit price for an item, compared with the lowest store's median.

The analysis script is [`analysis/make_charts.py`](analysis/make_charts.py); a summary table is in [`analysis/summary.csv`](analysis/summary.csv).

## How the data was collected
- **Oct 29 to Nov 3:** an AI agent opened each store's website in a web browser every morning and recorded the prices.
- **Nov 4 to Dec 3:** a small Chrome extension, built with AI coding help, opened the same saved product pages every morning at 7:45 a.m. and saved one CSV per day.
- Prices are what a regular shopper sees online that day. Points offers are not counted as prices.
- If a page didn't load or the store couldn't be confirmed, the row was marked `failed` rather than guessed.
- Full rules (stores, item specs, price columns, statuses): [`collection_instructions.md`](collection_instructions.md)
- Two rows on Oct 29 (Safeway bananas, Walmart carrots) were filled in with prices read on Oct 30, because those products were chosen a day late. They are marked `BACKFILLED` in the notes.

## Data quality
- 2,700 rows in total; 2,591 (96%) were read successfully.
- **109 rows failed:** 62 at Metro, whose website showed a robot check on 9 days; 45 on Nov 18, when the Superstore, No Frills and Safeway pages didn't show the store name, so those rows were rejected; and 2 single rows where the price wasn't found.
- **One reading was removed:** Safeway beef on Dec 3 showed $51.10/kg, which doesn't match its usual price.
- **The `price` column is not consistent for by-weight items** (bananas, chicken, beef): some rows hold the estimated pack price and others the per-kg price, so by-weight items are compared on their per-kg price.
- **Some saved unit prices don't match the shelf price** (41 rows, mostly Metro spaghetti from Nov 5 and Superstore apples). That's why fixed-size packs are compared on price ÷ pack size. Metro spaghetti's shelf price went from $2.49 to $3.00 on Nov 5 while its saved unit price went down, so one of the two readings is wrong; the shelf price is used.
- 119 rows were recorded while the website showed the item as out of stock; the price shown was kept.
- This is about one month of data, so it can't show monthly or seasonal patterns.

## Data
The full daily dataset (2,700 rows, one per store, item and day) will be added to [`data/`](data) after a final check. Columns: `date, store, owner, item_id, brand, product_name, size, price, regular_price, member_price, on_sale, unit_price, unit, status, notes, collected_by`.

## Limitations
- Each store's product is its own choice (often a store brand), so this compares typical baskets, not identical products.
- Online prices may differ from in-store shelf prices.
