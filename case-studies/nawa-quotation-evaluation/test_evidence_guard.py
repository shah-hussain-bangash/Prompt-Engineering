"""Synthetic source and proposal tests authored for the evidence gate."""
import unittest

from evidence_guard import guard


def entry(value, page, quote):
    return {"value": value, "page": page, "quote": quote}


class EvidenceGuardTests(unittest.TestCase):
    def setUp(self):
        self.pages = [
            {"page": 1, "text": "Currency: USD\nالمبلغ الصافي: ١٬٢٣٤٫٥٠"},
            {"page": 3, "text": "VAT amount: 12.34\nالإجمالي: ١٢٤٦٫٨٤\nDelivery estimate: 12.34"},
        ]
        self.proposal = {"fields": {
            "currency": entry("USD", 1, "Currency: USD"),
            "subtotal": entry("1234.50", 1, "المبلغ الصافي: ١٬٢٣٤٫٥٠"),
            "vat": entry("12.34", 3, "VAT amount: 12.34"),
            "total": entry("1246.84", 3, "الإجمالي: ١٢٤٦٫٨٤"),
        }, "needs_review": []}

    def test_literal_citations_and_arabic_normalization(self):
        self.assertEqual(guard(self.pages, self.proposal), (self.proposal, {}))

    def test_absent_vat_cannot_be_inferred_from_total(self):
        self.pages[1]["text"] = self.pages[1]["text"].split("\n", 1)[1]
        draft, reasons = guard(self.pages, self.proposal)
        self.assertIsNone(draft["fields"]["vat"])
        self.assertEqual(draft["needs_review"], ["missing_vat"])
        self.assertEqual(reasons["vat"], "no_recognized_source_field")

    def test_wrong_page_and_partial_quote(self):
        for bad in (entry("12.34", 1, "VAT amount: 12.34"), entry("12.34", 3, "12.34")):
            with self.subTest(bad=bad):
                self.proposal["fields"]["vat"] = bad
                draft, reasons = guard(self.pages, self.proposal)
                self.assertIsNone(draft["fields"]["vat"])
                self.assertEqual(reasons["vat"], "no_exact_cited_source_line")

    def test_right_page_wrong_field_label(self):
        self.proposal["fields"]["vat"] = entry("1246.84", 3, "الإجمالي: ١٢٤٦٫٨٤")
        self.assertEqual(guard(self.pages, self.proposal)[1]["vat"], "wrong_source_field")

    def test_right_citation_wrong_value(self):
        self.proposal["fields"]["vat"]["value"] = "12.35"
        self.assertEqual(guard(self.pages, self.proposal)[1]["vat"], "source_value_mismatch")

    def test_conflicting_explicit_values_go_to_review(self):
        self.pages[1]["text"] += "\nVAT charged: 13.00"
        draft, reasons = guard(self.pages, self.proposal)
        self.assertEqual(reasons["vat"], "conflicting_source_values")
        self.assertIsNone(draft["fields"]["vat"])

    def test_zero_is_present_and_unsupported_model_flags_are_recomputed(self):
        self.pages[1]["text"] = "VAT amount: 0.00\nالإجمالي: ١٢٣٤٫٥٠"
        self.proposal["fields"].update(vat=entry("0.00", 3, "VAT amount: 0.00"),
                                      total=entry("1234.50", 3, "الإجمالي: ١٢٣٤٫٥٠"))
        self.proposal["needs_review"] = ["missing_vat"]
        draft, reasons = guard(self.pages, self.proposal)
        self.assertFalse(reasons)
        self.assertEqual(draft["fields"]["vat"]["value"], "0.00")
        self.assertEqual(draft["needs_review"], [])

    def test_inconsistent_total_gets_flag_without_rewriting_source_values(self):
        self.pages[1]["text"] = self.pages[1]["text"].replace("١٢٤٦٫٨٤", "١٢٤٧٫٠٠")
        self.proposal["fields"]["total"] = entry("1247.00", 3, "الإجمالي: ١٢٤٧٫٠٠")
        draft, reasons = guard(self.pages, self.proposal)
        self.assertFalse(reasons)
        self.assertEqual(draft["fields"]["total"]["value"], "1247.00")
        self.assertEqual(draft["needs_review"], ["inconsistent_total"])

    def test_invalid_response_and_ambiguous_page_map(self):
        draft, reasons = guard(self.pages, None)
        self.assertTrue(all(field is None for field in draft["fields"].values()))
        self.assertEqual(set(reasons.values()), {"invalid_model_response"})
        with self.assertRaisesRegex(ValueError, "unique positive"):
            guard(self.pages + [self.pages[0]], self.proposal)


if __name__ == "__main__":
    unittest.main()
