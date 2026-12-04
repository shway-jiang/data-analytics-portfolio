# Collection rules

These are the rules used to collect the Thunder Bay prices from Oct 29 to Dec 3, 2026. They're written down so the method is transparent and repeatable.

## Two phases
1. **Oct 29 to Nov 3: AI browser agent.** One scheduled run per store each morning (Superstore 6:01, No Frills 6:21, Safeway 6:41, Metro 7:01, Walmart 7:21 a.m.), working in a normal Chrome browser. It searched each store's website on the first day, locked in one product per item, and saved each product's page link.
2. **Nov 4 to Dec 3: Chrome extension.** A small extension, built with AI coding help, opened those saved product pages every morning at 7:45 a.m. and saved one CSV per day, with the same columns and rules.

## Stores
| store id | Store | Location check (must be shown on the page) |
|---|---|---|
| superstore | Real Canadian Superstore | Carrick St |
| nofrills | No Frills | Tetiana & Roman's No Frills, Thunder Bay |
| safeway | Safeway | Safeway Dawson Road |
| metro | Metro | Metro River Street |
| walmart | Walmart | Thunder Bay store |

If the page didn't show the expected store, the rows were marked `failed`.

## Choosing the product (first day only)
- **One fixed product per item at each store** for the whole period: the same brand, product, variant and size every day, on sale or not. Never substituted.
- **Store brand first** (No Name, Compliments, Selection, Great Value) in the version that meets the item spec; if there isn't one, the cheapest regular product by unit price.
- **Regular products only:** no organic, lactose-free, free-range, omega-3, reduced-sodium or other specialty versions. Exception: Safeway's bananas are organic, because Safeway sells no regular bananas online.

## Item specs
| item_id | Spec |
|---|---|
| milk | 2% cow's milk, 4 L |
| eggs | Large white eggs, 12 |
| bread | White sliced sandwich bread, 570-675 g |
| bananas | Regular bananas, compared per kg |
| chicken | Fresh boneless skinless chicken breast, compared per kg |
| beef | Fresh lean ground beef, compared per kg |
| rice | Long grain white rice, 1.8-2 kg |
| pasta | Dry spaghetti, 900 g |
| butter | Salted butter, 454 g |
| cheese | Cheddar block, 400 g |
| apples | Gala apples, bag (1.36-2.27 kg depending on the store) |
| potatoes | White, russet or yellow potatoes, 10 lb (4.54 kg) bag |
| carrots | Whole carrots, bag (0.9-1.36 kg depending on the store) |
| tomatoes | Canned diced tomatoes, 796 mL |
| peanutbutter | Smooth peanut butter, 1 kg |

## Prices
- `price`: what a regular shopper pays today (the public sale price if there is one).
- `regular_price`: the normal shelf price (the "was" price during a sale).
- `member_price`: a members-only price, if shown. Points offers are not prices; they go in `notes`.
- `on_sale`: TRUE if a sale label or a higher "was" price is shown.
- `unit_price` and `unit`: per kg for solids, per L for liquids, per egg for eggs.
- Only search results and product pages were used, never flyers or next-week previews.
- **By-weight items:** from Nov 3, No Frills and Walmart rows record the per-kg price in `price` (Walmart's per-100 g price × 10). Earlier rows, and some other stores, hold the estimated pack price instead, so the analysis compares by-weight items on their per-kg price.

## Status
- `ok`: the price was read from the page.
- `not_found`: the product wasn't on the page.
- `failed`: the page didn't load, showed a robot check, or didn't show the right store. Prices are left empty; nothing is guessed.
