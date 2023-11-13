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