import unittest
from collect import parse, merge, category
class TestRadar(unittest.TestCase):
 def test_parse(self):
  xml=b'<rss><channel><item><title>Corinthians analisa reforco - Teste</title><link>https://example.org/a</link><source>Teste</source><pubDate>Tue, 08 Dec 2026 14:00:00 GMT</pubDate></item></channel></rss>'
  a=parse(xml); self.assertEqual(a[0]['category'],'Mercado'); self.assertEqual(a[0]['title'],'Corinthians analisa reforco'); self.assertEqual(len(merge(a+a)),1)
 def test_category(self): self.assertEqual(category('Corinthians: dívida'),'Finanças')
 def test_invalid(self): self.assertEqual(parse(b'<rss><channel><item><title>Corinthians</title><link>javascript:bad</link></item></channel></rss>'),[])
if __name__=='__main__': unittest.main()
