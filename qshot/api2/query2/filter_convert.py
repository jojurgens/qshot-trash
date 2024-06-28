import os, sys
import pprint
from copy import deepcopy
try:
    import helpers as qh # type: ignore
except:
    from qshot.api.query2 import helpers as qh

DEMO_DATA = [
    ['or', [['a1-a', 'is', 1], ['a1-b', 'is', 2]]], # DEMO_DATA[0],  clausedict['conditions'][0]
    ['or', [['a2-a', 'is', 3], ['a2-b', 'is', 4]]], # DEMO_DATA[1],  clausedict['conditions'][1]
    [['a3-a', 'is', 5], ['a3-b', 'is', 6]],         # DEMO_DATA[2],  clausedict['conditions'][2]
    [
        'or',                                       # DEMO_DATA[3][0],  clausedict['conditions'][3]['operator']
        [
            ['b1', 'is', 7],                        # DEMO_DATA[3][1][0],  clausedict['conditions'][3]['conditions'][0]
            ['b2', 'is', 8],                        # DEMO_DATA[3][1][1],  clausedict['conditions'][3]['conditions'][1]



            [
                [['b3-a', 'is',  9]],              # DEMO_DATA[3][1][2],  clausedict['conditions'][3]['conditions'][2]
                [['b3-b', 'is', 10]]
            ],


            ['or', [['b4-a', 'is', 'or'],
                    ['b4-or-2', 'is', 'orr']]],
            [
                'or',
                [
                    ['3a', 'is', '1'], # 7
                    ['3b', 'is', 2],   # 8
                    ['or', [['4a', 'is', '1'], ['4b', 'is', 2]]], # 9
                    [
                        ['NISSE', 'is', '1'],
                        ['BOLLE', 'is', 2]
                    ],
                    ['NISSE2', 'is', '1'],
                    ['BOLLE2', 'is', 2]
                ],
            ],
            {
                'conditions': [['c', 'is', '3'],
                               ['kk', 'is', 'foo']], # 10 FUUUUUCK
                'operator': 'all',
            },
            ['or', [['PREVIOUS_FUCKED', 'is', True], ['e', 'is', 5]]], # 11
        ],
    ],

]

EXPECT_RESULT = {
    'conditions': [
        {'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]], 'operator': 'any'},
        {'conditions': [['a2-a', 'is', 3], ['a2-b', 'is', 4]], 'operator': 'any'},
        {'conditions': [['a3-a', 'is', 5], ['a3-b', 'is', 6]], 'operator': 'all'},
        {
            'conditions': [
                ['b1', 'is', 7],
                ['b2', 'is', 8],
                {
                    'conditions': [
                        {'conditions': [['b3-a', 'is', 9]], 'operator': 'all'},
                        {'conditions': [['b3-b', 'is', 10]], 'operator': 'all'},
                    ],
                    'operator': 'all',
                },
                {
                    'conditions': [['b4-a', 'is', 'or'], ['b4-or-2', 'is', 'orr']],
                    'operator': 'any',
                },
                {
                    'conditions': [
                        ['3a', 'is', '1'],
                        ['3b', 'is', 2],
                        {
                            'conditions': [['4a', 'is', '1'], ['4b', 'is', 2]],
                            'operator': 'any',
                        },
                        {
                            'conditions': [['NISSE', 'is', '1'], ['BOLLE', 'is', 2]],
                            'operator': 'all',
                        },
                        ['NISSE2', 'is', '1'],
                        ['BOLLE2', 'is', 2],
                    ],
                    'operator': 'any',
                },
                {
                    'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']],
                    'operator': 'all',
                },
                {
                    'conditions': [['PREVIOUS_FUCKED', 'is', True], ['e', 'is', 5]],
                    'operator': 'any',
                },
            ],
            'operator': 'any',
        },
    ],
    'operator': 'all',
}


OPERATORS = [
    'between', 'conditions', 'contains', 'custom_search', 'endswith', 'is', 'is_not',
    'larger', 'larger_or_equal', 'not_between', 'not_contains', 'not_endswith', 'not_startswith',
    'on', 'on_date', 'smaller', 'smaller_or_equal', 'startswith'
]
ECHO = False
_PRINT = qh.debug_print

def is_single_clause_list(item): # item = subitem
    return (
        isinstance(item, list)
        and len(item) == 3
        and isinstance(item[0], str)
        and item[1] in OPERATORS
    )
def is_filterdict(item):
    return isinstance(item, dict) and 'conditions' in item

def convert_to_clause_dict(filter_list, level=0, copy=True, echo=ECHO, operator=''):
    if copy:
        filter_list = deepcopy(filter_list)

    recursion_args = {'level': level+1, 'copy': True, 'echo': echo}
    RECURSE        = convert_to_clause_dict
    extra_linebreak = '\n' if level == 0 else ''
    count          = len(filter_list)-1
    space          = '    ' * level if level else ''
    levelstr       = 'L%i ' % level
    #if echo:
    _PRINT = lambda x: qh.debug_print
    #else:
    #    _PRINT = lambda x: x

    del copy#, echo


    if not operator:
        assert level==0
        # decide the initial operartor at the top level
        if isinstance(filter_list, dict):
            operator = filter_list['operator']
        elif filter_list[0] == 'or':
            operator = 'any'
        else:
            operator='all'

    if filter_list[0] == 'or':
        assert len(filter_list)==2
        assert len(filter_list)==2
        assert isinstance(filter_list[1], list)
        result = RECURSE(filter_list[1], operator='any', **recursion_args)
        return result

    else:
        result = {
            'conditions': [],
            'operator': operator
        }

        # .......................................................................
        for i, item in enumerate(filter_list):
            prefix = ' {i}/{count}: '.format(**locals())
            print(
                '{extra_linebreak}{space}{levelstr}{prefix}A0: Doing element {i} of {count}: OR\n'
                '{space}         {item}'
                .format(**locals())
            )
            if isinstance(item, list):
                if item[0] == 'or':
                    #result['operator'] = 'or'
                    assert len(item)==2
                    assert isinstance(item[1], list)
                    foo = RECURSE(item[1], operator='any', **recursion_args)
                    result['conditions'].append(foo)
                    del foo
                else:
                    if is_single_clause_list(item):
                        result['conditions'].append(item)

                    else:
                        foo = RECURSE(item, operator='all', **recursion_args)
                        result['conditions'].append(foo)
                        del foo

            elif isinstance(item, dict) and 'conditions' in item:
                dict_conditions = []
                for cond_item in item['conditions']:
                    if is_single_clause_list(cond_item):
                        dict_conditions.append(cond_item)
                    elif isinstance(cond_item, dict):
                        if cond_item=={'conditions': [['a3-a', 'is', 5], ['a3-b', 'is', 6]], 'operator': 'all'}:
                            cond_item
                        foo = RECURSE(
                            cond_item['conditions'],
                            operator = cond_item['operator'],
                            **recursion_args
                        )
                        dict_conditions.append(foo)
                    else:
                        foo = RECURSE(cond_item, **recursion_args)
                        dict_conditions.append(foo)
                        del foo
                    del cond_item

                result['conditions'].append({
                    'operator': item['operator'],
                    'conditions': dict_conditions
                })
                #del dict_conditions


##            elif isinstance(item, dict) and 'conditions' in item:
##                dict_conditions = []
##                for cond_item in item['conditions']:
##                    if is_single_clause_list(cond_item):
##                        dict_conditions.append(cond_item)
##                    elif isinstance(cond_item, list):
##                        foo = RECURSE(cond_item, **recursion_args)
##                        dict_conditions.append(foo)
##                        del foo
##                    del cond_item
##                else:
##                    if cond_item=={'conditions': [['a3-a', 'is', 5], ['a3-b', 'is', 6]], 'operator': 'all'}:
##                        cond_item
##                    foo = RECURSE(
##                        cond_item['conditions'],
##                        operator=cond_item['operator'],
##                        **recursion_args
##                    )
##                    dict_conditions.append(foo)

                result['conditions'].append({
                    'operator': item['operator'],
                    'conditions': dict_conditions
                })
                del dict_conditions

        return result

def convert_clause_dict_to_filter_list( clausedict):
    """
    Converts a clause dictionary to a filter list.

    Args:
    clausedict (dict or list): The clause dictionary to be converted.

    Returns:
    list: The converted filter list.
    """
    if isinstance( clausedict, dict) and 'conditions' in  clausedict:
        operator = clausedict['operator']
        conditions = clausedict['conditions']
        if operator == 'all':
            return [convert_clause_dict_to_filter_list(cond) for cond in conditions]
        elif operator == 'any':
            return ['or', [convert_clause_dict_to_filter_list(cond) for cond in conditions]]
    elif isinstance( clausedict, list):
        # This assumes that a list is already in filter list format
        return  clausedict
    else:
        raise TypeError("Input must be either a clause dictionary or a filter list")




import unittest

class TestMain(unittest.TestCase):
    def test_main(self):
        clausedict = convert_to_clause_dict(DEMO_DATA)
        assert clausedict == EXPECT_RESULT

    def test_stuff(self):
        clausedict = convert_to_clause_dict(DEMO_DATA)

        assert DEMO_DATA[0][0] == 'or'
        assert  clausedict['conditions'][0]['operator'] == 'any'
        assert DEMO_DATA[0][1][0] \
               == clausedict['conditions'][0]['conditions'][0] \
               == ['a1-a', 'is', 1]

        assert DEMO_DATA[3][0] == 'or'
        assert  clausedict['conditions'][3]['operator'] == 'any'
        assert DEMO_DATA[3][1][0] \
               == clausedict['conditions'][3]['conditions'][0] \
               == ['b1', 'is', 7]

        assert  DEMO_DATA[3][1][0] \
                == clausedict['conditions'][3]['conditions'][0] \
                == ['b1', 'is', 7]

        assert DEMO_DATA[3][1][2] == [
            [['b3-a', 'is', 9]], [['b3-b', 'is', 10]]
        ]
        assert clausedict['conditions'][3]['conditions'][2] == {
            'conditions': [
                {'conditions': [['b3-a', 'is', 9]], 'operator': 'all'},
                {'conditions': [['b3-b', 'is', 10]], 'operator': 'all'}
            ],
            'operator': 'all'
        }

        import unittest

def is_single_clause_list(item):
    # Dummy implementation, replace with actual logic
    return isinstance(item, list) and len(item) == 3 and isinstance(item[2], (int, str, bool))

class TestConvertToClauseDict(unittest.TestCase):

    def test_basic_conversion(self):
        filter_list = [['a1-a', 'is', 1], ['a1-b', 'is', 2]]
        expected = {
            'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]],
            'operator': 'all'
        }
        self.assertEqual(convert_to_clause_dict(filter_list), expected)

    def test_or_operator(self):
        filter_list = ['or', [['a1-a', 'is', 1], ['a1-b', 'is', 2]]]
        expected = {
            'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]],
            'operator': 'any',
        }
        result = convert_to_clause_dict(filter_list)
        self.assertEqual(result, expected)

    def test_nested_conditions(self):
        filter_list = [
            'or',
            [
                [['a1-a', 'is', 1], ['a1-b', 'is', 2]],
                [['a2-a', 'is', 3], ['a2-b', 'is', 4]],
            ],
        ]
        expected = {
            'conditions': [
                {
                    'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]],
                    'operator': 'all',
                },
                {
                    'conditions': [['a2-a', 'is', 3], ['a2-b', 'is', 4]],
                    'operator': 'all',
                },
            ],
            'operator': 'any',
        }
        fite = {
            'conditions': [ # ONE TOO MANY!
                {
                    'conditions': [
                        {
                            'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]],
                            'operator': 'all',
                        },
                        {
                            'conditions': [['a2-a', 'is', 3], ['a2-b', 'is', 4]],
                            'operator': 'all',
                        },
                    ],
                    'operator': 'all',
                }
            ],
            'operator': 'any',
        }
        result = convert_to_clause_dict(filter_list)
        self.assertEqual(result, expected)

    def test_complex_structure(self):
        filter_list = [
            ['or', [['a1-a', 'is', 1], ['a1-b', 'is', 2]]],
            [['a2-a', 'is', 3], ['a2-b', 'is', 4]],
            {
                'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']],
                'operator': 'all'
            }
        ]
        expected = {
            'conditions': [
                {'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]], 'operator': 'any'},
                {'conditions': [['a2-a', 'is', 3], ['a2-b', 'is', 4]], 'operator': 'all'},
                {'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']], 'operator': 'all'}
            ],
            'operator': 'all'
        }
        self.assertEqual(convert_to_clause_dict(filter_list), expected)




    def test_nested_or_with_condition_dicts(self):
        filter_list = [
            'or',
            [
                {'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]], 'operator': 'all'},
                {'conditions': [['a2-a', 'is', 3], ['a2-b', 'is', 4]], 'operator': 'all'}
            ]
        ]
        expected = {
            'conditions': [
                {'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]], 'operator': 'all'},
                {'conditions': [['a2-a', 'is', 3], ['a2-b', 'is', 4]], 'operator': 'all'}
            ],
            'operator': 'any'
        }
        self.assertEqual(convert_to_clause_dict(filter_list), expected)

    def test_deeply_nested_mix(self):
        filter_list = [
            'or',
            [
                [
                    'or',
                    [
                        ['a-1', 'is', 1],
                        ['a-2', 'is', 2]
                    ]
                ],
                {
                    'conditions': [
                        ['b-1', 'is', 3],
                        ['b-2', 'is', 4],
                        {'conditions': [['c-1', 'is', 5], ['c-2', 'is', 6]], 'operator': 'all'}
                    ],
                    'operator': 'all'
                }
            ]
        ]
        expected = {
            'conditions': [
                {
                    'conditions': [['a1-a', 'is', 1], ['a1-b', 'is', 2]],
                    'operator': 'any',
                },
                {
                    'conditions': [
                        ['a2-a', 'is', 3],
                        ['a2-b', 'is', 4],
                        {
                            'conditions': [['a3-a', 'is', 5], ['a3-b', 'is', 6]],
                            'operator': 'all',
                        },  # BOLLE
                    ],
                    'operator': 'all',
                },
            ],
            'operator': 'any',
        }
        result = convert_to_clause_dict(filter_list, echo=True)
        self.assertEqual(convert_to_clause_dict(filter_list), expected)

    # Add more complex test cases as needed

if __name__ == '__main__':
    unittest.main()