"""Bundled mouse help controls and their actual guide toggle contract."""
from pathlib import Path
from types import SimpleNamespace
import unittest
import xml.etree.ElementTree as ET

from check_typed_mappings import body


ROOT = Path(__file__).resolve().parents[1]
TARGETS = {'Default': {'4313', '4318', '4319', '44301', '44302', '44303', '44304', '44305', '4308'},
           'CatBar': {'4313', '4318', '4319', '44301', '44302', '44303', '44304', '44305', '4308'},
           'Dark': {'4301', '4302', '4303', '4304', '4305'}}
GEOMETRY = {'posx', 'posy', 'left', 'top', 'width', 'height'}


class MouseHelp(unittest.TestCase):
    def test_help_is_passive_and_aligned_with_real_targets(self):
        for skin, expected in TARGETS.items():
            with self.subTest(skin=skin):
                folder = ROOT / 'resources' / 'skins' / skin
                layout = ET.parse(folder / '720p/script-tvguide-main.xml').getroot()
                self.assertEqual(layout.find('.//control[@id="4323"]').get('type'), 'label')
                question = layout.find('.//control[@id="4324"]')
                self.assertEqual(question.get('type'), 'button')
                self.assertEqual(question.findtext('label'), '?')
                parents = {control: group for group in layout.iter() for control in group}
                overlays = {}
                for node in layout.iter('control'):
                    desc = node.findtext('description', '')
                    if desc.startswith('Mouse help for '):
                        overlays[desc.rsplit(' ', 1)[1]] = node
                self.assertEqual(overlays.keys(), expected)
                for ident, overlay in overlays.items():
                    action = layout.find(f'.//control[@id="{ident}"]')
                    self.assertIs(parents[overlay], parents[action])
                    self.assertEqual({e.tag: e.text for e in overlay if e.tag in GEOMETRY},
                                     {e.tag: e.text for e in action if e.tag in GEOMETRY})
                    self.assertEqual(overlay.findtext('visible'),
                                     f'Control.IsVisible(4323) + Control.IsVisible({ident})')
                    layers = overlay.findall('control')
                    self.assertEqual([layer.get('type') for layer in layers], ['image', 'image', 'label'])
                    for index, (prefix, colour) in enumerate([('!', '6600A000'), ('', 'A0B00000')]):
                        image = layers[index]
                        self.assertEqual(image.findtext('visible'), f'{prefix}Control.HasFocus({ident})')
                        self.assertEqual(image.find('texture').get('colordiffuse'), colour)
                        self.assertTrue((folder / 'media' / image.findtext('texture')).is_file())
                    self.assertEqual(layers[2].findtext('textcolor'), 'yellow')
                    self.assertTrue(layers[2].findtext('label'))

    def test_popup_cue_does_not_add_a_clickable_surface(self):
        for skin in TARGETS:
            path = ROOT / 'resources' / 'skins' / skin / '720p/script-tvguide-menu.xml'
            menu = ET.parse(path)
            self.assertEqual(menu.find('.//control[@id="44510"]').get('type'), 'label')
            cue = menu.find('.//description[.="Mouse help for closing the programme menu"]/..')
            self.assertEqual(cue.get('type'), 'label')
            self.assertIn('Control.IsVisible(44510)', cue.findtext('visible'))
            if skin != 'Dark':
                self.assertIn('Control.IsVisible(4015)', cue.findtext('visible'))

    def test_catbar_question_mark_has_its_own_space_between_grid_and_actions(self):
        path = ROOT / 'resources/skins/CatBar/720p/script-tvguide-main.xml'
        layout = ET.parse(path)
        question = layout.find('.//control[@id="4324"]')
        page_down = layout.find('.//control[@id="44304"]')
        earlier = layout.find('.//control[@id="44302"]')
        self.assertGreaterEqual(int(question.findtext('posy')),
                                int(page_down.findtext('posy')) + int(page_down.findtext('height')))
        self.assertLessEqual(int(question.findtext('posx')) + int(question.findtext('width')),
                             int(earlier.findtext('posx')))

    def test_question_mark_updates_setting_and_control_without_reopening(self):
        settings = {'help.invisiblebuttons': 'false'}
        visible = []
        addon = SimpleNamespace(getSetting=settings.__getitem__, setSetting=settings.__setitem__)
        guide = SimpleNamespace(C_MAIN_MOUSE_HELP_CONTROL=4323,
                                setControlVisible=lambda *args: visible.append(args),
                                reopen=lambda: self.fail('The help toggle should keep the guide open'))
        toggle = body('gui.py', 'TVGuide', 'invisibleButtonsHelp_toggle', {'ADDON': addon})
        toggle(guide)
        self.assertEqual(settings['help.invisiblebuttons'], 'true')
        toggle(guide)
        self.assertEqual(settings['help.invisiblebuttons'], 'false')
        self.assertEqual(visible, [(4323, True), (4323, False)])


if __name__ == '__main__':
    unittest.main(verbosity=2)
