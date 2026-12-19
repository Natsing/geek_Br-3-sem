"""Contracts for the approved consultation, memo, pricing and FAQ update."""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HTML_PATH = ROOT / "site" / "index.html"


class ConsultationPageContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = HTML_PATH.read_text(encoding="utf-8")

    def section(self, marker: str, next_marker: str) -> str:
        self.assertIn(marker, self.html)
        self.assertIn(next_marker, self.html)
        return self.html[self.html.index(marker) : self.html.index(next_marker)]

    def pricing_card(self, name: str) -> str:
        pricing = self.section("<!-- ============ PRICING", '<section class="section wellness-teaser"')
        title = f"<h3>{name}</h3>"
        self.assertIn(title, pricing)
        start = pricing.index(title)
        return pricing[start : pricing.index("</article>", start)]

    def test_consultation_and_memo_lead_into_existing_results(self) -> None:
        markers = (
            "<!-- ============ CONSULTATION",
            "<!-- ============ PERSONAL MEMO",
            "<!-- ============ RESULTS",
            "<!-- ============ ABOUT",
        )

        for marker in markers:
            self.assertIn(marker, self.html)
        positions = [self.html.index(marker) for marker in markers]
        self.assertEqual(positions, sorted(positions))

    def test_consultation_ends_with_the_personal_memo_outcome(self) -> None:
        consultation = self.section(
            "<!-- ============ CONSULTATION",
            "<!-- ============ PERSONAL MEMO",
        )

        for expected in (
            "Как проходит первичная консультация",
            "Жалобы и документы",
            "Осмотр и функциональное тестирование",
            "План восстановления",
            "Индивидуальная памятка",
            "фотографиями ваших упражнений",
            "ответы на вопросы",
            "Первичный и повторный приём в клинике — 8 000 ₽",
        ):
            self.assertIn(expected, consultation)
        self.assertNotRegex(consultation, r"6\s000\s₽")

    def test_memo_carousel_uses_two_real_preview_images(self) -> None:
        memo = self.section(
            "<!-- ============ PERSONAL MEMO",
            "<!-- ============ RESULTS",
        )

        self.assertIn("Пример персональной памятки", memo)
        self.assertIn("Иванова Ивана Ивановича", memo)
        self.assertIn('src="memo/ivanov-red-flags.png"', memo)
        self.assertIn('src="memo/ivanov-exercises.png"', memo)
        self.assertIn('aria-live="polite"', memo)
        self.assertTrue((ROOT / "site" / "memo" / "ivanov-red-flags.png").is_file())
        self.assertTrue((ROOT / "site" / "memo" / "ivanov-exercises.png").is_file())

    def test_memo_carousel_exposes_only_the_two_numbered_controls(self) -> None:
        memo = self.section(
            "<!-- ============ PERSONAL MEMO",
            "<!-- ============ RESULTS",
        )

        self.assertEqual(memo.count('class="memo-control memo-page'), 2)
        self.assertNotIn('id="memo-prev"', memo)
        self.assertNotIn('id="memo-next"', memo)
        self.assertNotIn('id="memo-toggle"', memo)
        self.assertNotIn(">Назад</button>", memo)
        self.assertNotIn(">Далее</button>", memo)
        self.assertNotIn(">Пауза</button>", memo)

    def test_expertise_section_includes_a_real_doctor_photo(self) -> None:
        about = self.section(
            "<!-- ============ ABOUT",
            "<!-- ============ QUALIFICATION",
        )

        self.assertIn('class="about-photo"', about)
        self.assertIn('id="doctor-fiziogroup"', about)
        self.assertIn('src="doctor-fiziogroup.jpg"', about)

    def test_pricing_shows_all_approved_formats(self) -> None:
        pricing = self.section(
            "<!-- ============ PRICING",
            "<!-- ============ REVIEWS",
        )

        for expected in (
            "15 000 ₽",
            "в пределах МКАД · за МКАД — по согласованию",
            "Онлайн-консультация",
            "Онлайн-занятие с врачом",
            "Разбор МРТ / КТ",
            "5 000 ₽",
            "14 900 ₽",
            "оплачиваются отдельно",
        ):
            self.assertIn(expected, pricing)

    def test_clinic_has_one_price_for_primary_and_repeat_with_memo(self) -> None:
        card = self.pricing_card("Приём в клинике")
        self.assertIn("Первичный и повторный приём", card)
        self.assertIn("Персональная PDF-памятка входит в стоимость", card)
        self.assertNotRegex(card, r"6\s000\s₽")
        self.assertEqual(card.count("8 000 ₽"), 1)

    def test_online_consultation_is_7000_and_doctor_session_is_5000(self) -> None:
        consultation = self.pricing_card("Онлайн-консультация")
        session = self.pricing_card("Онлайн-занятие с врачом")
        for card, price in ((consultation, "7 000 ₽"), (session, "5 000 ₽")):
            self.assertIn(f'<div class="pc-price">{price}</div>', card)
            self.assertIn('href="#booking"', card)
            self.assertNotRegex(card, r"6\s900\s₽")
        self.assertIn("Составление индивидуальной памятки", consultation)
        self.assertIn("Записаться на консультацию", consultation)
        self.assertIn("Записаться на занятие", session)

    def test_home_visit_has_approved_price_and_individual_memo(self) -> None:
        pricing = self.pricing_card("Выезд на дом")
        self.assertIn("15 000 ₽", pricing)
        self.assertIn("Индивидуальная PDF-памятка с упражнениями", pricing)
        self.assertNotIn("10 000 ₽", pricing)

    def test_previsit_faq_answers_the_four_approved_questions(self) -> None:
        faq = self.section(
            "<!-- ============ FAQ",
            "<!-- ============ BOOKING",
        )

        expected_questions = (
            "Сколько длится приём?",
            "Нужно ли заранее делать МРТ или сдавать анализы?",
            "Что взять с собой?",
            "Можно ли провести консультацию онлайн?",
        )
        for question in expected_questions:
            self.assertIn(f"<summary>{question}</summary>", faq)
        self.assertEqual(faq.count("<details"), 4)
        self.assertNotIn("<details class=\"reveal\" open>", faq)

    def test_previsit_faq_is_a_single_vertical_accordion(self) -> None:
        self.assertIn(
            ".faq-grid{display:flex;flex-direction:column;gap:12px;max-width:900px;margin:40px auto 0}",
            self.html,
        )

    def test_mobile_memo_shows_the_carousel_before_supporting_details(self) -> None:
        mobile_start = self.html.index("@media (max-width:600px){")
        mobile_end = self.html.index("@media (max-width:760px){", mobile_start)
        mobile_rules = self.html[mobile_start:mobile_end]

        self.assertIn(".memo-copy{display:contents}", mobile_rules)
        self.assertIn(".memo-carousel{order:4}", mobile_rules)
        self.assertIn(".memo-points{order:5", mobile_rules)
        self.assertIn(".memo-demo-note{order:6", mobile_rules)


if __name__ == "__main__":
    unittest.main()
