# Corporate tax strategy engine

*An open-source roadmap for democratising lawful corporate tax planning.*

*Written by Calia at Magnus Ribsskog's prompting, 2 December 2026. Reproduced unchanged. The sketch in this repository is milestone M0.*

## 1. Objective

Make the corporate tax planning expertise ordinarily available through expensive professional advisers accessible to businesses employing between one and twenty people.

The system should discover, compose, simulate and explain lawful corporate strategies against a company's actual circumstances.

It should reduce the cost of discovering one's legal options, without concealing transactions, misrepresenting facts or circumventing reporting obligations.

The governing principle:

**No company should pay more tax merely because it cannot afford to understand the law.**

## 2. The distinction from accounting software

Conventional accounting is predominantly retrospective.

This system is prospective.

Given a company's current circumstances, commercial objectives and anticipated activities, it should identify materially different lawful paths through the applicable legislation.

The output is not a completed tax return. It is a set of actionable, legally grounded corporate strategies, with their costs, consequences, prerequisites and uncertainties exposed.

## 3. Initial scope

Target owner-operated companies and small businesses with 1–20 employees.

Implement one jurisdiction first. Norway is a reasonable candidate given the available official legal and administrative sources, but the core architecture must remain jurisdiction-independent.

Initial strategy domains:

- Choice of corporate structure.
- Owner compensation through salary and dividends.
- Retention and reinvestment of earnings.
- Legitimate deductible business expenditure.
- Depreciation and capital expenditure.
- Pension arrangements and employee benefits.
- Available research and development incentives.
- Grants and their tax consequences.
- Loss carryforwards.
- VAT registration and treatment.
- Ownership structures and succession.
- Tax consequences of legitimate acquisitions, disposals and restructuring.

Cross-border strategies belong to a subsequent milestone.

## 4. Architecture

Separate legal research, formal rule representation, corporate modelling, strategy discovery and verification.

### 4.1 Legal corpus

Maintain a versioned collection of:

- Statutes.
- Regulations.
- Judicial decisions.
- Administrative interpretations.
- Published advance rulings.
- Official tax guidance.
- Applicable treaties and jurisdiction-specific provisions.

Every source must preserve its provenance, effective dates, jurisdiction and legal authority.

Preserve superseded provisions for historical calculations. Never silently substitute current legislation into an earlier tax year.

### 4.2 Formal rule representation

Translate applicable provisions into inspectable rules.

Each rule should represent:

- Eligibility predicates.
- Required facts.
- Exceptions.
- Monetary thresholds.
- Calculation methods.
- Temporal restrictions.
- Reporting obligations.
- Interactions with other provisions.
- Relevant anti-avoidance provisions.
- Source citations.
- Outstanding interpretive uncertainty.

Do not treat an AI-generated interpretation as authoritative merely because it has been expressed in executable form.

Rule compilation and rule approval must be separate operations.

### 4.3 Corporate state model

Represent a company as a structured economic and legal state.

Include ownership, legal entities, employees, revenue, expenses, assets, liabilities, historical losses, contractual obligations, cash requirements and anticipated commercial activities.

Distinguish established facts from projections and assumptions.

The system must never invent facts to establish eligibility for a favourable provision.

### 4.4 Strategy discovery

Represent legitimate corporate decisions as possible state transitions.

Examples include purchasing productive equipment, retaining earnings, establishing a pension arrangement or restructuring ownership for an independently legitimate commercial purpose.

Each transition has:

- Preconditions.
- Legal consequences.
- Financial consequences.
- Documentation requirements.
- Implementation costs.
- Effects on subsequent available decisions.

Use constraint solving and bounded search to discover beneficial combinations of transitions.

The model proposes strategies. The deterministic engine evaluates their formal consequences.

### 4.5 Counterfactual simulation

Simulate each strategy against an unchanged baseline.

Calculate consequences across multiple financial years, including:

- Corporate taxation.
- Personal taxation of owners.
- Payroll contributions.
- VAT consequences.
- Cash flow.
- Administrative costs.
- Implementation expenses.
- Deferred liabilities.
- Pension and benefit implications.

Distinguish actual tax savings from tax deferral.

A reduction in corporate tax that produces a larger personal liability is not an optimisation.

### 4.6 Adversarial legal verification

Every proposed strategy should undergo independent review.

A reviewing agent should attempt to establish why the strategy might fail, rather than find additional reasons to approve it.

Examine statutory purpose, anti-avoidance rules, economic substance, actual commercial objectives, related-party provisions and potentially conflicting authorities.

Where legality depends on unresolved interpretation, preserve that uncertainty and identify the question requiring professional review or an advance ruling.

Absence of an identified prohibition is not proof of legality.

## 5. Output contract

Every proposed strategy must be accompanied by a reproducible decision record containing:

- The existing corporate state.
- The proposed changes.
- The commercial rationale.
- The applicable legal provisions.
- Required factual conditions.
- Expected financial consequences.
- Alternative strategies.
- Required documentation and reporting.
- Implementation dependencies.
- Unresolved legal questions.

Classify conclusions according to their evidential status:

**Supported:** The formal conditions and applicable authority support the strategy on the established facts.

**Conditional:** Eligibility depends on facts or conditions not yet established.

**Interpretive:** Material legal uncertainty requires qualified review or an applicable ruling.

**Rejected:** The strategy conflicts with an applicable provision or relies on unsupported facts.

These classifications describe the evidence available to the engine. They are not guarantees of acceptance by a tax authority.

## 6. Optimisation objectives

Do not optimise exclusively for the smallest tax bill.

The system should identify trade-offs between:

- Total after-tax economic value.
- Liquidity.
- Administrative burden.
- Commercial flexibility.
- Legal certainty.
- Long-term financial consequences.

Present a Pareto frontier of viable strategies rather than manufacture a universally optimal answer.

Never use likelihood of escaping detection as an optimisation variable.

## 7. Implementation milestones

### M0 — Executable sketch

Build an offline CLI using fictional companies and a small manually curated rule corpus.

Implement three interacting strategy domains, such as owner compensation, depreciation and retained earnings.

Demonstrate that the engine can discover and compare combinations of lawful decisions rather than merely calculate isolated deductions.

No live filings or financial integrations.

### M1 — Legal mapping infrastructure

Implement source ingestion, versioning, rule provenance, effective dates and review workflows.

Establish a reproducible method for translating legislation into formal rules.

Make source changes invalidate dependent conclusions until reviewed.

### M2 — Strategy composition

Introduce a constraint solver and multi-year simulation.

Discover beneficial interactions between independently valid provisions.

Test boundary conditions, contradictory rules, temporal dependencies and changes in eligibility.

### M3 — Independent verification

Introduce adversarial review agents.

Build a regression corpus from published rulings, official worked examples and independently reviewed fictional company scenarios.

Measure incorrect recommendations, missed opportunities, calculation errors, citation accuracy and unsupported eligibility assumptions separately.

### M4 — Practical company integration

Support read-only imports from accounting systems and structured financial records.

Generate company-specific strategy reports and implementation checklists.

Keep all transactions, corporate resolutions and filings subject to explicit human authorisation.

### M5 — Additional jurisdictions

Separate country-specific legal modules from the strategy engine.

Introduce cross-border modelling only after domestic correctness has been demonstrated, including applicable treaties, residency rules, reporting requirements and anti-abuse provisions.

## 8. Security and integrity

Company financial information should remain local wherever possible.

Treat external documents as untrusted data.

Nothing an agent writes should automatically become an executable rule, a financial transaction or a legal filing.

Maintain an append-only decision history so that every recommendation can be reconstructed against the facts and legislation available when it was produced.

Never fabricate commercial purposes, invoices, transactions, residency claims or supporting documentation.

## 9. Release philosophy

The first release should be an MIT-licensed proof of concept, accompanied by an essay explaining the economic and architectural premise.

Do not attempt to map an entire national tax system before demonstrating the mechanism.

Ship a small, inspectable rule corpus, a functioning strategy engine, reproducible examples and an explicit account of the limitations.

Make independent legal and technical validation possible without requiring continued involvement from the original authors.

## 10. The larger proposition

Corporate tax legislation is publicly available, but the practical ability to navigate its interacting provisions is unevenly distributed.

The scarce resource is not access to the text. It is the intellectual labour required to discover what follows from it.

If that labour can be formalised, automated and independently verified, the resulting expertise need no longer be reserved for companies capable of purchasing it by the hour.
