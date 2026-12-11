# Pitch deck sources

Every outside figure in `BELE-SAALA-pitch.pptx`, with where it came from. All links were checked on 11 Dec 2026 and loaded (HTTP 200) with the figure on the page. Ramesh's numbers come from our own engines (`docs/PROJECT_GUIDE.md`, section 5), not from these sources.

The deck has 11 slides since 11 Dec 2026: slide 6, **Buy together**, was added after Project flow, so Architecture, Innovation, Feasibility, Impact and Roadmap moved down one (now 7 to 11).

| Slide | Figure used | Title | Publisher | Year | URL |
|---|---|---|---|---|---|
| 2 | **50.2%** of agricultural households indebted; average outstanding loan **Rs. 74,121** per agricultural household | NSS Report No. 587: Situation Assessment of Agricultural Households and Land and Livestock Holdings of Households in Rural India, 2019 (January–December 2019) | PIB Delhi, Ministry of Statistics & Programme Implementation (NSO) | Posted 10 Sep 2021 (survey 2019) | https://pib.gov.in/PressReleasePage.aspx?PRID=1753856 |
| 2 | **19.1%** of rural cultivator households owe non-institutional (informal) lenders = **10.3%** indebted to non-institutional agencies only + **8.8%** indebted to both institutional and non-institutional agencies. The release gives the 10.3% and 8.8%; the 19.1% is our sum. | All India Debt & Investment Survey, NSS 77th round (January–December 2019) | PIB Delhi, Ministry of Statistics & Programme Implementation (NSO) | Posted 10 Sep 2021 (indebtedness as on 30.06.2018) | https://pib.gov.in/PressReleasePage.aspx?PRID=1753935 |
| 2 | Karnataka: **2,971** suicides by people in the farm sector (farmers/cultivators plus agricultural labourers) in 2024, the second-highest in India. India: 10,546 (notes only). | Farm suicides dipped marginally in 2024, but continue at rate of one every hour in India: NCRB (reporting NCRB *Accidental Deaths & Suicides in India 2024*) | Down To Earth (Kiran Pandey) | 7 May 2026 | https://www.downtoearth.org.in/agriculture/farm-suicides-dipped-marginally-in-2024-but-continue-at-rate-of-one-every-hour-in-india-ncrb |
| 2 | Karnataka's interest-free short-term farm loan limit raised from Rs 3 lakh to **Rs 5 lakh** (Budget 2023-24, through cooperatives) | Karnataka budget: CM Bommai raises loan term limits, agricultural subsidies | The News Minute (PTI) | 17 Feb 2023 | https://www.thenewsminute.com/karnataka/karnataka-budget-cm-bommai-raises-loan-term-limits-agricultural-subsidies-173377 |
| 10 | **₹30,000 crore** of zero-interest farm loans for **38 lakh farmers** (Karnataka Budget 2026) | Karnataka Budget 2026: Big Relief for Farmers! 38 Lakh to Get Zero-Interest Loans | Asianet Newsable | 7 Mar 2026 | https://newsable.asianetnews.com/karnataka-news/karnataka-budget-2026-boosts-farming-with-zero-interest-loans-articleshow-zgpyiv3 |
| 9 | Live dashboard (our own system) | BELE-SAALA dashboard | Team Khaos | 2026 | https://16-178-148-109.sslip.io/dashboard |

## Slide 6, Buy together: our own demo figures (not outside sources)

These are **indicative demo prices** from `belesaala/data/catalog.py` (marked VERIFY in the code). They are not dealer or FPO quotes yet, and the slide says so in small print. Replace them with real quotes before any pilot.

| Figure on the slide | Value | Status | Where it comes from |
|---|---|---|---|
| Combine harvester hire, Mysuru, December: wholesaler's minimum order | 30 acres | Demo (indicative) | `catalog.py`, `ITEMS["harvester"]["moq"]` |
| Already in the pool before Ramesh | 28.5 acres, 13 farmers | Demo seed ("joined through the FPO's paper register") | `catalog.py`, `DEMO_POOL_SEED` |
| Ramesh's share | 1.5 acres (his paddy plot) | Demo farmer | `belesaala/data/demo.py` crop plan |
| Price per acre, alone → together | ₹3,000 → ₹2,300 | Indicative, to verify with custom-hiring centre / FPO quotes | `catalog.py`, `mrp` / `pool` |
| Ramesh saves | ₹1,050 (= 1.5 × ₹700) | Computed | `engines/pools.py`, `personal()` |
| Ramesh pays the wholesaler at delivery | ₹3,450 (= 1.5 × ₹2,300) | Computed | `engines/pools.py`, `place_order()` |
| Tarpaulin, alone → together | ₹2,600 → ₹1,950 per sheet | Indicative, to verify with dealer quotes | `catalog.py` |

**Money flow (say it exactly like this):** nobody pays in advance. When the pool reaches the minimum order, the order goes straight to the wholesaler, who delivers to each farmer and collects at delivery (cash or UPI), marking each farmer on a private delivery sheet. BELE-SAALA never holds or moves money: no deposit, no escrow.

**Not pooled on purpose:** urea, DAP and MOP. Their retail price (MRP) is fixed by the government, so buying together would not lower it. We cite no outside source for this on the slide; if asked, it is the general subsidy and MRP regime for these fertilisers.

**Other numbers changed on 11 Dec 2026:** slide 9 now says **50 automated tests** (counted with `pytest --collect-only` on 11 Dec 2026; it said 24 before).

## Notes for the Q&A

- **₹5 lakh is the 2023 announcement.** It took effect from 2023-24. We found no 2026 source that restates the limit, so present it as "raised to ₹5 lakh in Budget 2023-24".
- **The 2,971 is the whole farm sector,** not farmers alone. Down To Earth does not split Karnataka's figure into farmers and labourers.
- **Some sites block automated fetches.** pib.gov.in, deccanherald.com and the Lok Sabha archive (eparlib) refuse bots, so we checked them in a normal browser. All of them open fine there.

## Checked but not used

- **Moneylender interest rates:** we found no government or major-newspaper source with a clear figure. The 24% and 36% rates on the slides are Ramesh's demo loans, not national statistics.
- **Number of PACS in Karnataka:** a Deccan Herald opinion piece (2025) gives 6,040 PACS (https://www.deccanherald.com/opinion/slashed-nabard-allocation-a-lifeline-cut-short-for-karnataka-farmers-3338601). We left it out because it is an opinion piece.
- **NAFIS 2021-22 (NABARD):** not checked, not used.
