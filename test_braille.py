import unittest
from braille import text_to_braille, detect_language, get_braille_reference_chart

class TestBrailleEngine(unittest.TestCase):

    def test_english_conversion(self):
        text = "Hello World"
        res = text_to_braille(text, 'en')
        self.assertTrue(len(res['braille']) > 0)
        self.assertEqual(res['language'], 'en')
        self.assertEqual(res['stats']['words'], 2)

    def test_english_numbers(self):
        text = "123"
        res = text_to_braille(text, 'en')
        self.assertIn('⠼', res['braille'])

    def test_hindi_conversion(self):
        text = "नमस्ते दुनिया।"
        res = text_to_braille(text, 'hi')
        self.assertTrue(len(res['braille']) > 0)
        self.assertEqual(res['language'], 'hi')
        self.assertIn('⠲', res['braille'])  # Danda -> Braille full stop

    def test_hindi_nukta_and_conjuncts(self):
        text = "लड़की पेड़ बड़ा फ़ोन"
        res = text_to_braille(text, 'hi')
        self.assertIn('⠫', res['braille'])  # ड़
        self.assertIn('⠋', res['braille'])  # फ़

    def test_hindi_numbers(self):
        text = "१२३ 456"
        res = text_to_braille(text, 'hi')
        self.assertIn('⠼', res['braille'])
        self.assertEqual(res['braille'].count('⠼'), 2)  # One number sign per sequence

    def test_language_detection(self):
        self.assertEqual(detect_language("Hello world"), 'en')
        self.assertEqual(detect_language("नमस्ते भारत"), 'hi')

    def test_reference_chart(self):
        chart = get_braille_reference_chart()
        self.assertIn('english', chart)
        self.assertIn('hindi', chart)
        self.assertTrue(len(chart['english']) > 0)
        self.assertTrue(len(chart['hindi']) > 0)

if __name__ == '__main__':
    unittest.main()
