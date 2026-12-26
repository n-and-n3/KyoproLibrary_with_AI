import importlib.util
import json
from pathlib import Path
import unittest

module_path = Path(__file__).resolve().parents[1] / 'tools/environment/settings_jsonc.py'
spec = importlib.util.spec_from_file_location('settings_jsonc', module_path)
settings = importlib.util.module_from_spec(spec)
spec.loader.exec_module(settings)


class SettingsMergeTests(unittest.TestCase):
    def test_keeps_unrelated_comments_and_values(self):
        source = '''{
 // keep this comment
 "url": "https://example.com/a,//b",
 "nested": {"items": [1, 2,],}, /* keep */
 "change": false,
}'''
        updated = settings.merge(source, {'change': True, 'new': ['日本語', 3]})
        values, _, _ = settings.scan(updated)
        self.assertEqual(values['url'], 'https://example.com/a,//b')
        self.assertEqual(values['nested'], {'items': [1, 2]})
        self.assertTrue(values['change'])
        self.assertIn('// keep this comment', updated)
        self.assertIn('/* keep */', updated)
        self.assertEqual(values['new'], ['日本語', 3])

    def test_empty_and_commented_object(self):
        for source in ('{}', '{/*initial*/}', '{\n//initial\n}'):
            result = settings.merge(source, {'one': {'two': 'quoted " text'}, 'three': True})
            self.assertEqual(settings.scan(result)[0], {'one': {'two': 'quoted " text'}, 'three': True})

    def test_add_without_trailing_comma(self):
        result = settings.merge('{"original": [1, {"a": 2}]}', {'added': 3})
        self.assertEqual(json.loads(result), {'original': [1, {'a': 2}], 'added': 3})

    def test_repeated_merge_is_stable(self):
        once = settings.merge('{"x": 1}', {'a': ['b'], 'x': 2})
        self.assertEqual(settings.merge(once, {'a': ['b'], 'x': 2}), once)

    def test_rejects_invalid_or_ambiguous_settings(self):
        for text in ('[]', '{"a": 1, "a": 2}', '{broken}'):
            with self.assertRaises((ValueError, json.JSONDecodeError)):
                settings.merge(text, {'a': 3})


if __name__ == '__main__':
    unittest.main()
