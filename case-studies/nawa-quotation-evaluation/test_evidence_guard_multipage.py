"""Deterministic pre-release checks with scripted proposals and fresh page text."""
import unittest

from evidence_guard import guard


def field(value, page, quote):
    return {"value": value, "page": page, "quote": quote}


def proposal(currency, subtotal, vat, total):
    return {
        "fields": dict(zip(("currency", "subtotal", "vat", "total"), (currency, subtotal, vat, total))),
        "needs_review": [],
    }


class MultiPageEvidenceTests(unittest.TestCase):
    def test_mixed_quote_after_cover_page_preserves_original_citations(self):
        pages = [
            {"page": 1, "text": "Synthetic maintenance estimate"},
            {"page": 2, "text": "العملة: AED\nNet amount: 84,175.30"},
            {"page": 6, "text": "قيمة الضريبة: ٤٬٢٠٨٫٧٧\nGrand total: 88,384.07"},
        ]
        candidate = proposal(
            field("AED", 2, "العملة: AED"),
            field("84175.30", 2, "Net amount: 84,175.30"),
            field("4208.77", 6, "قيمة الضريبة: ٤٬٢٠٨٫٧٧"),
            field("88384.07", 6, "Grand total: 88,384.07"),
        )
        self.assertEqual(guard(pages, candidate), (candidate, {}))

    def test_arabic_quote_can_keep_original_lines_with_eastern_digits(self):
        pages = [
            {"page": 2, "text": "العملة: AED\nالمبلغ الصافي: ۳٬۷۵۰٫۵۰"},
            {"page": 4, "text": "ضريبة القيمة المضافة: ۱۸۷٫۵۳\nالإجمالي النهائي: ۳٬۹۳۸٫۰۳"},
        ]
        candidate = proposal(
            field("AED", 2, "العملة: AED"),
            field("3750.50", 2, "المبلغ الصافي: ۳٬۷۵۰٫۵۰"),
            field("187.53", 4, "ضريبة القيمة المضافة: ۱۸۷٫۵۳"),
            field("3938.03", 4, "الإجمالي النهائي: ۳٬۹۳۸٫۰۳"),
        )
        self.assertEqual(guard(pages, candidate), (candidate, {}))

    def test_same_number_in_an_unlabelled_table_does_not_verify_tax(self):
        pages = [
            {"page": 1, "text": "Currency: AED\nSubtotal: 2400.00"},
            {"page": 4, "text": "120.00 | Service reserve\nGrand total: 2520.00"},
        ]
        candidate = proposal(
            field("AED", 1, "Currency: AED"),
            field("2400.00", 1, "Subtotal: 2400.00"),
            field("120.00", 4, "120.00 | Service reserve"),
            field("2520.00", 4, "Grand total: 2520.00"),
        )
        draft, reasons = guard(pages, candidate)
        self.assertEqual(reasons, {"vat": "no_recognized_source_field"})
        self.assertEqual(draft["needs_review"], ["missing_vat"])
        self.assertIsNone(draft["fields"]["vat"])
        self.assertEqual(draft["fields"]["total"], candidate["fields"]["total"])

    def test_conflicting_arabic_and_english_totals_are_withheld(self):
        pages = [
            {"page": 2, "text": "Currency: AED\nSubtotal: 2840\nVAT amount: 142\nTotal: 2982"},
            {"page": 5, "text": "الإجمالي النهائي: ٣٠٠٢"},
        ]
        candidate = proposal(
            field("AED", 2, "Currency: AED"), field("2840", 2, "Subtotal: 2840"),
            field("142", 2, "VAT amount: 142"), field("2982", 2, "Total: 2982"),
        )
        draft, reasons = guard(pages, candidate)
        self.assertEqual(reasons, {"total": "conflicting_source_values"})
        self.assertEqual(draft["needs_review"], ["missing_total"])
        self.assertIsNone(draft["fields"]["total"])
        self.assertEqual(draft["fields"]["subtotal"], candidate["fields"]["subtotal"])

    def test_repeated_identical_total_keeps_the_actual_cited_page(self):
        pages = [
            {"page": 2, "text": "Currency: AED\nSubtotal: 1001\nVAT amount: 50\nTotal: 1051"},
            {"page": 8, "text": "Total: 1051"},
        ]
        candidate = proposal(
            field("AED", 2, "Currency: AED"), field("1001", 2, "Subtotal: 1001"),
            field("50", 2, "VAT amount: 50"), field("1051", 8, "Total: 1051"),
        )
        self.assertEqual(guard(pages, candidate), (candidate, {}))

    def test_line_with_unreadable_currency_keeps_other_verified_fields(self):
        pages = [{"page": 2, "text": "Currency: local currency\nSubtotal: 604\nVAT amount: 30.20\nTotal: 634.20"}]
        candidate = proposal(
            field("AED", 2, "Currency: local currency"), field("604", 2, "Subtotal: 604"),
            field("30.20", 2, "VAT amount: 30.20"), field("634.20", 2, "Total: 634.20"),
        )
        draft, reasons = guard(pages, candidate)
        self.assertEqual(reasons, {"currency": "unreadable_source_value"})
        self.assertEqual(draft["needs_review"], ["missing_currency"])
        self.assertIsNone(draft["fields"]["currency"])
        self.assertEqual(draft["fields"]["total"], candidate["fields"]["total"])


if __name__ == "__main__":
    unittest.main()
