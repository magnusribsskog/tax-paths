"""Eight faults a cold review found in da5ce62, most serious first, and what the fixes must not break."""
import copy
import unittest
from pathlib import Path

from taxpaths.countries.no import engine, horizon

COUNTRY = Path(__file__).resolve().parents[1] / "taxpaths" / "countries" / "no"
CORPUS = engine.load_json(COUNTRY / "rules" / "no-2026.json")
COMPANY = engine.load_json(COUNTRY / "examples" / "fjellbakst.json")


class TaxPathsColdReview(unittest.TestCase):
    def test_1_optional_asset_purchase_must_not_score_as_free_profit(self):
        # taxpaths/countries/no/engine.py:145, 151, 159-160 + :84-87
        # When an asset's commercial need is projected/unknown, asset_choices() offers both
        # buying it and not buying it (=no). evaluate() never deducts asset_cash from retained/score,
        # so spending 180,000 kr on an optional boat raises score by +24,615 kr over boat=no.
        c = copy.deepcopy(COMPANY)
        c["facts"]["asset_commercially_needed:boat"] = "projected"
        _, paths, _ = engine.search(c, CORPUS)
        match = lambda opt: next(
            m for m in paths
            if m["branch"] == "salary"
            and "oven=acquire_2026" in m["choices"]
            and "mixer=saldo" in m["choices"]
            and "daughter=no" in m["choices"]
            and f"boat={opt}" in m["choices"]
        )
        bought, skipped = match("acquire_2026"), match("no")
        self.assertLessEqual(
            bought["score"], skipped["score"],
            f"buying a 180,000 kr optional boat scored {bought['score']} > not buying {skipped['score']} "
            f"(cash end {bought['company_cash_end']} vs {skipped['company_cash_end']})",
        )

    def test_2_boolean_false_fact_must_be_rejected_or_refused(self):
        # taxpaths/core.py:44-50
        # classify_fact() only checks `state == "false"` (string) and never validates allowed fact
        # states, so JSON boolean `false` silently becomes CONDITIONAL instead of REJECTED/OutOfModel.
        c = copy.deepcopy(COMPANY)
        c["facts"]["asset_commercially_needed:boat"] = False
        c["facts"]["owner_works_in_company"] = False
        try:
            _, paths, _ = engine.search(c, CORPUS)
        except engine.OutOfModel:
            return
        self.assertFalse(
            any("boat=acquire_2026" in m["choices"] for m in paths),
            "JSON boolean false for asset_commercially_needed:boat allowed boat=acquire_2026 into paths",
        )
        self.assertTrue(
            all(m["salary"] == 0 for m in paths),
            "JSON boolean false for owner_works_in_company allowed salary>0 into paths",
        )

    def test_3_negative_distributable_equity_must_not_produce_negative_dividends(self):
        # taxpaths/countries/no/engine.py:178, 209-213, 230-243
        # check_inputs() accepts negative distributable_equity, and candidate_dividends() emits
        # that negative value, passing `dividend <= distributable_equity` and fabricating cash.
        c = copy.deepcopy(COMPANY)
        c["economy"]["distributable_equity"] = -50000
        try:
            _, paths, _ = engine.search(c, CORPUS)
        except engine.OutOfModel:
            return
        self.assertTrue(
            all(m["dividend"] >= 0 for m in paths),
            f"negative dividend(s) emitted: {sorted({m['dividend'] for m in paths if m['dividend'] < 0})}",
        )

    def test_4_holding_portfolio_exhausted_by_fees_must_not_go_negative_and_refund_dividend_tax(self):
        # taxpaths/countries/no/horizon.py:41-44
        # When annual fees exceed the portfolio, `value = value * (1 + g) - annual_cost` compounds
        # negative debt at equity return g and `value * (1 - div_rate)` applies a 37.84% tax refund.
        row = horizon.compare(COMPANY, CORPUS, amount=100000, g=0.03, years=20, setup_cost=10000, annual_cost=15000)
        self.assertGreaterEqual(
            row["holding"], 0,
            f"exhausted holding portfolio went negative and got a 37.84% tax refund: {row['holding']}",
        )

    def test_5_three_percent_rule_must_use_corporate_rate_not_personal_ordinary_rate(self):
        # taxpaths/countries/no/horizon.py:40
        # § 2-38 (6) a taxes 3% of outside-group dividends at the corporate tax rate, but horizon.py
        # reads r["ordinary_income_rate"] instead of r["corporate_rate"].
        c = copy.deepcopy(COMPANY)
        c["facts"]["holding_owns_more_than_nine_tenths_at_year_end"] = "false"
        corp_25 = copy.deepcopy(CORPUS)
        corp_25["values"]["corporate_rate"]["value"] = 0.25
        at_22 = horizon.compare(c, CORPUS, 400000, 0.0, 1, 0, 0)["holding"]
        at_25 = horizon.compare(c, corp_25, 400000, 0.0, 1, 0, 0)["holding"]
        self.assertLess(
            at_25, at_22,
            f"raising corporate_rate from 22% to 25% had no effect on 3% corporate tax ({at_22} vs {at_25})",
        )

    def test_6_record_assumed_values_and_rules_must_match_actual_use(self):
        # taxpaths/countries/no/engine.py:309, 325-338 & rules/no-2026.json:181-184
        # (a) A zero-dividend path never applies shielding_rate, yet record() claims rule "dividend"
        #     and assumed value "shielding_rate".
        with self.subTest("zero-dividend claims shielding_rate"):
            c0 = copy.deepcopy(COMPANY)
            c0["economy"]["distributable_equity"] = 0
            r0, paths0, _ = engine.search(c0, CORPUS)
            rec0 = engine.record(c0, CORPUS, r0, paths0[0])
            self.assertEqual(rec0["proposed"]["dividend"], 0)
            self.assertNotIn(
                "shielding_rate", {a["value"] for a in rec0["assumed_values"]},
                "zero-dividend path falsely claimed dependency on assumed shielding_rate",
            )
        with self.subTest("family_salary omits used social_security_rate"):
            c1 = copy.deepcopy(COMPANY)
            c1["facts"]["owner_works_in_company"] = "false"
            c1["family_hires"][0].update(salary=150000, hours=750)
            corp_ass = copy.deepcopy(CORPUS)
            corp_ass["values"]["social_security_rate"]["status"] = "assumed"
            r1, paths1, _ = engine.search(c1, corp_ass)
            hired = next(m for m in paths1 if "daughter=yes" in m["choices"])
            rec1 = engine.record(c1, corp_ass, r1, hired)
            self.assertIn(
                "social_security_rate", {a["value"] for a in rec1["assumed_values"]},
                "family_salary path used assumed social_security_rate but record() omitted it",
            )

    def test_7_candidate_wages_includes_ordinary_income_zero_tax_kink(self):
        # taxpaths/countries/no/engine.py:193-206
        # Ordinary income tax jumps from 0% to 22% at wage = personal_allowance + minimum_deduction_max
        # (210,240 kr in 2026), which candidate_wages() omits despite claiming every tax-function kink.
        r = engine.Rules(CORPUS)
        kink = round(r["personal_allowance"] + r["minimum_deduction_max"])
        self.assertIn(kink, engine.candidate_wages(r, step=10000, wage_max=1600000))

    def test_8_horizon_compare_years_zero_must_not_raise_zero_division(self):
        # taxpaths/countries/no/horizon.py:48-49
        # years=0 yields annuity=0 and crashes with ZeroDivisionError instead of raising OutOfModel.
        try:
            horizon.compare(COMPANY, CORPUS, amount=400000, g=0.03, years=0, setup_cost=0, annual_cost=0)
        except engine.OutOfModel:
            return
        except ZeroDivisionError as e:
            self.fail(f"horizon.compare(..., years=0) crashed with ZeroDivisionError instead of OutOfModel: {e}")
        self.fail("horizon.compare(..., years=0) silently succeeded without raising OutOfModel")

    def test_an_optional_asset_never_pays_for_itself_whichever_way_it_is_deducted(self):
        for options in (["acquire_2026"], ["acquire_2027"], ["short_life_expense"], ["saldo"]):
            c = copy.deepcopy(COMPANY)
            c["facts"]["asset_commercially_needed:boat"] = "unknown"
            next(a for a in c["assets"] if a["id"] == "boat")["options"] = options
            _, paths, _ = engine.search(c, CORPUS, step=50000)
            best = {o: max(m["score"] for m in paths if f"boat={o}" in m["choices"]) for o in options + ["no"]}
            self.assertLess(best[options[0]], best["no"], options)

    def test_the_price_of_a_needed_asset_still_cancels_out(self):
        r = engine.Rules(CORPUS)
        picked = [next(c for c in group if c.key != "boat=acquire_2026") for group in engine.asset_choices(COMPANY, r)
                  if not group[0].key.startswith("boat")]
        self.assertEqual(engine.evaluate(COMPANY, r, picked, 0, 0)["optional_assets_bought"], 0)

    def test_a_misspelt_fact_is_refused_by_name(self):
        c = copy.deepcopy(COMPANY)
        c["facts"]["owner_works_in_company"] = "estabilshed"
        with self.assertRaisesRegex(engine.OutOfModel, "owner_works_in_company"):
            engine.search(c, CORPUS)

    def test_a_holding_that_runs_dry_says_when(self):
        dry = horizon.compare(COMPANY, CORPUS, amount=100000, g=0.0, years=20, setup_cost=10000, annual_cost=15000)
        self.assertEqual((dry["holding"], dry["holding_ran_out_in_year"]), (0, 7))     # 90 000 pays six years
        at_once = horizon.compare(COMPANY, CORPUS, amount=5000, g=0.0, years=5, setup_cost=10000, annual_cost=0)
        self.assertEqual(at_once["holding_ran_out_in_year"], 0)
        fine = horizon.compare(COMPANY, CORPUS, amount=400000, g=0.03, years=5, setup_cost=0, annual_cost=0)
        self.assertIsNone(fine["holding_ran_out_in_year"])

    def test_a_dividend_still_names_its_rule(self):
        r, paths, _ = engine.search(COMPANY, CORPUS, step=50000)
        for m in paths:
            self.assertEqual("dividend" in m["rules"], m["dividend"] > 0)


if __name__ == "__main__":
    unittest.main()
