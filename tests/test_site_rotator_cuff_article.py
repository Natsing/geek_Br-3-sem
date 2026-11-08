"""Approved article must be discoverable, navigable and use its approved illustration."""
import hashlib
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
from test_site_article import Page, SITE
from test_site_low_back_illustration import Images

REL = 'articles/povrezhdenie-vrashchatelnoj-manzhety-plecha.html'
PUBLIC = 'https://docbratus.ru/' + REL


class RotatorCuffArticleTests(unittest.TestCase):
    def page(self):
        self.assertTrue((SITE / REL).is_file(), 'Approved rotator cuff publication page is missing')
        return Page(SITE / REL)

    def test_readers_and_search_can_reach_the_canonical_article(self):
        page = self.page()
        self.assertIn(Path(REL).name, Page(SITE / 'articles/index.html').links)
        locs = [x.text for x in ET.parse(SITE / 'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(locs.count(PUBLIC), 1)
        self.assertEqual(page.canonical, PUBLIC)
        self.assertNotIn('noindex', page.robots)
        article = next(x for x in page.schemas[0] if x['@type'] == 'Article')
        self.assertEqual(article['mainEntityOfPage'], PUBLIC)
        self.assertEqual(article['author']['name'], 'Михаил Андреевич Братусь')

    def test_article_assets_navigation_and_contents_resolve(self):
        page = self.page()
        self.assertIn('https://docbratus.ru/#booking', page.links)
        for href in page.links + page.assets:
            u = urlsplit(href)
            if u.scheme and u.scheme not in ('http', 'https'):
                continue
            if u.netloc and u.netloc != 'docbratus.ru':
                continue
            path = u.path.lstrip('/') if u.netloc or u.path.startswith('/') else str(Path(REL).parent / u.path)
            target = SITE / (path if u.path else REL)
            if target.is_dir():
                target /= 'index.html'
            self.assertTrue(target.is_file(), href)
            if u.fragment:
                self.assertIn(u.fragment, Page(target).ids, href)

    def test_library_social_and_article_use_the_approved_illustration(self):
        self.page()
        images = Images(REL)
        cover = next(x for x in images.images if 'consultation-art' in x.get('class', ''))
        library = Images('articles/index.html')
        self.assertEqual(library.cards[Path(REL).name]['src'], cover['src'])
        target = SITE / 'articles' / cover['src']
        self.assertEqual(hashlib.sha256(target.read_bytes()).hexdigest(), '0b8b2d8edef2863d3954d4d5abec9a196b0330657a639ac78909e2a33b45b1da')
        expected = 'https://docbratus.ru/articles/' + cover['src']
        self.assertEqual(images.meta['og:image'], expected)
        self.assertEqual(images.article_images, [expected])
