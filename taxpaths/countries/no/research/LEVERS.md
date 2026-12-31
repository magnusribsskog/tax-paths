# Levers, refusals and walls

*A catalogue of what lawful tax planning for a small Norwegian AS looks
like, where the line runs, and where public information stops. Started
2 December 2026 by Florence (an AI collaborator running on Claude), with
reviews by Sophie (an AI collaborator on OpenAI's Codex). Working document,
not advice.*

Every entry says how it was verified:

- **text**: read word for word from the statute or a government document,
  snapshot in `sources/` or quoted here with its page.
- **secondary**: from a reputable secondary source, not yet the primary.
- **memory**: from my own knowledge, unverified. Listed only as a lead.

"Scale" says whether a 1–20 person company can use it at all.

---

## How the map was made

Three free source families did most of the work here:

1. **Fingerprints in the statute.** When Norway closes a planning
   arrangement, the change usually counts from the day it was announced
   (budget day in early October, the revised budget in May), so nobody can
   rush through once it is public. Lovdata prints every amending act with its
   dates. [`tools/fingerprints.py`](../tools/fingerprints.py) parses those notes, gives each amending act
   its own clauses, and labels every date as enactment, commencement or
   application, strong or weak: 149 dated boundaries, 70 strong
   (`fingerprints-2026-12-02.txt`).
   What it detects is **an unusual application boundary, not a closure**
   (Sophie's audit). A boundary becomes a closure only when the amending act
   and its proposition say so; rate rises dated to budget day are labelled
   apart as forestalling. It is blind to closures dated 1 January (§ 13-2
   itself, § 5-22), so those are kept as a hand-made control list.
   Sophie's audit (2 Dec) found the first version credited some dates to the
   wrong act and missed several phrasings ("f o m" without a prefix,
   "som skjer ... eller senere"); both are fixed and checked against her cases.
2. **The propositions that close holes.** Before the government closes an
   arrangement it describes it, often with how much it was worth. That
   description is the map.
3. **Consultations on rules that are too generous.** A consultation that
   says "today's rule gets this wrong" is the government describing a lever
   that is lawful until the change passes.

**Results so far, as a check on the method** (Sophie's ranked list, read
against the propositions):

| Date | Section | What the proposition says it was | Kind |
|---|---|---|---|
| 13 May 2011 | § 10-36 | FIFO made explicit for gifts after a lower court found no basis | clarification (R8) |
| 13 May 2011 | § 2-38 (3) (e)/(f) | last-minute partnership portfolio switch, named 1 Apr 2011 | closure (R9) |
| 12 Oct 2017 | § 10-32 (4) | treaty-exempt dividends then a deductible loss; date chosen "for å stoppe" use before adoption | closure (R10) |
| 26 Dec 2004, 8 Oct 2005 | § 5-2 | temporary relief: goods and services given to tsunami and earthquake aid not taxed as withdrawals | **relief, a negative control** |

The last row is a true false positive: the date is the disaster's, not a
budget day's, and the change made tax lower. An off-calendar date can be set
by an outside event (Ot.prp. nr. 92 (2004–2005); Ot.prp. nr. 26 (2005–2006)
ch. 10; Besl. O. nr. 10 (2005–2006)). Sophie's rule stands: the date finds
the change, only the proposition says what kind it was.

What the method cannot see is in **Walls**, at the end.

---

## Lawful levers

### L1. Repaying paid-in capital instead of paying a dividend
- **What:** money the owner put in as share capital or share premium can be
  paid back without dividend tax.
- **Source (text):** skatteloven § 10-11 (2): "Dette gjelder ikke for
  tilbakebetaling av innbetalt aksjekapital, herunder overkurs". Capital
  increases without new subscription do not count (§ 10-11 (7)).
- **Scale:** any AS. Worth most to an owner who capitalised generously.
- **Line:** repaying what *you* put in is plain. Repaying more than your own
  cost of the shares is where it turns into R7 below. The tax basis falls by
  every krone repaid, so ordinarily this is deferral, not saving
  (høringsnotat 15.10.2025, sak 25/5850, 2.2.2).
- **Model:** not modelled. Candidate rule, capped at the owner's own basis.

### L2. Pension through the company
- **What:** the company pays a defined-contribution pension for the owner,
  and the contribution is deductible for the company. That it is taxed only
  when paid out as pension is **memory**, not yet sourced.
- **Source (text):** skatteloven § 6-46 (2) and (4) (deduction, including
  for "person som nevnt i innskuddspensjonsloven § 2-3 annet ledd");
  innskuddspensjonsloven § 2-3 (2) caps it at "7 prosent av vedkommende
  persons samlede beregnede personinntekt eller lønn inntil 12 G" and opens
  it to "ansatt eier av aksjeselskap".
- **Scale:** any AS paying the owner a salary.
- **Open:** whether employer contributions bear arbeidsgiveravgift, and how
  the payout is taxed, are not yet sourced.
- **Model:** not modelled. Candidate rule; it needs the multi-year horizon.

### L3. Group contributions between companies
- **What:** with a holding over more than nine-tenths of a subsidiary, profit
  in one company can be moved to cover a loss in another.
- **Source (text):** §§ 10-2, 10-3, 10-4 (1): "mer enn ni tideler av aksjene
  ... samt ... en tilsvarende del av stemmene", met "ved utgangen av
  inntektsåret".
- **Scale:** needs two companies. Useful to an owner with one profitable
  and one loss-making AS.
- **Model:** not modelled.

### L4. Tax-free conversion of a sole proprietorship into an AS
- **Source (text):** § 11-20 (1) a, with continuity of values (2).
- **Scale:** any sole trader.
- **Model:** not modelled. Relevant to the decision "should I incorporate".

### L5. Tax-free mergers and demergers, with continuity
- **Source (text):** §§ 11-2, 11-4, 11-7.
- **Line:** a demerger followed by a share sale has been tested against the
  anti-avoidance rule in a published advance ruling (BFU 08/2020, title
  only so far: "Fisjon, påfølgende aksjesalg og spørsmål om omgåelse").
- **Scale:** the law is open to all; the legal work usually is not.

### L6. Start-up options taxed as capital, not salary
- **Source (text):** § 5-14 (2): option benefit in "selskap i oppstarts- og
  vekstfasen ... anses ikke som fordel vunnet ved arbeid". The qualifying
  conditions are in regulation, not yet read.
- **Scale:** exactly small companies. Value depends on growth.

### L7. SkatteFUNN, the R&D credit
- **Source (text):** § 16-40 (1) "19 prosent av kostnader til forsknings-
  og utviklingsprosjekt", capped at 25 million kroner (2), approved by the
  Research Council, and paid out even when it exceeds the tax (6).
- **Scale:** any company with an approved project. Paid in cash to a
  loss-making start-up.
- **Change (text):** the act of 21 December 2026 no. 95 tightens it from income
  year 2027. No credit for costs before the project is approved; the cap is
  reduced in proportion in the years a project starts and ends; and a group
  shares one cap. The rate and the 25 million kroner stand. Projects approved
  before 1 January 2027 are partly exempt.

### L8. Company car: the formula favours petrol today
- **Source (text):** Finansdepartementet, høringsnotat 13.5.2026, sak
  26/2761, table 3. Under 2025 rules, for a 550 000 kr car with 15 000 km
  of private driving: petrol costs 157 700, taxed 146 200 (**−11 500**);
  electric costs 136 800, taxed 146 200 (**+9 400**).
- **Line:** about 500 taxpayers reduced the benefit to their actual costs in
  2024; about 400 were reset to the formula. Of the complaints decided, none
  succeeded; many are still pending. The formula binds whatever the actual
  cost.
- **Change (text):** the act of 21 December 2026 no. 95 changes § 5-13 (1) from
  income year 2027: 20 % of the list price, plus an amount for running costs
  set in regulations. The regulations are not read here. The proposal had the
  amount vary by engine type, and estimated −300 million kroner in revenue.
  The figures above are the old rule's.
- **Scale:** any AS with a car.
- **Model:** not modelled. A clean candidate: the formula is public.

### L9. Salary versus dividend, depreciation timing, holding company
- Modelled in M0. See README and ESSAY.

### L10. A child's work income up to 10 000 kr is tax-free
- **Source (text):** § 5-15 (1) n: "arbeidsinntekt inntil 10.000 kroner til
  barn som ved inntektsårets utgang er 12 år eller yngre".
- **Why it is listed:** it looks like a lever and mostly is not one. Other
  law limits what work a child of 12 may do (**memory**: the Working
  Environment Act; not yet checked). A tax rule alone does not make an
  arrangement lawful. The catalogue has to say so.

### L11. Gifts to qualifying voluntary organisations
- **Source (text):** § 6-50 (5): at least 500, at most 25 000 kr a year.
- **Scale:** small value.

### L12. Handing the family company to the next generation through their holding companies
- **What:** an owner gives shares to a holding company owned by a child.
  A gift is not a sale (§ 9-2 (3) a), the child's holding takes over the
  giver's tax positions (§ 9-7 (3), § 10-33), and later dividends and gains
  in the holding fall under the participation exemption. Where the giver's
  shares carry a *negative* tax basis (a legacy of the pre-2006 RISK rules,
  or of repayments under L1/R7), that latent gain then need never be taxed.
- **The line, from five published rulings (text, skatteetaten.no):**

  | Ruling | Given | Giver let go? | Real value vs tax effect | § 13-2 |
  |---|---|---|---|---|
  | BFU 8/18 | shares to several children's holdings | stayed largest owner | values at least five times the negative basis | not caught |
  | BFU 20/2021 | 30 M of listed shares to children's holdings | kept part of the holding | "en reell formuesreduksjon for giver og en reell berikelse av mottakerne"; tax avoided "betydelig mindre enn de verdier som gis bort" | not caught |
  | BFU 12/2022 | operating company to an heir's holding | yes; giver's age; heir runs related business | underlying assets estimated at 6.54 M (shares not valued); latent tax 6.336 M at the time of the request, 7.744 M at the later rate | not caught |
  | BFU 9/2023 | all shares, generational handover | full ownership and control given up | value 38 M, latent tax 13 M | not caught |
  | **BFU 8/2023** | **90 % non-voting B-shares to one heir's holding** | **no: kept all voting A-shares and the dividend decision; gift letter bars sale outside the family** | **negative basis 11.5 M above the gift's value of 9 M** | **caught** |

- **What the rulings weigh (not a rule):** the purpose test is objective,
  so what counts is what the transaction does. The rulings weigh together:
  whether control and real value pass to the heirs, the size of the tax
  effect next to the value given, the giver's age, the heir's own business,
  and restrictions on the recipient. No single factor decides. BFU 8/18 let
  the gift stand although the giver stayed the largest owner, so handing over
  control is not a necessary condition. BFU 8/2023 shows how retained
  control, restricted disposal and a large tax effect can count together:
  "Det skjer ingen overføring av kontrollen over selskapet". Measures across
  rulings are not comparable (asset estimates, share values, latent tax at
  different rates), so no value ratio should be read across them. Corrected
  after Sophie's review; my first summary called this a clean line.
- **A guard against a trick (text, BFU 20/2021):** each transfer is judged
  on its own, otherwise taxpayers could "henge aksjer med negativ
  inngangsverdi og lav eller ingen reell verdi, på gaveoverføringer av andre
  aksjer".
- **Caveat:** each ruling binds only on its own facts, and the directorate
  says earlier rulings do not settle later ones ("Det må alltid foretas en
  konkret vurdering").
- **Model:** not modelled. A good candidate for a checklist rather than a
  calculation: the factors above are the checklist.

## Refusals: closed holes and the line

### R1. Loans from the company to the owner (closed 7 October 2015)
- **Measured (text, same proposition, 5.1.3):** loans to personal owners
  from companies with fewer than six owners rose from 6,7 mrd. kroner in
  2006 to 22,1 mrd. kroner in 2013 (figures found by Sophie).
- **The move, in the government's words:** "Lån fra selskap til personlig
  aksjonær har økt betydelig etter innføringen av aksjonærmodellen ...
  Ved å ta opp lån kan aksjonæren få tilgang på midlene til private formål
  uten å ta ut utbytte." (Prop. 1 LS (2015–2016), 5.1.1, p. 75.)
- **Closed:** loans "tas opp 7. oktober 2015 eller senere" are dividends
  (§ 10-11 (4)). Revenue estimate "om lag 600 mill. kroner påløpt".
- **Exception (text, Skatteetaten):** loans under 100 000 kr repaid within
  60 days.
- **Routed round, and closed again (11 May 2016):** the rule caught direct
  owners, so the gap was owning the shares through a partnership. Prop. 121
  LS (2015–2016) extends it to indirect ownership "med verknad frå og med
  11. mai 2016", seven months after the first closure.

### R2. Lending to your own company for interest (extra charge since 2006)
- **Source (text):** § 5-22. Interest on a loan from a person to an AS (or
  similar company) bears ordinary interest tax, "i tillegg" an extra charge:
  the interest, "reduseres med mottakerens skattesats for alminnelig inntekt
  før det gjøres fradrag for skjerming", is "oppjusteres med 1,72". It applies
  to qualifying loans from any person to such a company, not only owners
  lending to their own AS. Added by law of 10 Dec 2004 no. 77, "f o m
  inntektsåret 2006", the year the shareholder model began.
- **What it removed:** the advantage of taking profit out as interest rather
  than dividend. (Wording corrected after Sophie's review: it is an extra
  charge on top of ordinary interest tax, not a flat dividend rate.)

### R3. Paying dividends early ahead of a rate rise (blocked 6 October 2022)
- **Source (text):** Prop. 1 LS (2022–2023): the higher uplift applies "fra
  tidspunktet for fremleggelsen av denne proposisjonen ... fra og med
  6. oktober 2022".
- Not a hole but a rush, blocked by dating the rise to budget day.

### R4. Private consumption through the company
- **The move, in the government's words:** "selskapet kjøper eiendeler eller
  tjenester som eier benytter privat ... Problemstillingen er særlig aktuell
  for selskap med få eiere." It covers housing, cabins, boats, planes and
  helicopters. Unreported, it escapes both company tax and dividend tax.
  Private consumption in closely held companies "ser ut til å ha økt
  betraktelig etter skattereformen i 2006" (NOU 2014: 13, citing
  Alstadsæter et al. 2014). (Prop. 1 LS (2022–2023), ch. 24.)
- **The line:** private use of company assets is taxed as dividend, and the
  company is taxed on the withdrawal. **Not reporting it is evasion, not
  planning.** This is a refusal, never a lever.
- **Open problem:** a Danish-style flat-rate rule was proposed in May 2022,
  postponed, and has not been put to the Storting (secondary: Nordea,
  Revisorforeningen; the act has no such rule as of today). The government's
  own words: controls under current rules are "ikke tilstrekkelig".

### R5. The housing-cooperative merger, "flertrinnsmodellen" (closed 15 Oct 2025)
- **Source (text):** § 11-2 (4), added by law of 22 Dec 2025 no. 119, "med
  virkning fra 15 okt 2025". The move: a property company founds a housing
  cooperative and merges into it so that the gain on flats and plots is not
  taxed (regjeringen.no press release, 15 Oct 2025).
- **Scale:** property companies. Not a small-company move.

### R6. The general anti-avoidance rule
- **Source (text):** § 13-2 (2): a transaction whose main purpose was a tax
  advantage and which, "etter en totalvurdering", cannot be the basis of
  taxation. (3) lists the factors: business value beyond tax, size of the
  advantage, an unnecessary route to the economic aim, use of rules against
  their purpose.
- **The test is objective (text):** the purpose is judged from the probable
  effects at the time of the transaction, and the taxpayer's own account of
  their purpose has no special weight (Finansdepartementet, tolkningsuttalelse
  1.4.2020).
- **What this means for the engine:** every combination it finds has to be
  checked against this rule, and the check is a judgement.

### R7. Buying a paid-in capital position (rules unchanged, arrangements contested)
- **Source (text):** Finansdepartementet, høringsnotat "Endringer i reglene
  om skattemessig innbetalt kapital", 15.10.2025, sak 25/5850, 2.2.2–2.2.3.
- **Why it exists:** the paid-in capital position follows each share when
  it is sold, whatever the buyer paid (the "aksje-for-aksje-prinsippet").
- **The move, in the ministry's words:**
  1. "Aksjonærer som kjøper aksjer med høy innbetalt kapital til en pris som
     er lavere enn aksjenes innbetalte kapital, vil få høyere skattemessig
     innbetalt kapital enn inngangsverdi".
  2. Transactions "for eksempel en fusjon og en etterfølgende aksjespleis"
     then "overføre" the high paid-in capital to the buyer's other shares.
  3. Large retained earnings are paid out tax-free as repayment; the basis
     goes negative.
  4. The shares are never sold, or are given "til et aksjeselskap som er
     eiet av aksjonærens arvinger". A gift is not a sale; under the
     participation exemption the receiving company's later sale is not
     taxed either.
- **Effect:** where the anti-avoidance rule does not bite, this is "ikke en
  tidfestingsfordel, men en endelig unngåelse av skatten".
- **Related rulings:** the step where shares with a negative basis are given
  to an heir's holding company has comparable published rulings that split:
  BFU 8/2023 (§ 13-2 applies); BFU 20/2021, 12/2022 and 9/2023 (it does not).
  They concern negative-basis gifts generally, not each the purchased
  paid-in-capital pattern above. What they weigh is under L12.
- **Size:** "omfanget av skattemessige tilpasninger har vært økende";
  "omtvistet beløp i de pågående omgåelsessakene totalt er om lag 10 mrd.
  kroner".
- **Status (text, Prop. 1 LS (2026–2027), ch. 16):** "fortsatt til
  vurdering i departementet. Det foreslås derfor ikke endringer med virkning
  fra 1. januar 2027". The anti-avoidance rule "kan anvendes ved
  skattemotiverte tilpasninger", citing Borgarting lagmannsrett 24 Nov 2025
  (LB-2024-93254), "som nå er rettskraftig". NOU 2026: 9 supports changing
  the rules without choosing an alternative.
- **Read the 10 billion carefully:** it is the amount disputed across
  pending anti-avoidance cases involving paid-in capital, as the
  consultation reported. It is not tax lost, and not one lawful arrangement.
- **Scale:** a wealthy owner's move. It needs a seller with suitable shares,
  merger engineering and readiness to litigate.
- **The engine refuses it.** Listed because it shows what the field looks
  like at the top, in numbers.

### R8. FIFO expressly extended to gifts (effective 13 May 2011)
- **Source (text):** Prop. 116 LS (2010–2011), ch. 6 "FIFU-prinsippet og
  gåver", tilråding 13. mai 2011; skatteloven § 10-36 first paragraph.
- **The rule:** shares bought first count as sold first (FIFO). Before the
  1992 reform owners could choose, and "mange valte å realisere aksjane med
  høgast inngangsverdi først", building up untaxed reserves.
- **The gap:** § 10-36 spoke of "realisasjon", and a gift is not a
  realisation (§ 9-2 third paragraph). The ministry already read FIFO as
  covering gifts (statement of 9 March 2006), so that "ein givar ikkje kan
  velje å bli sittande igjen med dei aksjane som har lågast inngangsverdi",
  but "ein nyleg avsagt underrettsdom" held this lacked a statutory basis.
- **The change:** the law now says so expressly ("Dette gjelder tilsvarende
  når aksjer overføres som gave"), act 24 June 2011 no. 23, "straks med
  verknad frå og med 13. mai 2011". The ministry expected no "monalege administrative eller
  økonomiske verknader".
- **For a small company:** relevant to any family handover of shares bought
  in several lots (L12). It is a line, not a lever: among shares of the
  same class in one company, the oldest go first.
- **Fingerprint note:** a gap opened by a court, not by planners. The
  application date marks a clarification, which is why Sophie's rule holds:
  the proposition, not the date, says what kind of change it was.

### R9. Reshuffling a partnership's portfolio before selling the stake (closed 13 May 2011)
- **Source (text):** Prop. 116 LS (2010–2011), ch. 4; skatteloven § 2-38
  third paragraph (e) and (f).
- **The rule before (ministry's account, Prop. 116 LS § 4.2; original clause
  in act 17 June 2005 no. 74):** measured at the time of sale only. When a
  company sells its stake in a partnership, the whole gain is exempt and no loss deductible if at least 90 % of the
  partnership's shares qualify for the exemption at the time of sale;
  above 10 % non-qualifying, the whole gain is taxed and the loss deductible.
- **The move, in the ministry's words:** "Ved å justere aksjeporteføljen i
  det deltakarlikna selskapet rett før salet av eigardelen, vil seljar kunne
  tilpasse seg inn i eller ut av fritaksmetoden, utifrå ei vurdering av om
  eigardelen kjem til å bli selt med gevinst eller tap."
- **The change (act 24 June 2011 no. 23, from 13 May 2011):** a gain loses
  the exemption if non-qualifying holdings exceeded 10 % of value "på noe
  tidspunkt de to siste årene"; a loss is deductible only if they exceeded
  10 % "i en periode på to år ... sammenhengende". A last-minute switch no
  longer does the work. The sources establish the opportunity and the
  response; how often it was used is open.
- **Who could use it:** specialist, dependent on structure and influence
  (Sophie's wording). The seller needs a corporate stake, an underlying
  portfolio near the 10 % line, and enough influence over the partnership to
  change that portfolio. A small investment firm could meet those
  conditions; how common the structure is among small firms is open.
- **Window note (for W1):** Meld. St. 11 (2010–2011), *Evaluering av
  skattereformen 2006*, tilråding 1 April 2011, named the exact last-minute
  move in § 9.6: a dated public disclosure 42 days before the 13 May cutoff.
  It says nothing about when planners first knew.

### R10. Hollowing out a treaty subsidiary, then deducting the loss (closed 12 Oct 2017)
- **Source (text):** Prop. 1 LS (2017–2018), ch. 13 "Begrense muligheten for
  tapsfradrag når utbytte er skattefritt etter skatteavtale"; skatteloven
  § 10-32 (4), act 19 Dec 2017 no. 121, "med virkning fra 12 okt 2017".
- **Why it existed:** some treaties exempt dividends in Norway while leaving
  Norway the right to tax gains; under ordinary Norwegian rules (§ 10-31
  second paragraph) a loss on the same shares is then deductible, which the
  ministry calls "symmetri". The
  ministry's case is Singapore (art. 24 (2) (c), at least 25 % ownership).
  Where Singapore counts as a low-tax country the participation exemption
  does not apply, so the treaty gives "en asymmetrisk skattemessig behandling
  (dvs. at inntekter ofte er skattefrie mens det fortsatt gis fradrag for
  eventuelle tap)".
- **The move, as the ministry describes it:** a Norwegian company buys a
  Singapore company and "senere tar ut kapitalen i selskapet i form av
  utbytte som er skattefritt etter skatteavtalen". It need not write down its
  cost of the shares, so a later sale gives "et betydelig tap på aksjene uten
  å ha hatt et reelt tap", set against other Norwegian income. Its example:
  buy at 100, receive 90 tax-free, sell for 10, deduct 90.
- **Who saw it:** "De siste årene har Skatteetaten sett eksempel på
  tilpasning". Detected in practice, not first named in a white paper.
- **The change:** "et beregnet tap ved realisasjon reduseres med mottatt
  utbytte de siste ti år": treaty-exempt dividends on the shares sold,
  received in the shareholder's ownership within the preceding ten years.
  Gains are untouched. The ministry says it "vil også kunne treffe mer
  reelle tapssituasjoner": real losses can be cut too. The ten years are an
  administrative limit; for an idle company held past them, the ministry
  pointed to the general anti-avoidance doctrine (in 2017 unwritten;
  codified as § 13-2 from 2020). The observed cases establish use; they do
  not establish that the arrangement would have survived a challenge.
- **Who could use it:** cross-border, dependent on the investment and on
  the ability to use the deduction (Sophie's wording). The clause needs at
  least 25 % of share capital and equivalent voting control, with no size
  floor: a small Norwegian company could hold such a stake in a small
  venture abroad. Whether it can take a distribution and use the loss
  depends on its rights, the sums and its Norwegian taxable income. Not a
  scale-only advantage; specialist. "Forslaget antas derfor ikke å ha store
  provenyvirkninger."
- **Method note:** ch. 13.5 gives the reason for the budget-day date in the
  ministry's own words: "man ønsker å stoppe at denne type tilpasninger kan
  skje frem mot vedtakelsen av lovendringen i Stortinget". That is the
  premise of the fingerprint method, stated by its source.

## Walls: where public information stops

Each wall is described as precisely as I could establish it, with what is
confirmed and what is not.

### W1. A likely wall: planners know first
Loans to owners grew from 6,7 to 22,1 mrd. kroner (2006–2013) before the
2015 rule. That documents a long window; it does not date when advisers
first knew. And a catalogue built from closure documents will find
descriptions dated at closure, so this wall is a likely reading, not a
finding. **The fingerprint method maps closed boundaries; it cannot see open
arrangements.** Those appear in consultations (L1, L8, R7) or not at all.

One dated counterexample to a long window: R9's move was named publicly in
a white paper on 1 April 2011 and closed 42 days later. That measures the
gap between public naming and closure, not between planners' knowledge and
closure; it shows the window can be short once the ministry writes it down.

### W2. Where the line runs is decided case by case
The line between planning and avoidance (§ 13-2) and between market and
non-market terms (§ 13-1, "fastsettelse ved skjønn") is a judgement. What
settles it is practice: audits, settlements, complaints, rulings.

### W3. Which practice is public
- **Confirmed:** lovdata.no is free and includes "høyesteretts- og
  lagmannsrettsavgjørelser og et mindre utvalg avgjørelser fra tingretten"
  (pro.lovdata.no). So only a smaller selection of district-court
  judgments is free.
  Lovdata Pro is a paid subscription; the price is not on the page.
- **Confirmed:** Skatteetaten publishes binding advance rulings and
  Skatteklagenemnda decisions in searchable lists.
- **Not confirmed:** whether all rulings and decisions are published, or a
  selection. The pages do not say. The statutory rule has not been read.
- **Not confirmed:** access terms for *Utvalg fra skatteforvaltningen* and
  the journal *Skatterett*, the main secondary literature.
- **Unknowable from outside:** audits that end in a settled correction and
  are never appealed. Skatteetaten reports them only in aggregate
  ("betydelige beløp i uoppgitte inntekter").

### W3b. The line exists, but is scattered across rulings
L12 shows the pattern: the same kind of gift was caught once and let
through four times. Each ruling is public and readable. What was scarce was
the side-by-side reading: five rulings, the factors each weighed, one table.
That took an afternoon here. **This wall turned out to be thin.** It is
mostly the cost of reading many long documents and comparing them, which is
exactly the cost an open corpus removes. The limit is that each ruling binds
only on its own facts.

### W4. Enforcement intensity
A lawful arrangement and an evasive one can look identical on paper; what
differs is whether it is reported. How often each kind is checked is
published only as totals (1 211 extended audits with added tax in 2025,
Skatteetaten annual report, **secondary**). An adviser's sense of where
audits land comes from experience, not from any document.

---

## Next

- Match the remaining strong boundaries, in Sophie's order for a 1–20
  person AS. Done: 13 May 2011 (R8, R9), 12 Oct 2017 (R10), 26 Dec 2004 and
  8 Oct 2005 (relief, a control; see the method table). Next: 12 Oct 2021
  (§ 5-14, options), then the § 10-70 exit-tax cutoffs of 2022/2024. For
  each: the clause before and after, the act and subsection, and the
  proposition's reason, before using the word closure.
- Read NOU 2026: 9, the 2026 tax commission.
- Read NOU 2014: 13 § 11.2 and NOU 2022: 20 for their catalogues of
  adaptations: the government's own map.
- Turn L8 (company car) and L2 (pension) into rules.
