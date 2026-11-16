"""No user/game assets; pure structured OCR and real synthesized-image checks."""
import unittest

from crps.ocr_layout import assemble_tesseract
from crps.capture import RegionOcr


def tokens(lines):
    d = dict(text=[], conf=[], block_num=[], par_num=[], line_num=[], left=[], top=[])
    for y, (text, conf) in enumerate(lines):
        for x, word in enumerate(text.split()):
            d['text'].append(word)
            d['conf'].append(str(conf))
            d['block_num'].append(1)
            d['par_num'].append(1)
            d['line_num'].append(y + 1)
            d['left'].append(25 + x * 100)
            d['top'].append(20 + y * 42)
    return d


class OcrGeometryTests(unittest.TestCase):
    def test_wrapped_sentence_has_no_fake_new_speaker(self):
        result = assemble_tesseract(tokens([('We should get', 97), ('out of here!', 92)]))
        self.assertFalse(result.speaker_change)
        self.assertEqual(result.text, 'We should get out of here!')
        self.assertEqual(len(result.lines), 2)

    def test_two_explicit_dash_speakers_remain_distinct(self):
        result = assemble_tesseract(tokens([('- Wait!', 96), ('- Run!', 95)]))
        self.assertTrue(result.speaker_change)
        self.assertEqual(result.text, '- Wait! / - Run!')

    def test_two_named_speakers_remain_distinct(self):
        result = assemble_tesseract(tokens([('John: Wait!', 96), ('Mary: Run!', 95)]))
        self.assertTrue(result.speaker_change)
        self.assertIn(' / ', result.text)

    def test_one_named_speaker_one_wrap_is_not_split(self):
        result = assemble_tesseract(tokens([('John: We need', 96), ('to go now!', 95)]))
        self.assertFalse(result.speaker_change)

    def test_lower_confidence_noise_does_not_enter_text(self):
        data = tokens([('Go now!', 95), ('unrelated HUD', 20)])
        self.assertEqual(assemble_tesseract(data).text, 'Go now!')

    def test_out_of_order_geometry_is_sorted_visually(self):
        data = tokens([('First line', 95), ('Second line', 95)])
        data['text'] = data['text'][2:] + data['text'][:2]
        for field in ('conf','block_num','par_num','line_num','left','top'):
            data[field] = data[field][2:] + data[field][:2]
        self.assertEqual(assemble_tesseract(data).text, 'First line Second line')

    def test_legacy_ocr_output_without_coordinates_still_works(self):
        data={'text':['Wait!', 'Run!'], 'conf':['93', '87']}
        result = assemble_tesseract(data)
        self.assertEqual(result.text, 'Wait! Run!')
        self.assertEqual(len(result.lines), 1)

    def test_invalid_confidence_is_not_parsed_as_a_word(self):
        data={'text':['Hello','garbage','there!'],'conf':['99','NaN','97']}
        self.assertEqual(assemble_tesseract(data).text,'Hello there!')

    def test_real_tesseract_two_line_reading_order(self):
        from PIL import Image, ImageDraw, ImageFont
        from pathlib import Path
        font = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
        if not font.is_file(): self.skipTest('render font missing')
        img=Image.new('RGB',(960,180),'white')
        draw=ImageDraw.Draw(img)
        f=ImageFont.truetype(str(font), 43)
        draw.text((25,20),'We must find the key', fill='black', font=f)
        draw.text((25,96),'before it is too late!', fill='black', font=f)
        text, conf = RegionOcr().read(img)
        self.assertIn('find',text)
        self.assertIn('late',text)
        self.assertLess(text.index('find'), text.index('late'))
        self.assertGreater(conf, .6)

if __name__=='__main__': unittest.main()
