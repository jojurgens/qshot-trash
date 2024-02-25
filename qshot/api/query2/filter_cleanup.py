"""


# qshot3

find('User', [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	]
)

find('User', {
	'conditions': [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	],
	'operator': 'any'
	}
)
# .....................................................

# qshot4
find('User', [
	['or', [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	]]]
)


find('User', [
	['or', [
		'status is active',
		'info is_not "Service User"'
	]]]
)
"""
import os, sys
from copy import deepcopy
import helpers as qh # type: ignore

ECHO = False

def convert_str_clauses_to_list2(filter_list, level=0, copy=True, echo=ECHO):
    if copy:
        filter_list = deepcopy(filter_list)
    space = '    ' * level if level else ''
    recursion_args = {'level': level+1, 'copy': False, 'echo': echo}

    for i, item in enumerate(filter_list):

        if isinstance(item, dict):# and 'conditions' in item:
            print('{space}item is dict, recursing... ({item})'.format(**locals()))
            item['conditions'] = convert_str_clauses_to_list2(
                item['conditions'], **recursion_args
            )

        elif isinstance(item, list):
            if item[0]=='or':
                msg = '{space}start new OR clause on {item}'.format(**locals())
                if msg=="    start new OR clause on ['or', ['sec_per_day', 'is', 4.55], ['audio_offset', 'is', 25]]":
                    msg
                qh.debug_print(msg, echo)
                if not isinstance(item[1], list):
                    raise ArithmeticError(
                        'Filter format error - second element must be list: %s' % item
                    )
                if not len(item)==2:
                    raise ArithmeticError(
                        'Filter format error - to many elements in list: %s' % item
                    )
                assert len(item)==2, 'Filter fornmat error on %s' % item[1]
                # easy to make error here:
                # ['or', ['a', 'is', 1], ['b', 'is', 2]]
                # should have been ['or', [['a', 'is', 1], ['b', 'is', 2]]]
                # fixme: raise here. Trying to magically convert it is just gonna make things buggier for now
                convert_remainder = convert_str_clauses_to_list2(
                    item[1], **recursion_args
                )
                filter_list[i] = ['or', convert_remainder]


            elif qh.is_single_clause_list(item):
                filter_list[i] = item
                qh.debug_print(
                    '{space}happy fickball: {item}'.format(**locals()), echo
                )

            else:
                qh.debug_print(
                    '{space}dig into list on "({item}"'.format(**locals()), echo
                )
                recursy = convert_str_clauses_to_list2(
                    item, **recursion_args
                )
                filter_list[i] = recursy
                qh.debug_print(
                    '{}finished OR clause; got: "{}"'.format(space + '  ', recursy), echo,
                )

        elif isinstance(item, str):# and item!='or':
            assert item != 'or'
            splat = item.split(' ')
            filter_list[i] = splat
            _highlighted = qh.highlight_item_in_list(filter_list, i)
            qh.debug_print(
                '{space}str to list: "{item:}": split -> {splat}, add to list[{i}] - result {_highlighted}'
                .format(**locals()), echo
            )
##        elif isinstance(item, list):
##            if item[0] == 'or':
##                print('{space}start new OR clause ({item}')
##                filter_list[i] = ['or', []]
##                clauses = item[1:]
##                if len(clauses)==3 and clauses[1] in ('is', 'is_not'):
##                    filter_list[i][1] = clauses
##                else:
##                    _do_stuff(filter_list, i, clauses)
##            else:
##                if len(item)==3 and item[1] in ('is', 'is_not'):
##                    pass
##                else:
##                    _do_stuff(filter_list, i, item)
    return filter_list


##def _do_stuff(filter_list, i, clauses):
##    for clause in clauses:
##        if isinstance(clause, list):
##            if len(clause)==3 and clause[1] in ('is', 'is_not'):
##                filter_list[i][1].append(clause)
##            else:
##                filter_list[i][1] = comvert_str_clauses_to_list(clause)
##        else:
##            filter_list[i][1].append(clause.split())
##
##def text_t0_list(text, guess_digits=True):
##    ""

# ......................................................................................


if __name__=='__main__':
    from filter_cleanup_old import comvert_str_clauses_to_list # type: ignore
    old_result = comvert_str_clauses_to_list(testdata.DEMO_FILTERS)
    assert old_result == testdata.DEMO_FILTERS_EXPECT


    # with wrongness, which old converter dealt with
    wrongy = deepcopy(testdata.DEMO_FILTERS)
    assert wrongy[2][1][5] == ['or', [['d', 'is', 4], ['e', 'is', 5]]]
    wrongy[2][1][5] = ['or', ['d', 'is', 4], ['e', 'is', 5]]
    correct_result_with_wrong_data = comvert_str_clauses_to_list(testdata.DEMO_FILTERS)
    assert correct_result_with_wrong_data == testdata.DEMO_FILTERS_EXPECT

    new_result = convert_str_clauses_to_list2(testdata.DEMO_FILTERS)
    assert new_result == testdata.DEMO_FILTERS_EXPECT

# ......................................................................................

# And THEN some!

converted_filterlist2 = convert_str_clauses_to_list2(testdata.SHOT_FILTERS)
assert converted_filterlist2 == testdata.SHOT_FILTERS_EXPECT

BAGGA2 = [
    ['or', ['seqname is seq1', ['scenename', 'is', 'scn1']]],
    ['or', [['title', 'is', 'My Shot'], 'description is megaBigNiceShot']],
    [
        'or',
        [
            ['status', 'is', 'ip'],
            'priority is 22',
            ['or', ['time_of_day is evening', ['location', 'is', 'Hell']]],
            [
                'or',
                [
                    'cut_duration is 121',
                    ['cut_in', 'is', 2],
                    ['or', ['edit_in is 22', ['edit_out', 'is', 32]]],
                ],
            ],
            {'conditions': ['fps is 42', 'audio is wav'], 'operator': 'all'},
            ['or', [['sec_per_day', 'is', 4.55], ['audio_offset', 'is', 25]]],
        ],
    ],
]


SHOT_FILTERS2 = deepcopy(testdata.SHOT_FILTERS)
SHOT_FILTERS2[2][1][5] = ['or', [['sec_per_day', 'is', 4.55], ['audio_offset', 'is', 25]]]
converted_filterlist = convert_str_clauses_to_list2(SHOT_FILTERS2)
assert converted_filterlist2 == testdata.SHOT_FILTERS_EXPECT