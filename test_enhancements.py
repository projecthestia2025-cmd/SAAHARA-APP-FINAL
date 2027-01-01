"""Offline checks of the additional presentation layer."""
import ast
from pathlib import Path
import unittest
from enhanced_app import build_enhanced_source

class EnhancementTests(unittest.TestCase):
    def test_enhanced_source(self):
        source = build_enhanced_source()
        ast.parse(source)
        self.assertEqual(source.count("render_music_controls()"), 1)
        self.assertEqual(source.count("render_motion_styles()"), 1)
        self.assertEqual(source.count("enhance_ground(ground_html)"), 1)
        self.assertIn("setTimeout(breatheIn, 4000)", source)
        self.assertIn('st.session_state.checkins.insert(0,', source)

    def test_player_is_local_and_opt_in(self):
        source = Path(__file__).with_name("enhancements.py").read_text()
        # The browser object URL is created from a user's own local file.
        self.assertIn("URL.createObjectURL(chosen)", source)
        self.assertIn("audio.volume = .2", source)
        self.assertIn("await audio.play()", source)
        self.assertNotIn("autoplay", source.split("MUSIC_HTML =")[1].split('"""')[1])
        self.assertIn("prefers-reduced-motion", source)

if __name__ == "__main__":
    unittest.main()
