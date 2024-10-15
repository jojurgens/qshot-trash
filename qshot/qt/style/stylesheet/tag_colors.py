import os
from qshot import odict
from qshot.qt.QtGui import QColor

class TagColors(object):
    css = {}
    css_folder = r'S:\pipeline\qscripts\qshot\global_settings'
    refresh = False

    def __init__(self):
        if not self.css:
            self.__class__.css = self.read()

    def read(self):
        css_dict = {}
        try:
            # List all files in the folder
            for file_name in os.listdir(self.css_folder):
                if file_name.endswith('.css'):
                    css_file_path = os.path.join(self.css_folder, file_name)
                    with open(css_file_path, 'r') as f:
                        css_content = f.read()
                        css_dict.update(self.parse_css(css_content))
        except Exception as err:
            return {'error': {'poop': repr(err)}}

        return css_dict


    def parse_css(self, css_content):
        css_dict = {}
        for line in css_content.splitlines():
            line = line.split('/*', 1)[0].strip()  # Remove comments
            if not line or '{' not in line or '}' not in line:
                continue  # Skip lines without both `{` and `}`

            selector, properties = line.split('{', 1)
            selector = selector.strip()
            properties = properties.split('}', 1)[0].strip()

            # Split properties and convert them into dictionary entries
            prop_dict = {}
            for prop in properties.split(';'):

                if ':' in prop:
                    key, value = prop.split(':', 1)
                    key = key.strip().lstrip('--')  # Remove `--` from custom properties
                    value = value.strip()
                    if 'rgb(' in value:
                        value = value.split('(')[1].split(')')[0]
                        value = [int(x.strip()) for x in value.split(',')]
                    elif value.lower() == 'true':
                        value = True
                    elif value.lower() == 'false':
                        value = False
                    prop_dict[key] = value

            css_dict[selector] = prop_dict

        return css_dict

    def get_properties(self, tag):
        if not self.css or self.refresh:
            self.__class__.css = self.read()
        # Returns the matched properties dict for the given tag
        def match(tag, selector, match_type, case_sensitive):
            if not case_sensitive:
                tag_cmp = tag.lower()
                selector_cmp = selector.lower()
            else:
                tag_cmp = tag
                selector_cmp = selector

            if match_type == 'exact':
                return tag_cmp == selector_cmp
            elif match_type == 'startswith':
                return tag_cmp.startswith(selector_cmp)
            elif match_type == 'endswith':
                return tag_cmp.endswith(selector_cmp)
            elif match_type == 'contains':
                return selector_cmp in tag_cmp
            else:
                return False

        matched_properties = {}

        # Collect potential matches
        exact_matches = []
        startswith_matches = []
        endswith_matches = []
        contains_matches = []

        for selector, properties in self.css.items():
            case_sensitive = properties.get('case_sensitive', False)

            # Check exact match
            if match(tag, selector, 'exact', case_sensitive):
                exact_matches.append((selector, properties, case_sensitive))
                continue  # Exact match takes precedence

            # Check wildcards
            for wildcard_type in ['startswith', 'endswith', 'contains']:
                if properties.get(wildcard_type) == True:
                    if match(tag, selector, wildcard_type, case_sensitive):
                        match_entry = (selector, properties, case_sensitive)
                        if wildcard_type == 'startswith':
                            startswith_matches.append(match_entry)
                        elif wildcard_type == 'endswith':
                            endswith_matches.append(match_entry)
                        elif wildcard_type == 'contains':
                            contains_matches.append(match_entry)

        # Determine the best match
        if exact_matches:
            # Sort exact matches: case_sensitive first
            exact_matches.sort(key=lambda x: (not x[2]))
            matched_selector, matched_properties, _ = exact_matches[0]
        elif startswith_matches or endswith_matches:
            # Combine and sort matches, prioritizing case sensitivity and selector length
            combined_matches = startswith_matches + endswith_matches
            combined_matches.sort(key=lambda x: (not x[2], -len(x[0])))
            matched_selector, matched_properties, _ = combined_matches[0]
        elif contains_matches:
            # Sort contains matches similarly
            contains_matches.sort(key=lambda x: (not x[2], -len(x[0])))
            matched_selector, matched_properties, _ = contains_matches[0]
        else:
            matched_properties = {}

        if matched_properties:
            # Remove custom properties from matched_properties
            return {k: v for k, v in matched_properties.items() if k not in ['startswith', 'endswith', 'contains', 'case_sensitive']}
        else:
            return {}

    def get_qcolor(self, key, properties):
        # fixme: caching
        value = properties.get(key)
        if isinstance(value, (list, tuple)):
            return QColor(*value)
        elif value:
            return QColor(value)


    def format_html(self, tags):
        html = []
        for tag in tags:
            properties = self.get_properties(tag)
            if isinstance(properties.get('color'), (list, tuple)):
                properties['color'] = 'rgb({}, {}, {})'.format(*properties['color'])
            if isinstance(properties.get('background-color'), (list, tuple)):
                properties['background-color'] = 'rgb({}, {}, {})'.format(*properties['background-color'])
            if properties:
                # Build the style string
                style = '; '.join(
                    '{prop}: {value}'.format(**locals())
                    for prop, value in properties.items()
                    if prop not in ['startswith', 'endswith', 'contains', 'case_sensitive']
                )
                html.append('<span style="{style};">{tag}</span>'.format(**locals()))
            else:
                # No match, just use the tag as is
                html.append(tag)

        return ', '.join(html)


import unittest

class TestTagColors(unittest.TestCase):
    def setUp(self):
        # Instantiate TagColors
        self.tag_colors = TagColors()
        # Use parse_css to set self.tag_colors.css
        css_content = '''
        dingbat {color: #0000FF}
        foo {color: #FF0000; font-weight: bold}
        MyTag {color: #c7954b; font-size: 1.2em}
        ocean {color: #729cf5; --contains: true}
        OCEAN {color: #ff0000; --contains: true; --case_sensitive: true}
        oceanStorm {color: #170966; --startswith: true; font-weight: bold}
        oceanVeryVeryBlue {color: #0077ff}
        batch01 {color: #FF0000; font-weight: bold}
        batch02 {color: #a6ff00; font-weight: bold}
        batch03 {color: #fd2bd0; font-weight: bold}
        batch {color: #00ff73; --startswith: true}
        '''
        self.tag_colors.css = self.tag_colors.parse_css(css_content)

    def test_parse_css(self):
        css_content = '''
        dingbat {color: #0000FF}
        foo {color: #FF0000; font-weight: bold}
        MyTag {color: #c7954b; font-size: 1.2em}
        ocean {color: #729cf5; --contains: true}
        OCEAN {color: #ff0000; --contains: true; --case_sensitive: true}
        oceanStorm {color: #170966; --startswith: true; font-weight: bold}
        oceanVeryVeryBlue {color: #0077ff}
        batch01 {color: #FF0000; font-weight: bold}
        batch02 {color: #a6ff00; font-weight: bold}
        batch03 {color: #fd2bd0; font-weight: bold}
        batch {color: #00ff73; --startswith: true}
        '''
        expected_css_dict = {
            'dingbat': {'color': '#0000FF'},
            'foo': {'color': '#FF0000', 'font-weight': 'bold'},
            'MyTag': {'color': '#c7954b', 'font-size': '1.2em'},
            'ocean': {'color': '#729cf5', 'contains': True},
            'OCEAN': {'color': '#ff0000', 'contains': True, 'case_sensitive': True},
            'oceanStorm': {'color': '#170966', 'startswith': True, 'font-weight': 'bold'},
            'oceanVeryVeryBlue': {'color': '#0077ff'},
            'batch01': {'color': '#FF0000', 'font-weight': 'bold'},
            'batch02': {'color': '#a6ff00', 'font-weight': 'bold'},
            'batch03': {'color': '#fd2bd0', 'font-weight': 'bold'},
            'batch': {'color': '#00ff73', 'startswith': True},
        }
        result_css_dict = self.tag_colors.parse_css(css_content)
        self.assertEqual(result_css_dict, expected_css_dict)

    def test_exact_match(self):
        tags = ['dingbat']
        expected_html = '<span style="color: #0000FF;">dingbat</span>'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_exact_match_with_custom_props(self):
        tags = ['oceanStorm']
        expected_html = '<span style="color: #170966; font-weight: bold;">oceanStorm</span>'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_startswith_match(self):
        tags = ['batch05']
        expected_html = '<span style="color: #00ff73;">batch05</span>'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_contains_match_case_insensitive(self):
        tags = ['deepOcean']
        expected_html = '<span style="color: #729cf5;">deepOcean</span>'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_contains_match_case_sensitive(self):
        tags = ['deepOCEAN']
        expected_html = '<span style="color: #ff0000;">deepOCEAN</span>'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_case_sensitive_precedence(self):
        # 'deepOCEAN' matches both 'OCEAN' (case-sensitive) and 'ocean' (case-insensitive)
        # Case-sensitive match should take precedence
        tags = ['deepOCEAN']
        expected_html = '<span style="color: #ff0000;">deepOCEAN</span>'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_no_match(self):
        tags = ['unknownTag']
        expected_html = 'unknownTag'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_longest_match(self):
        # 'oceanStormy' matches 'oceanStorm' (startswith) and 'ocean' (contains)
        # Longest selector 'oceanStorm' should take precedence
        tags = ['oceanStormy']
        expected_html = '<span style="color: #170966; font-weight: bold;">oceanStormy</span>'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_precedence_exact_over_wildcard(self):
        tags = ['oceanVeryVeryBlue']
        expected_html = '<span style="color: #0077ff;">oceanVeryVeryBlue</span>'
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

    def test_multiple_tags(self):
        tags = ['ocean', 'OCEAN', 'oceanStorm', 'batch05', 'unknownTag']
        expected_html = (
            '<span style="color: #729cf5;">ocean</span>, '
            '<span style="color: #ff0000;">OCEAN</span>, '
            '<span style="color: #170966; font-weight: bold;">oceanStorm</span>, '
            '<span style="color: #00ff73;">batch05</span>, unknownTag'
        )
        result = self.tag_colors.format_html(tags)
        self.assertEqual(result, expected_html)

if __name__ == '__main__':
    unittest.main()
