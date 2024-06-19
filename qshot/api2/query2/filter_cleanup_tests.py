DEMO_FILTERS = [
    ['or', ['a is 1', ['b', 'is', 2]]],
    ['or', [['b', 'is', 2], 'a is 1']],
    [
        'or',
        [
            ['1a', 'is', 2],
            '1b is 1',
            ['or', ['2a is nice', ['2b', 'is', 'pung']]],
            [
                'or',
                [
                    '3a is 1',
                    ['3b', 'is', 2],
                    ['or', ['4a is 1', ['4b', 'is', 2]]],
                ],
            ],
            {'conditions': ['c is 3', 'kk is foo'], 'operator': 'all'},
            ['or', [['d', 'is', 4], ['e', 'is', 5]]],
        ],
    ],
]

DEMO_FILTERS_EXPECT = [
    ['or', [['a', 'is', '1'], ['b', 'is', 2]]],
    ['or', [['b', 'is', 2], ['a', 'is', '1']]],
    [
        'or',
        [
            ['1a', 'is', 2],
            ['1b', 'is', '1'],
            ['or', [['2a', 'is', 'nice'], ['2b', 'is', 'pung']]],
            [
                'or',
                [
                    ['3a', 'is', '1'],
                    ['3b', 'is', 2],
                    ['or', [['4a', 'is', '1'], ['4b', 'is', 2]]],
                ],
            ],
            {'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']], 'operator': 'all'},
            ['or', [['d', 'is', 4], ['e', 'is', 5]]],
        ],
    ],
]
# ......................................................................................

SHOT_FILTERS = [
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

SHOT_FILTERS_EXPECT = [
	['or', [['seqname', 'is', 'seq1'], ['scenename', 'is', 'scn1']]],
	['or', [['title', 'is', 'My Shot'], ['description', 'is', 'megaBigNiceShot']]],
	[
		'or',
		[
			['status', 'is', 'ip'],
			['priority', 'is', '22'],
			['or', [['time_of_day', 'is', 'evening'], ['location', 'is', 'Hell']]],
			[
				'or',
				[
					['cut_duration', 'is', '121'],
					['cut_in', 'is', 2],
					['or', [['edit_in', 'is', '22'], ['edit_out', 'is', 32]]],
				],
			],
			{
				'conditions': [['fps', 'is', '42'], ['audio', 'is', 'wav']],
				'operator': 'all',
			},
			['or', [['sec_per_day', 'is', 4.55], ['audio_offset', 'is', 25]]],
		],
	],
]


# ......................................................................................
from copy import deepcopy
import filter_cleanup
from filter_cleanup import convert_strclause_to_listclause # type: ignore


def test_basic():
    assert convert_strclause_to_listclause(
        ['or', ['a is 1', ['b', 'is', 2]]]
    ) == ['or', [['a', 'is', '1'], ['b', 'is', 2]]]

    assert convert_strclause_to_listclause(
        [['or', ['a is 1', ['b', 'is', 2]]]]
    ) == [['or', [['a', 'is', '1'], ['b', 'is', 2]]]]

    assert convert_strclause_to_listclause(
        {'conditions': ['c is 3', 'kk is foo'], 'operator': 'all'}
    ) == {'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']], 'operator': 'all'}

    assert convert_strclause_to_listclause(
        [{'conditions': ['c is 3', 'kk is foo'], 'operator': 'all'}]
    ) == [{'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']], 'operator': 'all'}]

    convert_strclause_to_listclause([
            ['foo', 'is', 'bah'],
            'bang is boom',
            {'conditions': ['c is 3', 'kk is foo'], 'operator': 'all'},
        ]
    ) == [['foo', 'is', 'bah'],
          ['bang', 'is', 'boom'],
          {'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']], 'operator': 'all'}]


def test_dummy_filters():
    result = convert_strclause_to_listclause(DEMO_FILTERS)
    assert result == DEMO_FILTERS_EXPECT

    result = convert_strclause_to_listclause(DEMO_FILTERS)
    assert result == DEMO_FILTERS_EXPECT


    # with wrongness, which old converter dealt with
    wrongy = deepcopy(DEMO_FILTERS)
    assert wrongy[2][1][5] == ['or', [['d', 'is', 4], ['e', 'is', 5]]]
    wrongy[2][1][5] = ['or', ['d', 'is', 4], ['e', 'is', 5]]
    try:
        convert_strclause_to_listclause(wrongy)
    except Exception as err:
        assert str(err) == (
            "Filter format error - to many elements in list:"
            " ['or', ['d', 'is', 4], ['e', 'is', 5]]"
        )


def test_shot_filters():
    shotsfilters_2 = deepcopy(SHOT_FILTERS)
    shotsfilters_2[2][1][5] = ['or', [['sec_per_day', 'is', 4.55], ['audio_offset', 'is', 25]]]
    shotsfilters_result2 = convert_strclause_to_listclause(shotsfilters_2)
    assert shotsfilters_result2 == SHOT_FILTERS_EXPECT

def doctest():
    import doctest
    doctest.testmod(optionflags=doctest.ELLIPSIS, verbose=False)


if __name__=='__main__':
    test_basic()
    test_dummy_filters()
    test_shot_filters()
    doctest()
    print('All tests passed')