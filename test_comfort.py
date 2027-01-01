"""Offline validation for new waves and Comfort Corner features."""
import ast
import re
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import unittest
from comfort_app import build_comfort_source

class ComfortTests(unittest.TestCase):
    def test_original_and_new_sections(self):
        source=build_comfort_source()
        ast.parse(source)
        self.assertIn('st.info(st.session_state.comfort_quote)', source)
        self.assertEqual(source.count('render_wave_styles()'),1)
        self.assertEqual(source.count('render_comfort_items(text, accent, soft, card)'),1)
        self.assertIn('enhance_ground(ground_html)',source)
        self.assertIn('render_music_controls()',source)
    def test_youtube_url_validation(self):
        source=Path(__file__).with_name('comfort_additions.py').read_text()
        # Test the pure validation function without importing Streamlit.
        tree=ast.parse(source)
        function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='youtube_video_id')
        ns={'urlparse':urlparse,'parse_qs':parse_qs,'re':re}
        exec(compile(ast.Module(body=[function],type_ignores=[]),'validator','exec'),ns)
        parse=ns['youtube_video_id']
        self.assertEqual(parse('https://youtu.be/ABCDEFGHIJK'),'ABCDEFGHIJK')
        self.assertEqual(parse('https://www.youtube.com/watch?v=ABCDEFGHIJK'),'ABCDEFGHIJK')
        self.assertIsNone(parse('https://youtube.com.fake.example/watch?v=ABCDEFGHIJK'))
        self.assertIsNone(parse('javascript:alert(1)'))
        self.assertIsNone(parse('https://youtube.com/watch?v=short'))
    def test_games_waves_have_controls(self):
        source=Path(__file__).with_name('comfort_additions.py').read_text()
        for item in ['Pause waves','Resume waves','Bubble Pop','Memory Match','resetBubbles','resetMemory','prefers-reduced-motion']:
            self.assertIn(item,source)

if __name__=='__main__': unittest.main()
