
import os, sys
import unittest
from copy import deepcopy
from qshot.lib.qdebug import black_format

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

BAGGA = [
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
            ['or', ['sec_per_day', 'is', 4.55], ['audio_offset', 'is', 25]],
        ],
    ],
]
from qshot.api2 import find2
import qshot.sql.model as m
from qshot.api.query2 import filter_cleanup as cleanup
from qshot.api.query2 import filter_convert as convert

converted_filterlist = cleanup.comvert_str_clauses_to_list(BAGGA)
assert converted_filterlist == [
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
converted_filterlist2 = cleanup.comvert_str_clauses_to_list2(BAGGA)
assert converted_filterlist == converted_filterlist2



filterdict = convert.convert_to_clause_dict(converted_filterlist)
black_format(filterdict)
hoomo = find2('Shot', filterdict)
hoomo