"""Owner-approved wellness price revision; medical prices are a separate scope."""
import re
import unittest
from pathlib import Path

PAGE = Path(__file__).resolve().parents[1] / 'site' / 'wellness.html'


class WellnessPriceRevisionTests(unittest.TestCase):
    def test_all_published_format_amounts_match_owner_approved_revision(self):
        # Any stale amount in a real format card must fail, not a copied fixture.
        html = PAGE.read_text(encoding='utf-8')
        prices = re.findall(r'<p class="well-price">([\d ]+)&nbsp;₽', html)
        self.assertEqual([int(p.replace(' ', '')) for p in prices],
                         [8000, 7000, 5000, 15000, 14900])

    def test_in_person_session_has_a_memo_and_no_basic_in_person_option_is_listed(self):
        html = PAGE.read_text(encoding='utf-8')
        cards = dict(re.findall(r'<article class="price-card well-card" id="([^"]+)">(.*?)</article>', html, re.S))
        self.assertEqual(list(cards), ['memo', 'online', 'online-session', 'home'])
        self.assertIn('<h3>Очное занятие с индивидуальной памяткой</h3>', cards['memo'])
        self.assertIn('PDF-памятка с упражнениями и техникой выполнения входит в стоимость.', cards['memo'])

    def test_author_surname_is_not_declined_in_metadata_or_body(self):
        self.assertNotRegex(PAGE.read_text(encoding='utf-8'), r'Братус[юяе]')

    def test_online_exercise_selection_includes_the_memo_at_7000(self):
        html = PAGE.read_text(encoding='utf-8')
        card = re.search(r'<article[^>]+id="online">(.*?)</article>', html, re.S).group(1)
        self.assertIn('<h3>Онлайн-подбор упражнений с памяткой</h3>', card)
        self.assertIn('7 000&nbsp;₽', card)
        self.assertIn('PDF-памятка с упражнениями, техникой и согласованной нагрузкой входит в стоимость.', card)

    def test_basic_online_session_is_5000_without_a_memo(self):
        html = PAGE.read_text(encoding='utf-8')
        card = re.search(r'<article[^>]+id="online-session">(.*?)</article>', html, re.S)
        self.assertIsNotNone(card, "Standalone online session missing")
        self.assertIn('<h3>Онлайн-занятие</h3>', card[1])
        self.assertIn('5 000&nbsp;₽', card[1])
        self.assertIn('Без индивидуальной памятки', card[1])
