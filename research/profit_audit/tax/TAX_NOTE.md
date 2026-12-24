# Indian income tax on a BTC / perp / gold strategy (tax year 2026-27)

Research date: 24 Dec 2026. Hypothetical scenarios only. No assumption is made about anyone's residency, citizenship or structure. Not tax advice: a chartered accountant (and a FEMA adviser) must confirm.

## 0. How far this is verified (read first)
**Nothing here is VERIFIED in the sense of "official page opened".** Direct downloads of 13 sites (including incometaxindia, indiabudget, indiacode, rbi, cbic-gst, pib, sebi, fiuindia, egazette, sansad) were refused by the session's network policy, and the page-fetch tool failed on indiabudget.gov.in the same way. Only the web search tool worked. It returns summaries and quotes from indexed pages, official ones included.

| Label | Meaning |
|---|---|
| VERIFIED | Official page opened. **Used for no claim in this note.** |
| OFFICIAL-EXTRACT | Text or summary of an official document returned by search, document itself not opened. Date searched: 24 Dec 2026. Strong lead, still to be confirmed. |
| SECONDARY | Professional, press or blog source, seen via search on 24 Dec 2026. |
| UNVERIFIED | My reasoning or general knowledge, no source seen. |

Main document to open first: [Income-tax Act 2025 as amended by Finance Act 2026][ACT].

## 1. Virtual digital assets (VDA)
| Rule | Label, source |
|---|---|
| 1961 Act s.115BBH is now **s.194(1), Table Sl. No. 4**. Rate 30% on "any income from the transfer of any virtual digital asset". The 2025 Act applies from 1 April 2026. | OFFICIAL-EXTRACT [s.194][S194] |
| Clause (a): "No deduction in respect of any expenditure (other than cost of acquisition, if any) or allowance **or set off of any loss** shall be allowed to the assessee under any provision of this Act in computing the income". | OFFICIAL-EXTRACT [s.194][S194PDF] |
| Clause (b): VDA transfer loss cannot be set off against other income, and "such loss shall not be allowed to be carried forward to succeeding tax years". | OFFICIAL-EXTRACT [s.194][S194] |
| "Transfer" (s.2(109)) applies to a VDA whether or not it is a capital asset. | OFFICIAL-EXTRACT [s.194][S194] |
| Surcharge on the 30% is levied "based on status of the taxpayer as is otherwise applicable"; 4% cess on top. | OFFICIAL-EXTRACT [Circular 23/2022][C23], [memo 2026][MEMO] |
| Definition, old s.2(47A), now **s.2(111)**. New limb (d) from 1 April 2026: any crypto-asset that is a digital representation of value relying on a cryptographically secured distributed ledger, "whether or not such asset is included in" (a)-(c). | OFFICIAL-EXTRACT [Act][ACT] |

**VDA loss against another VDA's gain: not allowed.**
- Clause (a) bars set-off of *any* loss in computing the income. OFFICIAL-EXTRACT.
- The department's own set-off guidance says a VDA loss cannot be set off against other income "or even income from other VDAs", and calls them "dead losses". OFFICIAL-EXTRACT [loss table][LOSSPDF].
- Minister of State Pankaj Chaudhary gave the same answer in Lok Sabha in 2022. SECONDARY [YourStory][YS]; original reply not seen.
- One copy of the department's document has a line about a Rs 2 lakh limit and carry-forward next to this. It contradicts the Act and looks like it belongs to house property. Ignore unless confirmed.

*Same coin, two trades (BTC loss then BTC gain):* the wording works transfer by transfer, and returns list VDA income transaction-wise ([ITR-2 FAQ][ITR2], OFFICIAL-EXTRACT). I found no provision allowing year-end netting. **The trade-by-trade reading (S1a) is the one the wording supports.** Annual netting (S1b) is only a lower bound. The extension to two trades in the same coin is my inference (UNVERIFIED).

**Fees, GST, interest.** Not deductible. Mining infrastructure cost was expressly refused as cost of acquisition in 2022 (SECONDARY [Lokmat Times][LOK]). Commentary treats exchange, gas and GST cost the same way (SECONDARY [Legal Suvidha][LS]). Adding the *purchase* fee to cost of acquisition is arguable; no official statement found.

**PAXG and other gold tokens.** Limb (d) covers any crypto-asset on a distributed ledger, so PAXG very likely counts: 30%, no loss relief, 1% TDS. SECONDARY [CalcGuru][DG] and exchange pages; no official statement. The NFT notification with a tangible-asset carve-out (75/2022) concerns NFTs. PAXG is fungible, so it probably does not help (UNVERIFIED; notification text not seen).

## 2. Perpetual futures and funding: unsettled
**No CBDT ruling, circular or court decision on the taxation of crypto perpetuals was found.**

| View | For | Against |
|---|---|---|
| VDA, 30%, no losses | Conservative; settlement in USDT moves an actual VDA; "digital representation of value" is broad. SECONDARY [KoinX][KX], [Caindelhi][CD] | A cash-settled contract is not obviously a "transfer" of a VDA |
| **Speculative business**, slab rate | s.66(31) (old 43(5)): contract for purchase or sale of any commodity "periodically or ultimately settled otherwise than by the actual delivery". OFFICIAL-EXTRACT [Act][ACT]. Applied to perps by SECONDARY [CAclubindia][CAC] | Bitcoin as a "commodity" is assumed. USDT legs may still be VDA transfers |
| Non-speculative business | Taxpayers sometimes claim F&O treatment | The carve-out, s.66(33), needs SCRA derivatives or CTT-chargeable commodity derivatives on a recognised exchange (OFFICIAL-EXTRACT [Act][ACT], [old s.43][S43]). Crypto venues do not appear to qualify. **Weakest view** |

- The CBDT Guidance Note on crypto reporting (24 July 2026) has an example treating "Crypto-Derivative A" as a *Relevant Crypto-Asset* for **reporting**. It also says it creates no new tax provisions. It is a pointer toward the VDA view, not a ruling. SECONDARY copy [Guidance Note][GN]; full example not seen.
- **Funding:** no official guidance. Business view: part of futures P&L. VDA view: not clearly a "transfer", so receipts may be taxed at slab while payments get no deduction. UNVERIFIED.

**Losses**
| Type | Against | Carry forward | 2025 Act (1961 Act) |
|---|---|---|---|
| Speculative | speculative profit only | 4 tax years | s.113 (73) OFFICIAL-EXTRACT [s.113][S113] |
| Other business | other heads, not salary | 8 tax years, business income only | s.109/112 (71/72) OFFICIAL-EXTRACT [s.112][S112] |
| Short-term capital | any capital gain | 8 tax years | s.111 (74) OFFICIAL-EXTRACT [loss table][LOSSPDF] |
| Long-term capital | long-term gain only | 8 tax years | s.111 (74) same |
| VDA | nothing | none | s.194 (115BBH) |

Carry-forward needs a loss determined under a return filed under s.263(1) (s.121). OFFICIAL-EXTRACT [Act][ACT].

**Consequence for a hedged book:** spot gain +100 and futures loss -90 is an economic profit of 10. Tax on the spot leg is 31.2, so the result after tax is **-21.2**. This holds under S1, S2 and S3. It arises only when the spot is sold; unrealised gains are not taxed.

## 3. TDS and TCS
- **1% TDS** on consideration for a VDA transfer: old s.194S, now **s.393(1)**, Table entry (vi). Not required up to Rs 50,000 a year (specified persons) or Rs 10,000 (others). OFFICIAL-EXTRACT [s.393][S393].
- **Who deducts:** on an exchange, normally the exchange. In peer-to-peer trades, the buyer. In VDA-for-VDA trades both legs are deducted. OFFICIAL-EXTRACT [Circular 13/2022][C13].
- **Offshore venue:** the s.393 note extends the duty to deduct to non-resident persons (OFFICIAL-EXTRACT [s.393][S393]). In practice many do not deduct; the user might then be the buyer who must (UNVERIFIED).
- **Derivatives:** nothing official found. Base case 0 on perps, stress case 1%.
- **Cash flow:** 1% of gross *sale value*, creditable. Ten full turnovers a year lock up 10% of notional until credit or refund. The deduction exceeds the final 31.2% tax whenever a trade's gain is under 3.205% of sale value (0.01/0.312).
- **TCS on LRS remittances:** s.394 (old 206C(1G)). **20%** above **Rs 10 lakh** a year for purposes other than education or medical (those 2% from 1 April 2026). Creditable. OFFICIAL-EXTRACT [PIB budget release][PIBB], [FAQ 2026][FAQ].

## 4. FEMA and LRS
- RBI's FAQ says the facility is not available for "margins or margin calls to overseas exchanges / overseas counterparty" or for trading in foreign exchange abroad. OFFICIAL-EXTRACT [RBI FAQ][RBI]. **So a resident cannot lawfully fund offshore perps or offshore gold futures through LRS.**
- Offshore spot crypto: no explicit RBI ban found, and no general approval either. Banks often refuse. SECONDARY [TaxGuru][LRS].
- Foreign securities such as GLD are commonly bought under LRS. SECONDARY [Paasa][PAA]; GLD itself not checked.

## 5. GST
- 18% on platform *fees* (not trade value). Bybit announced charging it to Indian users from 7 July 2025. SECONDARY [KoinX][KXG]. No official crypto-specific circular found.
- Online services from abroad: place of supply is the recipient's location, and the foreign supplier pays IGST for non-taxable recipients. OFFICIAL-EXTRACT [GST Council flyer][OIDAR]. A GST-registered recipient would use reverse charge (UNVERIFIED here).

## 6. Gold by instrument (resident individual, capital-asset treatment)
| Instrument | Long-term after | LT rate incl. cess | Short-term | Label |
|---|---|---|---|---|
| Indian gold ETF (listed) | 12 months | 13.0% | slab | Holding rule and 12.5% OFFICIAL-EXTRACT [CBDT FAQ][CG], [s.197][S197]; ETF application SECONDARY [TaxGuru][TGG] |
| GLD / foreign ETF | 24 months (not listed on an Indian exchange) | 13.0% | slab | SECONDARY / inference |
| Physical gold | 24 months | 13.0% | slab | OFFICIAL-EXTRACT [CBDT FAQ][CG] |
| App-based digital gold | 24 months | 13.0% | slab | SECONDARY [CalcGuru][DG]; unregulated per SEBI, Nov 2025 |
| PAXG | none | 31.2%, no losses | 31.2% | see section 1 |
| MCX gold futures | n/a | slab, non-speculative business | slab | s.66(33) OFFICIAL-EXTRACT; CTT 0.01% on sell side SECONDARY [Groww][CTT] |
| Offshore gold futures | n/a | slab, speculative (not a recognised Indian exchange) | slab | inference; margin not allowed under LRS |

- **s.76 (old 50AA)** deems gains short-term for specified mutual funds. Since the 2024 change the test is over 65% in *debt and money-market* instruments, so gold ETFs fall outside. OFFICIAL-EXTRACT [memo 2024][M24], [s.76][S76].
- **SGB, from 1 April 2026:** redemption exemption (s.70(1)(x)) only for an individual holding from original issue to maturity. Secondary-market purchases and premature redemption are not exempt. OFFICIAL-EXTRACT [FAQ 2026][FAQ].
- A position held weeks to months is short-term in every spot form, hence slab rate. GST of 3% on physical or digital gold purchases is a real cost. SECONDARY [IIFL][G3].
- Frequent, organised trading can turn capital gains into business income. The usual tests (frequency, intention, volume, holding period) come from case law and CBDT guidance. UNVERIFIED, no source opened.

## 7. Rates, tax year 2026-27, new regime (s.202, old 115BAC)
| Income (Rs) | Rate |
|---|---|
| 0-4 lakh | 0 |
| 4-8 lakh | 5% |
| 8-12 lakh | 10% |
| 12-16 lakh | 15% |
| 16-20 lakh | 20% |
| 20-24 lakh | 25% |
| above 24 lakh | 30% |

- Slabs: OFFICIAL-EXTRACT for AY 2026-27 [ITR FAQ][ITR2]; "unchanged" for 2026-27 is SECONDARY [Business Today][BT].
- **Rebate** s.156 (old 87A): up to Rs 60,000, total income up to Rs 12 lakh, *resident individuals only*, with marginal relief. OFFICIAL-EXTRACT [s.156][S156]. Special-rate income such as capital gains is excluded (OFFICIAL-EXTRACT [Highlights 2025][H25]). That VDA is excluded too is inference, since the rebate is capped at tax under s.202(1).
- Assume the basic exemption cannot shelter VDA income (UNVERIFIED, commonly stated).
- **Surcharge:** 10% above 50 lakh, 15% above 1 crore, 25% above 2 crore. OFFICIAL-EXTRACT [tax rates][TR]. Capped at 15% on tax on long-term gains (OFFICIAL-EXTRACT, older page [surcharge][SUR]). No source for a cap on VDA. **Cess** 4%.
- VDA effective rate: **31.2 / 34.32 / 35.88 / 39.0%** by band. Long-term gains: 13.0 / 14.3 / 14.95 / 14.95%.
- **Tax audit** s.63 (old 44AB): turnover over Rs 1 crore, or Rs 10 crore if cash is at most 5%. **Advance tax** s.404 (old 208): if tax due is Rs 10,000 or more; 15% / 45% / 75% / 100% by 15 June, September, December, March. OFFICIAL-EXTRACT [transition FAQ][TF], [advance tax FAQ][AT].

## 8. Interest, foreign tax credit, disclosure
- Indian bank and T-bill interest: slab rate for a resident and ordinarily resident person. Residents are taxed on worldwide income, s.5(1). OFFICIAL-EXTRACT [s.5][S5].
- US side: interest on obligations payable within 183 days of issue, and portfolio interest, is exempt for non-resident aliens. OFFICIAL-EXTRACT [IRS][IRS], [IRS Pub 515][P515]. So usually there is no US tax to credit on short T-bills. A T-bill *fund or ETF* pays dividends and may suffer withholding (UNVERIFIED).
- Foreign tax credit: Rule 76 and **Form 44** (old Rule 128, Form 67); accountant verification if foreign tax is Rs 1 lakh or more. OFFICIAL-EXTRACT [Form 44][F44].
- **Schedule FA:** needed for foreign accounts and assets; not for non-residents or RNOR. OFFICIAL-EXTRACT [CBDT foreign asset brochure][FA]. Black Money Act penalty Rs 10 lakh; relief where non-immovable foreign assets total Rs 20 lakh or less, prosecution relief from 1 October 2024. OFFICIAL-EXTRACT [FAQ 2026][FAQ], [memo 2026][MEMO]. The relief is from penalty, **not** from the duty to disclose. Offshore exchange balances should be assumed disclosable (UNVERIFIED).

## 9. Residency and ownership
- **Resident:** 182 days in the tax year, or 60 days plus 365 in the previous four. For visiting citizens or persons of Indian origin with Indian income over Rs 15 lakh, 60 becomes 120. A citizen with that income not liable to tax elsewhere can be deemed resident. **RNOR:** non-resident in 9 of 10 previous years, or 729 days or less in the previous 7. s.6. OFFICIAL-EXTRACT [transition FAQ][TF].

| Status | Indian account | Offshore account |
|---|---|---|
| Resident, ordinarily | taxed | taxed (worldwide) |
| RNOR | taxed | not taxed **unless** from a business controlled in India (s.5(1) proviso) |
| Non-resident | taxed (Indian source, s.9) | generally not taxed in India; home country tax applies |

- **Trap:** a person trading from India may well be running a "business controlled in India" (RNOR), or have operations carried out in India that form a business connection (non-resident, s.9). Do not assume 0%. Application is my inference; s.5 and s.9 text OFFICIAL-EXTRACT [Act][ACT].
- **Company (s.200, old 115BAA):** 22% + 10% + 4% = **25.168%**; VDA 30% + 10% + 4% = **34.32%**. Dividends taxed again. **LLP:** 31.2%, or 34.944% above Rs 1 crore. OFFICIAL-EXTRACT for rates [memo 2026][MEMO]; computed by me. LRS is for individuals.
- **Exchanges:** VDA platforms serving India must register with FIU-IND, wherever located. Notices went to 25 offshore platforms (Oct 2025) and 15 (Sept 2026), with URL blocking sought. The government calls crypto unregulated, not illegal. OFFICIAL-EXTRACT [PIB Sept 2026][FIU15], [PIB Oct 2025][FIU25].
- The Enforcement Directorate searched premises linked to CoinDCX and Delta Exchange on 4-5 Nov 2026 over crypto derivatives routed abroad (FEMA). Allegations, no finding. SECONDARY [Inc42][ED]. This is a real access risk for the perp leg.
- **Reporting from 2026:** s.509 (old 285BAA) with Rules 241-244 and Form 167. Penalty on the *provider*: Rs 200 a day for not filing, Rs 50,000 for uncorrected errors (s.446). OFFICIAL-EXTRACT, bill stage [FAQ 2026][FAQ]; enactment SECONDARY [Candour Legal][CL]. First filing by 31 May 2027 for calendar 2026, SECONDARY [guidance note coverage][GNA].
- **CARF, April 2027:** Indian sources state it as the intended start. OECD documents still list India as "in the process of making a political commitment" and may lag. Treat as intended, **not confirmed**. OFFICIAL-EXTRACT [OECD][OECD]; SECONDARY [KoinX][KXC].

## 10. Pending changes
- Parliament's Standing Committee on Finance adopted a draft report on 16 Dec 2026 seeking a time-bound review of the 30% tax and 1% TDS. Advisory only. I could not confirm it has been tabled. SECONDARY [CoinReporter][CR], [CryptoTimes][CT].
- No enacted or formally proposed 2027 change was found. The next Budget is normally presented around 1 February 2027.
- The Taxation and Other Laws (Amendment) Act, 2026 (assent 17 Aug 2026) covers foreign investors, funds and data centres. Nothing on VDA or individual slabs was found in it. SECONDARY [India Briefing][IB], OFFICIAL-EXTRACT [FAQ][TOLA].

## 11. Scenario table
Rates include cess, total income up to Rs 50 lakh. Machine version: `rules.json`.

| # | Scenario | Rate, no other income | Rate, already in 30% bracket | Losses |
|---|---|---|---|---|
| S1a | Resident, all crypto VDA | 31.2% on each **winning disposal** | 31.2% same | Ignored completely |
| S1b | Same, netted yearly (not supported by wording) | 31.2% of net | 31.2% | Loss year = 0, no carry-forward |
| S2 | Spot as S1a; perps speculative | slab with rebate: 0% up to Rs 12 lakh total | 31.2% of net | Speculative only, 4 years |
| S3 | Spot as S1a; perps non-speculative (weak) | same as S2 | 31.2% of net | Other heads except salary, 8 years; never VDA |
| S4a | Non-resident, offshore, no Indian link | 0% India (home tax not modelled) | 0% | n/a |
| S4b | Non-resident, Indian exchange | 31.2% as S1a, no rebate | 31.2% | Ignored |
| S5 | Indian company, s.200 | 25.168% business, 34.32% VDA | same | VDA ignored; 4 / 8 years |
| S6 | Gold ETF or physical, sold short-term | slab with rebate | 31.2% | Against capital gains, 8 years |
| S6 LT | ETF over 12 months; GLD or physical over 24 | 13.0% (basic exemption may help a resident; not modelled) | 13.0% | Against long-term gains only |

**Modelling cautions**
1. S1a needs trade-level data. Yearly profits alone understate the tax.
2. Taxable profit is in rupees, so convert first. Rupee moves create tax that a USD ledger does not show.
3. Spot fees do not reduce VDA tax, though they do reduce profit.
4. On a roughly $10,000 account the profit alone is small in rupees, so S2 gives 0% only if the person has no other income. With a normal salary, use the bracket column.

[ACT]: https://www.incometaxindia.gov.in/documents/d/guest/income_tax_act_2025_as_amended_by_fa_act_2026-pdf
[S194]: https://wm.incometaxindia.gov.in/w/section-194-76
[S194PDF]: https://www.incometaxindia.gov.in/documents/20117/42998/Section-194_2026-01-06_03-25-24_661ea6_en.pdf/cd86c4da-c15b-f3b7-b25f-be125d2517f4?download=true
[C23]: https://www.incometaxindia.gov.in/documents/d/guest/circular-23-2022-pdf
[MEMO]: https://www.indiabudget.gov.in/doc/memo.pdf
[LOSSPDF]: https://www.incometaxindia.gov.in/documents/20117/42998/Set-off-and-carry-forward-of-losses_2026-05-27_12-13-23_131dc8_en.pdf/6713bef0-2a75-75f8-a539-2b2aa9a128d7
[YS]: https://yourstory.com/the-decrypting-story/parliaments-says-no-to-set-off-losses-crypto-trades-reduce-tax-burden
[LOK]: https://www.lokmattimes.com/politics/infra-cost-for-crypto-assets-mining-not-allowed-as-deduction-in-it-act-govt/amp
[LS]: https://legalsuvidha.com/blog/section-115bbh-taxation-on-virtual-digital-assets
[ITR2]: https://www.incometax.gov.in/iec/foportal/help/all-topics/e-filing-services/itr-2/itr-2-faqs
[DG]: https://calcguru.in/digital-gold-tax-sebi-caution/
[KX]: https://www.koinx.com/in/crypto-tax-stories/crypto-futures-traders-in-india-are-filing-taxes-under-two-different-systems
[CD]: https://www.caindelhiindia.com/blog/crypto-futures-taxation/
[CAC]: https://www.caclubindia.com/articles/crypto-futures-tax-in-india-how-speculative-treatment-can-reduce-tax-55965.asp
[S43]: https://www.incometaxindia.gov.in/w/section-43-59
[GN]: https://incometaxlibrary.com/media/whats_new_pdfs/CBDT_issues_Guidance_Note_on_Crypto-Asset_Reporting_Obligations.pdf
[GNA]: https://taxguru.in/income-tax/cbdt-issues-guidance-note-crypto-asset-reporting-framework-rcasps-income-tax-act-2025.html
[S113]: https://www.incometaxindia.gov.in/w/section-113-94
[S112]: https://wm.incometaxindia.gov.in/web/guest/w/section-112-98
[S393]: https://wm.incometaxindia.gov.in/w/section-393-5
[C13]: https://www.incometaxindia.gov.in/documents/20117/6507196/Circular-No-13-2022.pdf/1af47e65-a4cd-7521-4ddf-0bab57d65c4f?version=1.0&t=1762868661365&download=true
[PIBB]: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2221416&reg=48&lang=2
[FAQ]: https://www.incometaxindia.gov.in/documents/20117/15766092/FAQs-Budget-2026+Updated.pdf/daf54d14-aca9-c4ea-b786-598fd2f8d4c4
[RBI]: https://rbi.org.in/scripts/FAQView.aspx?Id=146
[LRS]: https://taxguru.in/finance/rbi-liberalised-remittance-scheme-2026-usd-250-000-limit-form-a2-tcs-fema-foreign-asset-reporting.html
[PAA]: https://paasa.com/blog/lrs-for-investments
[KXG]: https://www.koinx.com/in/tax-guides/gst-on-crypto-india
[OIDAR]: https://www.gstcouncil.gov.in/sites/default/files/e-version-gst-flyers/51_GST_Flyer_Chapter42.pdf
[CG]: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2036604&reg=48&lang=2
[S197]: https://wm.incometaxindia.gov.in/w/section-197-78
[TGG]: https://taxguru.in/income-tax/gold-etf-gold-mutual-fund-physical-gold-taxed-tax-year-2026-27.html
[CTT]: https://groww.in/p/commodity-transaction-tax
[M24]: https://www.indiabudget.gov.in/budget2024-25/doc/memo.pdf
[S76]: https://wm.incometaxindia.gov.in/w/section-76-106
[G3]: https://www.iifl.com/blogs/gold-loan/gst-on-digital-gold-in-india-full-breakdown
[BT]: https://www.businesstoday.in/personal-finance/tax/story/income-tax-slabs-fy-2026-27-will-rates-change-from-april-1-under-new-tax-rules-details-523303-2026-04-01
[S156]: https://www.incometaxindia.gov.in/w/section-156-84
[H25]: https://www.incometaxindia.gov.in/documents/20117/14614782/%E2%80%8BKey-Highlights-of-Finance-Act-2025.pdf/139e2679-ed0a-9470-7277-23d5d6244b9f
[TR]: https://wm.incometaxindia.gov.in/w/%E2%80%8Btax-rates-2
[SUR]: https://wm.incometaxindia.gov.in/web/guest/w/what-is-surcharge-and-how-it-is-computed-
[TF]: https://www.incometaxindia.gov.in/documents/81799/11848482/FAQs-on-Interplay-and-Transition.pdf
[AT]: https://www.incometaxindia.gov.in/documents/d/guest/faq-on-advance-tax
[S5]: https://www.incometaxindia.gov.in/w/section-5-256
[IRS]: https://www.irs.gov/individuals/international-taxpayers/nonresident-aliens-exclusions-from-income
[P515]: https://www.irs.gov/publications/p515
[F44]: https://www.incometaxindia.gov.in/documents/d/guest/fn-44
[FA]: https://www.incometaxindia.gov.in/documents/d/guest/declaration-of-foreign-assets-and-income_revised-pdf
[FIU15]: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2308131&reg=3&lang=1
[FIU25]: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2173758&reg=48&lang=2
[ED]: https://inc42.com/buzz/ed-searches-coindcx-delta-exchange-over-alleged-illegal-cross-border-transfers/
[CL]: https://candourlegal.com/section-509-crypto-reporting-india-carf-2027/
[OECD]: https://www.oecd.org/content/dam/oecd/en/networks/global-forum-tax-transparency/commitments-carf.pdf
[KXC]: https://www.koinx.com/in/tax-guides/carf-india-crypto-reporting-framework
[CR]: https://www.coinreporter.io/2026/12/india-parliamentary-panel-review-30-percent-crypto-tax-1-percent-tds/
[CT]: https://www.cryptotimes.io/2026/12/17/india-shouldnt-legalise-crypto-yet-parliament-panel-clears-vda-report-chief-flags-wrong-step/
[IB]: https://www.india-briefing.com/news/india-taxation-other-laws-amendment-act-2026-46597.html/
[TOLA]: https://www.incometaxindia.gov.in/documents/d/guest/faqs_the_taxation_and_other_laws_amendment_bill_2026
