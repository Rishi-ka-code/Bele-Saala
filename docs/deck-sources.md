# Pitch deck sources

Every outside figure in `BELE-SAALA-pitch.pptx`, with where it came from. All links were checked on 11 Dec 2026 and loaded (HTTP 200) with the figure on the page. Ramesh's numbers come from our own engines (`docs/PROJECT_GUIDE.md`, section 5), not from these sources.

The deck has **12 slides** since 12 Dec 2026: slide 10, **Real data, honest numbers** (yield model and market prices), was added after Feasibility, so Impact is now slide 11 and Roadmap slide 12. In the 7-minute pitch only slides 1, 2, 10 and 12 are shown; the rest are for reading and Q&A. The live address on the slides is now `https://khaosplus.xyz` (backup `https://16-178-148-109.sslip.io`).

| Slide | Figure used | Title | Publisher | Year | URL |
|---|---|---|---|---|---|
| 2 | **50.2%** of agricultural households indebted; average outstanding loan **Rs. 74,121** per agricultural household | NSS Report No. 587: Situation Assessment of Agricultural Households and Land and Livestock Holdings of Households in Rural India, 2019 (January–December 2019) | PIB Delhi, Ministry of Statistics & Programme Implementation (NSO) | Posted 10 Sep 2021 (survey 2019) | https://pib.gov.in/PressReleasePage.aspx?PRID=1753856 |
| 2 | **19.1%** of rural cultivator households owe non-institutional (informal) lenders = **10.3%** indebted to non-institutional agencies only + **8.8%** indebted to both institutional and non-institutional agencies. The release gives the 10.3% and 8.8%; the 19.1% is our sum. | All India Debt & Investment Survey, NSS 77th round (January–December 2019) | PIB Delhi, Ministry of Statistics & Programme Implementation (NSO) | Posted 10 Sep 2021 (indebtedness as on 30.06.2018) | https://pib.gov.in/PressReleasePage.aspx?PRID=1753935 |
| 2 | Karnataka: **2,971** suicides by people in the farm sector (farmers/cultivators plus agricultural labourers) in 2024, the second-highest in India. India: 10,546 (notes only). | Farm suicides dipped marginally in 2024, but continue at rate of one every hour in India: NCRB (reporting NCRB *Accidental Deaths & Suicides in India 2024*) | Down To Earth (Kiran Pandey) | 7 May 2026 | https://www.downtoearth.org.in/agriculture/farm-suicides-dipped-marginally-in-2024-but-continue-at-rate-of-one-every-hour-in-india-ncrb |
| 2 | Karnataka's interest-free short-term farm loan limit raised from Rs 3 lakh to **Rs 5 lakh** (Budget 2023-24, through cooperatives) | Karnataka budget: CM Bommai raises loan term limits, agricultural subsidies | The News Minute (PTI) | 17 Feb 2023 | https://www.thenewsminute.com/karnataka/karnataka-budget-cm-bommai-raises-loan-term-limits-agricultural-subsidies-173377 |
| 11 | **₹30,000 crore** of zero-interest farm loans for **38 lakh farmers** (Karnataka Budget 2026) | Karnataka Budget 2026: Big Relief for Farmers! 38 Lakh to Get Zero-Interest Loans | Asianet Newsable | 7 Mar 2026 | https://newsable.asianetnews.com/karnataka-news/karnataka-budget-2026-boosts-farming-with-zero-interest-loans-articleshow-zgpyiv3 |
| 9 | Live dashboard (our own system) | BELE-SAALA dashboard | Team Khaos | 2026 | https://khaosplus.xyz/dashboard |
| 10 | Yield-model metrics (our own system) | BELE-SAALA district yield model card | Team Khaos | 2026 | https://khaosplus.xyz/model |

## Slide 6, Buy together, and slide 10: market prices (real listings, not quotes)

Prices come from `belesaala/data/catalog.py`: **real retail (alone) vs bulk B2B (together) listings seen on 11 Dec 2026**. The full URL of every listing is in `vvce_hackathon/data/pool_prices.csv`. They are listings, not negotiated quotes: B2B listings often don't say whether GST and freight are included, so the real saving can be a little smaller. An FPO replaces them with its own agreed wholesaler quotes.

| Item | Alone → together | Minimum | Source (seen 11 Dec 2026) |
|---|---|---|---|
| Combine harvester hire, per acre | ₹2,500 → ₹2,000 | 20 acres | Mandya district-fixed hire rates 2024-25: ₹2,500/hr chain-type, ₹2,000/hr crawler, about 1 hour per acre |
| Certified paddy seed, kg | ₹61 → ₹40 | 200 kg | Retail: National Seeds Corp packs, ₹57-63/kg. Bulk: IndiaMART / TradeIndia seed traders, ₹35-45/kg |
| Hybrid maize seed DKC-9144, kg | ₹460 → ₹407 | 20 kg | Retail: KisanShop, AgriBegri 4 kg packs, ₹460-525/kg. Bulk: AgriBegri 5 × 4 kg |
| Zinc sulphate 33%, kg | ₹159 → ₹105 | 250 kg | Retail: KisanShop, Kemfree, ₹137-213/kg. Bulk: median of 3 IndiaMART agri-grade listings |
| Battery sprayer 16 L | ₹2,749 → ₹1,670 | 20 | Retail: Moglix, ₹2,721-3,049 incl. GST. Bulk: median of 6 IndiaMART listings |
| Tarpaulin 24 × 18 ft | ₹2,159 → ₹1,605 | 10 | Retail: BigHaat. Bulk: IndiaMART per-kg / per-sq-ft rates |
| Ragi seed GPU-28, kg (not on the slides) | ₹90 → ₹70 | 100 kg | **Demo price**: no reliable certified GPU-28 price online |

**Slide 6 figures (computed by our engines):**

| Figure on the slide | Value | Where it comes from |
|---|---|---|
| Group rate starts at | 20 acres | `catalog.py`, `ITEMS["harvester"]["moq"]` |
| Already in the pool before Ramesh | 18.5 acres, 9 farmers | Demo seed ("joined through the FPO's paper register"), `DEMO_POOL_SEED` |
| Ramesh's share | 1.5 acres (his paddy plot) | `belesaala/data/demo.py` crop plan |
| Ramesh saves | ₹750 (= 1.5 × ₹500) | `engines/pools.py`, `personal()` |
| Ramesh pays the hiring centre at delivery | ₹3,000 (= 1.5 × ₹2,000) | `engines/pools.py`, `place_order()` |
| Tarpaulin pool (demo) | 6 of 10 | `DEMO_POOL_SEED` |

**Money flow (say it exactly like this):** nobody pays in advance. When the pool reaches the minimum order, the order goes straight to the wholesaler, who delivers to each farmer and collects at delivery (cash or UPI), marking each farmer on a private delivery sheet. BELE-SAALA never holds or moves money: no deposit, no escrow.

**Not pooled on purpose:** urea, DAP and MOP. Their retail price (MRP) is fixed by the government, so buying together would not lower it.

## Slide 10: the district yield model (our own work, on public data)

| Figure | Value | Source |
|---|---|---|
| Error on the real test (train 1998-2009, predict 2021-22 and 2022-23), MAPE all crops | District 3-year average **19.1%** (shipped) · gradient boosting **23.0%** · long-run mean + trend **27.9%** | `vvce_hackathon/ml/README.md`, `results.json`; live at https://khaosplus.xyz/model |
| Error when last year's data exists (2022-23 only) | about 14% (14.0%) | same |
| Training rows | 2,324 district × crop × season × year rows (rice → paddy × 1.5, ragi, maize, sugarcane) | DES district-wise crop statistics (APY), Karnataka 1998-99 to 2009-10, and 2021-22, 2022-23 |
| Weather | NASA POWER daily rain and maximum temperature, 31 district centroids | NASA POWER API |
| Bad / good-year band coverage | 73-86% of real outcomes (aim 80%) | `ml/README.md` |
| Mysuru paddy (kharif), likely | 18.9 q/acre (the old fixed constant was 22) | `belesaala/data/yield_model.json` |

**Caveats to say if asked:** DES gives milled rice, converted to paddy × 1.5; there is no district data for 2010-11 to 2020-21; it is a district average (irrigated and rainfed together), not a plot forecast; the farmer's own satellite health and rain adjust it. The gradient-boosting model lost on the real test, so the simple average ships.

**Other numbers changed on 12 Dec 2026:** slide 9 now says **74 automated tests** (counted with `pytest --collect-only`), n8n schedules live, and the dashboard link `khaosplus.xyz/dashboard`.

## Notes for the Q&A

- **₹5 lakh is the 2023 announcement.** It took effect from 2023-24. We found no 2026 source that restates the limit, so present it as "raised to ₹5 lakh in Budget 2023-24".
- **The 2,971 is the whole farm sector,** not farmers alone. Down To Earth does not split Karnataka's figure into farmers and labourers.
- **Some sites block automated fetches.** pib.gov.in, deccanherald.com and the Lok Sabha archive (eparlib) refuse bots, so we checked them in a normal browser. All of them open fine there.

## Checked but not used

- **Moneylender interest rates:** we found no government or major-newspaper source with a clear figure. The 24% and 36% rates on the slides are Ramesh's demo loans, not national statistics.
- **Number of PACS in Karnataka:** a Deccan Herald opinion piece (2025) gives 6,040 PACS (https://www.deccanherald.com/opinion/slashed-nabard-allocation-a-lifeline-cut-short-for-karnataka-farmers-3338601). We left it out because it is an opinion piece.
- **NAFIS 2021-22 (NABARD):** not checked, not used.
