"""Reader path and provenance of the approved December research revisions."""
import hashlib
import re
import unittest
import xml.etree.ElementTree as ET

from test_site_article import Page, SITE
from test_site_low_back_article import ArticleText, REL


KNEE = 'articles/artroz-kolena-uprazhneniya-reabilitaciya.html'
CASES = (
    (KNEE, '2026-11-11', 'knee-visits', 'knee-study', 'knee-home-plan.jpg',
     'https://doi.org/10.1016/j.joca.2026.12.004'),
    (REL, '2026-11-04', 'back-stretch', 'back-study', 'back-shoelaces.jpg',
     'https://pubmed.ncbi.nlm.nih.gov/43146953/'),
    ('articles/bol-v-shee-uprazhneniya-i-nagruzka.html', '2026-11-11',
     'neck-home', 'neck-evidence', 'neck-desktop.jpg', 'https://pubmed.ncbi.nlm.nih.gov/42879432/'),
    ('articles/povrezhdenie-vrashchatelnoj-manzhety-plecha.html', '2026-11-08',
     'shoulder-jacket', 'shoulder-evidence', 'cuff-jacket.jpg', 'https://pubmed.ncbi.nlm.nih.gov/43085541/'),
    ('articles/rehabilitaciya-posle-plastiki-pks.html', '2026-11-04',
     'acl-squat', 'acl-evidence', 'acl-squat.jpg', 'https://pubmed.ncbi.nlm.nih.gov/43020043/'),
    ('articles/rehabilitaciya-posle-endoprotezirovaniya-tazobedrennogo-sustava.html', '2026-10-11',
     'hip-walk', 'hip-evidence', 'hip-walk.jpg', 'https://pubmed.ncbi.nlm.nih.gov/43061647/'),
    ('articles/reabilitaciya-posle-shva-meniska.html', '2026-11-11',
     'meniscus-notes', 'meniscus-evidence', 'meniscus-notes.jpg', 'https://pubmed.ncbi.nlm.nih.gov/43076035/'),
)


class ResearchUpdateTests(unittest.TestCase):
    def test_postoperative_guides_reachable_and_match_author_review(self):
        library = Page(SITE / 'articles/index.html')
        urls = [u.findtext('{*}loc') for u in ET.parse(SITE / 'sitemap.xml').getroot()]
        guides = (
            ('spusk-po-lestnice-posle-zameny-kolena.html', 'knee-stairs.jpg', '43114953',
             'fc6c19ef3a7106f6a08d883466f1142e16952bab21c4a3090ea1ac4effc00226'),
            ('hodba-posle-operacii-pri-poyasnichnom-stenoze.html', 'stenosis-route.jpg', '42998027',
             '572edf81ea16325305e49419c69878bfe5493501e838ab7e986bd33351c2eaf0'),
        )
        for name, picture, pmid, digest in guides:
            with self.subTest(page=name):
                path = SITE / 'articles' / name
                page = Page(path)
                self.assertIn(name, library.links)
                self.assertIn('assets/' + picture, library.assets)
                self.assertIn('assets/' + picture, page.assets)
                self.assertTrue((SITE / 'articles/assets' / picture).is_file())
                self.assertEqual(page.canonical, 'https://docbratus.ru/articles/' + name)
                self.assertEqual(urls.count(page.canonical), 1)
                self.assertNotIn('noindex', page.robots)
                self.assertIn('https://pubmed.ncbi.nlm.nih.gov/' + pmid + '/', page.links)
                self.assertIn('https://docbratus.ru/#booking', page.links)
                self.assertIn('https://docbratus.ru/#memo', page.links)
                self.assertTrue(any('../booking-metrika.js' in a for a in page.assets))
                for link in page.links:
                    if link.startswith('#'):
                        self.assertIn(link[1:], page.ids)
                content = path.read_text().split('</details><p class="lead">', 1)[1]
                body = '<p class="lead">' + content.split('<nav aria-label="Читайте также">', 1)[0]
                self.assertEqual(hashlib.sha256((body.strip() + '\n').encode()).hexdigest(), digest)

    def test_knee_text_matches_approved_preview(self):
        article = ArticleText((SITE / KNEE).read_text()).chunks
        body = re.sub(r'\s+', ' ', ''.join(article)).strip()
        self.assertEqual(hashlib.sha256(body.encode()).hexdigest(),
                         '31c3e1ac8890ba32630df789b4f2edd25aa2d253032da49452b93d40b9113b7b')

    def test_date_and_discovery(self):
        urls = ET.parse(SITE / 'sitemap.xml').getroot()
        modified = {u.findtext('{*}loc'): u.findtext('{*}lastmod') for u in urls}
        for rel, published, *_ in CASES:
            with self.subTest(page=rel):
                page = Page(SITE / rel)
                schemas = page.schemas[0] if isinstance(page.schemas[0], list) else page.schemas
                article = next(a for a in schemas if a['@type'] == 'Article')
                self.assertEqual(page.canonical, 'https://docbratus.ru/' + rel)
                self.assertNotIn('noindex', page.robots)
                self.assertEqual(article['datePublished'], published)
                self.assertEqual(article['dateModified'], modified[page.canonical])
                self.assertIn('Обновлено <time datetime="' + article['dateModified'] + '"',
                              (SITE / rel).read_text())

    def test_illustration_sources_and_next_steps(self):
        home = Page(SITE / 'index.html')
        self.assertIn('doctor-fiziogroup.jpg', home.assets)
        self.assertTrue((SITE / 'doctor-fiziogroup.jpg').is_file())
        for rel, _, section, study, photo, url in CASES:
            with self.subTest(page=rel):
                page = Page(SITE / rel)
                self.assertIn(section, page.ids)
                self.assertEqual(page.links.count('#' + section), 3)
                self.assertIn('#' + study, page.links)
                self.assertIn(study, page.ids)
                self.assertIn(url, page.links)
                self.assertTrue(any('../booking-metrika.js' in x for x in page.assets))
                for asset in [photo, 'research-stories.css']:
                    self.assertIn('assets/' + asset, page.assets)
                    self.assertTrue((SITE / 'articles' / 'assets' / asset).is_file())
                for target in ['memo', 'booking']:
                    self.assertIn(target, home.ids)
                    self.assertIn('https://docbratus.ru/#' + target, page.links)
