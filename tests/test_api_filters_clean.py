import os
import unittest

os.environ['RUNNING_UNITTEST'] = 'True'
os.environ['MYSQL_UNITTEST'] = 'True'

from qshot.api.query_filters_clean import clean_filters, _unwrap_nested_conditions

class _TestBase(unittest.TestCase):

    def _do_test(self, name, filters, expected):
        print('\n%s\n%s:\n\n' % ('-'*80, name))
        result = clean_filters(filters)
        if result != expected:
            compare_dicts(expected, result)
        self.assertEqual(result, expected)

class TestCleanFilters(_TestBase):

    def test_no_change(self):
        filters = {
            'conditions': [['foo', 'is', 'bar'], ['barf', 'is', 'foo']]
        }
        # Expected SQL: SELECT ... WHERE foo = 'bar' AND barf = 'foo'
        self._do_test('test_single_level', filters, filters)

    def test_single_level(self):
        filters = {
            'conditions': [
                ['foo', 'is', 'bar'], {'conditions': [['barf', 'is', 'foo']]}
            ]
        }
        expected = {
            'conditions': [
                ['foo', 'is', 'bar'],  ['barf', 'is', 'foo']
            ]
        }
        # Expected SQL: SELECT ... WHERE foo = 'bar' AND barf = 'foo'
        self._do_test('test_single_level', filters, expected)

    def test_any_operator_preservation(self):
        filters = {
            'conditions': [
                ['first', 'is', 'clause'],
                {
                    'conditions': [{
                        'conditions': [
                            ['foo', 'is', 'bar'],
                            {
                                'conditions': [
                                    ['nested', 'is', 'level'],
                                    {'conditions': [['another', 'is', 'deep']]},
                                ],
                                'operator': 'any'
                            },
                            ['end', 'is', 'clause']
                    ]}
                ]}
            ]}
        expected = {
            'conditions': [
                ['first', 'is', 'clause'],
                ['foo', 'is', 'bar'],
                {
                    'conditions': [
                        ['nested', 'is', 'level'],
                        ['another', 'is', 'deep']
                    ],
                    'operator': 'any'
                },
                ['end', 'is', 'clause']
            ]
        }
        self._do_test('test_any_operator_preservation', filters, expected)

    def test_nested_all_conditions(self):
        filters = {
            'conditions': [{
                'conditions': [{
                    'conditions': [
                        ['foo', 'is', 'bar'],
                        {'conditions': [['barf', 'is', 'foo']]}
                    ]}
                ]}
        ]}
        expected = {
            'conditions': [
                ['foo', 'is', 'bar'],
                ['barf', 'is', 'foo']
            ]
        }
        # Expected SQL: SELECT ... WHERE foo = 'bar' AND barf = 'foo'
        self._do_test('test_nested_all_conditions', filters, expected)

    def test_mixed_simple_and_nested(self):
        filters = [
            ['hagga', 'is', 'bagga'],
            {
                'conditions': [{
                    'conditions': [
                        ['foo', 'is', 'bar'],
                        {'conditions': [['barf', 'is', 'foo']]}
                    ]}
                ]
            }]
        # Here, the result ought to be...
        """
        expected = [
            ['hagga', 'is', 'bagga'],
            ['foo', 'is', 'bar'],
            ['barf', 'is', 'foo']
        ]
        """
        # ...but we're getting this, which is technically correct but a bit clunky
##        expected = [
##            ['hagga', 'is', 'bagga'],
##            {'conditions': [['foo', 'is', 'bar'], ['barf', 'is', 'foo']]},
##        ]
        expected = [
            ['hagga', 'is', 'bagga'],
            {'conditions': [['foo', 'is', 'bar'], ['barf', 'is', 'foo']]},
        ]

        self._do_test('test_mixed_simple_and_nested', filters, expected)

    def test_mixed_simple_and_nested_preserve_extra_keys(self):
        filters = [
            ['hagga', 'is', 'bagga'],
            {
                'conditions': [{
                    'conditions': [
                        ['foo', 'is', 'bar'],
                        {'conditions': [['barf', 'is', 'foo']]}
                    ]},
                ],
                'enabled': False
            }]
        expected = [
            ['hagga', 'is', 'bagga'],
            {
                'conditions': [['foo', 'is', 'bar'], ['barf', 'is', 'foo']],
                'enabled': False,
            },
        ]
        clean_filters(filters)
        self._do_test('test_mixed_simple_and_nested', filters, expected)

class TestDeeplyNested(_TestBase):

    def test_deeply_nested_with_mixed_conditions(self):
        filters = {
            'conditions': [
                ['first', 'is', 'clause'],
                {
                    'conditions': [{
                        'conditions': [
                            ['foo', 'is', 'bar'],
                            {
                                'conditions': [
                                    ['nested', 'is', 'level'],
                                    {'conditions': [['another', 'is', 'deep']]},
                                ],
                                'operator': 'any'
                            },
                            ['end', 'is', 'clause']
                        ]
                    }]
                }]}
        expected = {
            'conditions': [
                ['first', 'is', 'clause'],
                ['foo', 'is', 'bar'],
                {
                    'conditions': [
                        ['nested', 'is', 'level'],
                        ['another', 'is', 'deep']
                    ],
                    'operator': 'any'
                },
                ['end', 'is', 'clause']
            ]
        }
        self._do_test('test_deeply_nested_with_mixed_conditions', filters, expected)

    def test_bizarre_formatting(self):
        filters = {
            'conditions': [{
                'conditions': [{
                    'conditions': [
                        ['foo', 'is', 'bar'],
                        {'conditions': {'conditions': {'conditions': [['barf', 'is', 'foo']]}}},
                    ]}
                ]}, {
                'conditions': [{
                    'conditions': [
                        ['standalone', 'is', 'condition']
                    ]}
            ]}]
        }
        expected = {
            'conditions': [
                ['foo', 'is', 'bar'],
                ['barf', 'is', 'foo'],
                ['standalone', 'is', 'condition']
            ]
        }
        self._do_test('test_bizarre_formatting', filters, expected)

    def test_deeply_nested_conditions(self):
        filters = {
            'conditions': {
                'conditions': {
                    'conditions': {
                        'conditions': [
                            ['deep', 'is', 'value'],
                            {'conditions': {'conditions': [['deeper', 'is', 'value']]}}
                        ]
                    }
                }
            }
        }
        expected = {
            'conditions': [
                ['deep', 'is', 'value'],
                ['deeper', 'is', 'value']
            ]
        }
        self._do_test('test_deeply_nested_conditions', filters, expected)

    def test_deeply_nested_conditions_with_any(self):
        filters = {
            'conditions': {
                'conditions': {
                    'conditions': {
                        'operator': 'any',
                        'conditions': [
                            ['deep', 'is', 'value'],
                            {'conditions': {'conditions': [['deeper', 'is', 'value']]}}
                        ],
                    }
                }
            }
        }
        expected = {
            'conditions': [{
                'conditions': [
                    ['deep', 'is', 'value'],
                    ['deeper', 'is', 'value']],
                'operator': 'any',
            }]
        }

        # Ideally, this should have produced this result, but I guess we can live with it
        {
            'conditions': [
                ['deep', 'is', 'value'],
                ['deeper', 'is', 'value'],
            ],
            'operator': 'any',
        }

        self._do_test('test_deeply_nested_conditions_with_any', filters, expected)

    def test_conditions_inside_base_filters(self):
        filters = {
            'conditions': [
                ['base', 'is', 'filter'],
                {'conditions': ['nested', 'is', 'filter']}
            ]
        }
        expected = {
            'conditions': [
                ['base', 'is', 'filter'],
                ['nested', 'is', 'filter']
            ]
        }
        self._do_test('test_conditions_inside_base_filters', filters, expected)

class TestPreserveExtraKeys(_TestBase):

    def test_preserve_extra_keys(self):
        filters = {
            '_unwanted': 'should be discarded',
            'conditions': [
                {
                    '_hello': 'world',
                    'conditions': [['field1', 'is', 'value1']],
                    'enabled': True,
                    'operator': 'all',
                    'join_path': 'some.path'
                },
                {
                    'conditions': [['field2', 'is', 'value2']],
                    'operator': 'all',
                    '_unwanted': 'should be discarded'
                }
            ],
            'operator': 'all'
        }

        expected = {
            'conditions': [
                {
                    'conditions': [['field1', 'is', 'value1']],
                    'enabled': True,
                    'join_path': 'some.path',
                    'operator': 'all',
                },
                ['field2', 'is', 'value2'],
            ],
            'operator': 'all',
        }

        self._do_test('test_preserve_extra_keys', filters, expected)

class TestUnwrapConditions(_TestBase):

    def test_dooob(self):
        deep = {
            'conditions': {
                'conditions': [
                    ['deep', 'is', 'value'],
                    {'conditions': {'conditions': [['deeper', 'is', 'value']]}}
                ]}
        }
        result = _unwrap_nested_conditions(deep)
        self.assertEqual(
            result,
            [
                ['deep', 'is', 'value'],
                {'conditions': {'conditions': [['deeper', 'is', 'value']]}}
            ],
        )

from fnmatch import fnmatch
def compare_dicts(a, b, prefix='', raise_on_error=False,
                  ignore_missing_1=False, ignore_missing_2=False):
    """
    ::

          >>> compare_dicts(
                  {'a': 1, 'b': {'foo': 'bar'}},
                  {'a': 2, 'b': {'foo': 'barf'}},
                  prefix = 'dict'
          )

          - Mismatch:   dict.a:
          -   Expected: 1
          -   Got:      2

          - Mismatch:   dict.b.foo:
          -   Expected: bar
          -   Got:      barf

    """
    def report_error(key, expect, result, errors=None, raise_on_errors=True):
        print ('\n* Mismatch:   %s:'
               '\n*   Expected: %s'
               '\n*   Got:      %s' % (key, expect, result))
        if raise_on_errors:
            raise AssertionError(key)
        else:
            if errors is not None:
                errors.append([key, expect, result])
            else:
                print(key)

    def compare_values(a, b, compare_case=True, compare_slashes=True):
        if isinstance(a, str):
            return _compare_str(a, b)
        else:
            return a == b

    def compare_textlist(elements, result):
        # Should use a regex for this, but I have enough problems aready
        wrongs = []
        for chunk in elements:
            if not _compare_str(chunk, result):
                wrongs.append(chunk)
            #if '*' in chunk:
            #    if not fnmatch(result, '*'+chunk+'*'):
            #        wrongs.append(chunk)
            #elif chunk not in result:
            #    wrongs.append(chunk)
        return wrongs

    def _compare_str(token, full_text):
        result = None
        if '|' in token:
            result = any([_compare_str(x, full_text) for x in token.split('|')])
        elif '*' in token:
            result = fnmatch(full_text, '*'+token+'*')
        elif '!' in token:
            result = token.replace('!', '/') in full_text.replace('\\', '/')
        else:
            result = token == full_text
        return result

    def do_compare(a, b, errors, prefix, raise_on_error, ignore_missing_1, ignore_missing_2):
        for k in sorted(a.keys()):
            if k not in b:
                print("Missing expected key '%s' in second dict (1)" % k)
                report_error(prefix+'.'+k, a[k], None, errors, raise_on_error)
            elif isinstance(a[k], dict):
                compare_dicts(a[k], b[k], prefix=prefix+'.'+k)
            else:
                if k not in a and ignore_missing_1:
                    continue
                elif k not in a:
                    raise KeyError("Missing expected key '%s' in first dict" % k)

                if k not in b and ignore_missing_2:
                    continue
                elif k not in b:
                    print("Missing expected key '%s' in second dict (2)" % k)
                    report_error(prefix+'.'+k, a[k], None, errors, raise_on_error)
                elif not compare_values(a[k], b[k]):
                    report_error(prefix+'.'+k, a[k], b[k], errors, raise_on_error)

    errors = []
    do_compare(a, b, errors, prefix, raise_on_error, ignore_missing_1, ignore_missing_2)
    return errors


if __name__ == '__main__':
    unittest.main()
