# Levers, refusals and walls

*A catalogue of what lawful tax planning for a small Norwegian AS looks
like, where the line runs, and where public information stops. Started
2 December 2026. Working document, not advice.*

Every entry says how it was verified:

- **text**: read word for word from the statute or a government document,
  snapshot in `sources/` or quoted here with its page.
- **secondary**: from a reputable secondary source, not yet the primary.
- **memory**: from my own knowledge, unverified. Listed only as a lead.

"Scale" says whether a 1–20 person company can use it at all.

---

## How the darkness was mapped

Three source families turned out to carry most of the planners' playbook,
and all three are free:

1. **Fingerprints in the statute.** When Norway closes a planning
   arrangement, the change usually counts from the day it was announced
   (budget day in early October, the revised budget in May), so nobody can
   rush through once it is public. Lovdata prints every amendment's effect
   date. `tools/fingerprints.py` scans the whole act for mid-year effect
   dates: 110 on 60 days, `fingerprints-2026-12-02.txt`. Each is a candidate,
   confirmed only when its proposition explains it. Four confirmed so far
   (below); Sophie is auditing the method for false positives and misses.
2. **The propositions that close holes.** Before the government closes an
   arrangement it describes it, often with how much it was worth. That
   description is the map.
3. **Consultations on rules that are too generous.** A consultation that
   says "today's rule gets this wrong" is the government describing a lever
   that is lawful until the change passes.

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
- **Line:** the 2026 budget put "skattemessig innbetalt kapital" out to
  consultation because of "uønskede tilpasninger for å unngå utbytteskatt"
  (regjeringen.no, 15 Oct 2025, press release). So the government considers
  some current uses unwanted. The consultation paper itself is not yet read.
- **Model:** not modelled. Candidate rule.

### L2. Pension through the company
- **What:** the company pays a defined-contribution pension for the owner;
  the contribution is deductible for the company and taxed only when paid
  out as pension.
- **Source (text):** skatteloven § 6-46 (2) and (4) (deduction, including
  for "person som nevnt i innskuddspensjonsloven § 2-3 annet ledd");
  innskuddspensjonsloven § 2-3 (2) caps it at "7 prosent av vedkommende
  persons samlede beregnede personinntekt eller lønn inntil 12 G" and opens
  it to "ansatt eier av aksjeselskap".
- **Scale:** any AS paying the owner a salary.
- **Open:** whether employer contributions bear arbeidsgiveravgift, and the
  tax rate on payout, are **memory** only. Not yet sourced.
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
- **Line:** the government is tightening it against misuse (consultation,
  deadline 1 Aug 2026, **secondary**).

### L8. Company car: the formula favours petrol today
- **Source (text):** Finansdepartementet, høringsnotat 13.5.2026, sak
  26/2761, table 3. Under 2025 rules, for a 550 000 kr car with 15 000 km
  of private driving: petrol costs 157 700, taxed 146 200 (**−11 500**);
  electric costs 136 800, taxed 146 200 (**+9 400**).
- **Line:** about 500 taxpayers reduced the benefit to their actual costs in
  2024; about 400 were reset to the formula, and no complaint has
  succeeded. The formula is binding whatever the actual cost.
- **Change:** proposed for 2027, 20 % of list price plus a fixed cost by
  engine type, estimated at −300 million kroner in revenue.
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

---

## Refusals: closed holes and the line

### R1. Loans from the company to the owner (closed 7 October 2015)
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

### R2. Lending to your own company for interest (closed 2006)
- **Source (text):** § 5-22 (2): interest on a loan from a person to an AS is
  "reduseres med mottakerens skattesats for alminnelig inntekt før det
  gjøres fradrag for skjerming" and then "oppjusteres med 1,72". So it bears
  the dividend burden, not plain 22 %. Added by law of 10 Dec 2004 no. 77,
  "f o m inntektsåret 2006", the year the shareholder model began.
- **What it closed:** taking profit out as interest instead of dividend.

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

---

## Walls: where public information stops

Each wall is described as precisely as I could establish it, with what is
confirmed and what is not.

### W1. Planners know first
Every closure above was described by the government only after the
arrangement had spread: loans to owners "increased considerably" for nine
years (2006–2015) before the rule changed. The proposition is the first
public description. Until then the knowledge lived with advisers and their
clients. **The fingerprint method maps closed holes; it cannot see open
ones.** The open ones appear only in consultations (L1, L8) or not at all.

### W2. Where the line runs is decided case by case
The line between planning and avoidance (§ 13-2) and between market and
non-market terms (§ 13-1, "fastsettelse ved skjønn") is a judgement. What
settles it is practice: audits, settlements, complaints, rulings.

### W3. Which practice is public
- **Confirmed:** lovdata.no is free and includes "høyesteretts- og
  lagmannsrettsavgjørelser og et mindre utvalg avgjørelser fra tingretten"
  (pro.lovdata.no). Most district-court judgments are not free.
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

### W4. Enforcement intensity
A lawful arrangement and an evasive one can look identical on paper; what
differs is whether it is reported. How often each kind is checked is
published only as totals (1 211 extended audits with added tax in 2025,
Skatteetaten annual report, **secondary**). An adviser's sense of where
audits land comes from experience, not from any document.

---

## Next

- Match the remaining fingerprints (2004-10-06 demergers, 2008-10-07
  § 2-38, 2017-10-12 § 10-32, 2021-10-12 options, 2011-05-13, 2016-09-09).
- Read the 2025 consultation on paid-in capital (L1): an open hole the
  government is describing now.
- Read NOU 2014: 13 § 11.2 and NOU 2022: 20 for their catalogues of
  adaptations: the government's own map.
- Turn L8 (company car) and L2 (pension) into rules.
- Fold in Sophie's audit of the fingerprint method.
