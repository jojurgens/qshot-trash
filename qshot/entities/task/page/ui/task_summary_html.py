# -*- coding: utf-8-*-

# Must put html in separate file, due to bug in WingIde's debugger
TASK_SUMMARY_BASIC = u'''
`table border="0"^
`tr^{tdr}{f}Artist: {/f}`/td^`td^ {usernames}`/td^`/tr^
`tr^{tdr}{f}Status: {/f}`/td^`td^ {status_icon} {status_name} `/td^`/tr^
`tr^{tdr}{f}Status Changed: {/f}`/td^`td^{status_changed_str} `/td^`/tr^
`/table^'''

TASK_SUMMARY = u'''
`table border="0"^
`tr^{tdr}{f}Artist: {/f}`/td^`td^ {usernames}`/td^`/tr^
`tr^{tdr}{f}Status: {/f}`/td^`td^ {status_icon} {status_name} `/td^`/tr^
`tr^{tdr}{f}Status Changed: {/f}`/td^`td^{status_changed_str} `/td^`/tr^
`!-- xxx --^
`tr^{tdr}{f}Start Date: {/f}`/td^`td^ {start_date_pretty}`/td^`/tr^
`tr^{tdr}{f}Due Date: {/f}`/td^`td^ {due_date_pretty}`/td^`/tr^
`tr^{tdr}{f}Duration: {/f}`/td^`td^ {duration} days{/td}`/tr^
`tr^{tdr}{f}Bid Days: {/f}`/td^`td^ {bid_days}`/td^`/tr^
`/table^'''


TASK_STATUS_ROW = """
        `tr^ `!-- 939fje --^
		    `td align=right^
			    `b^{status_name}`/b^ {status_icon}
			`/td^
			`td^
			    - {percent}% ({shot_count} {shotsss})
			`/td^
		`/tr^"""

TASK_OINKA_BOINKA = """
        `tr^{tdr}{f}Status Changed: {/f}`/td^`td^{status_changed_str} `/td^`/tr^
        `tr^{tdr}{f}Days:        {/f}`/td^`td^ {worked}      `/td^`/tr^
        `tr^{tdr}{f}Actual Days: {/f}`/td^`td^ {actual_days} {/td}`/tr^
        `tr^{tdr}{f}From:        {/f}`/td^`td^ {start}       `/td^`/tr^
        `tr^{tdr}{f}To:          {/f}`/td^`td^ {end}         `/td^`/tr^
        """

'`tr^{tdr}{f}All Artists:{/f}`/td^`td^'

TASK_HOOOOOBA = """
`head^
  `style type="text/css"^
    td { font-size: 12px;
	     width: 250px;
	     font-family: Arial, Verdana, sans-serif; }
  `/style^
`/head^
`body^
    `table border=0 cellspacing=0^"""


"""
{u'_metadata': u"{'days': [{'date': '2014-06-03', 'hours': '7.67', 'text': '2014-06-03 - Yaprak Morali Austnes: 7.7 hours', 'user': 'Yaprak Morali Austnes', 'activity': 'anim_q002.5_yaprak'}, {'date': '2014-06-05', 'hours': '1.68', 'text': '2014-06-05 - Vibeke Cleaverley Rodriguez: 1.7 hours', 'user': 'Vibeke Cleaverley Rodriguez', 'activity': 'anim_q002.5_vibeke'}, {'date': '2014-06-05', 'hours': '4.60', 'text': '2014-06-05 - Yaprak Morali Austnes: 4.6 hours', 'user': 'Yaprak Morali Austnes', 'activity': 'anim_q002.5_yaprak'}, {'date': '2014-06-06', 'hours': '1.50', 'text': '2014-06-06 - Yaprak Morali Austnes: 1.5 hours', 'user': 'Yaprak Morali Austnes', 'activity': 'anim_q002.5_yaprak'}, {'date': '2014-06-09', 'hours': '2.82', 'text': '2014-06-09 - Vibeke Cleaverley Rodriguez: 2.8 hours', 'user': 'Vibeke Cleaverley Rodriguez', 'activity': 'anim_q002.5_vibeke'}, {'date': '2014-06-10', 'hours': '1.50', 'text': '2014-06-10 - Yaprak Morali Austnes: 1.5 hours', 'user': 'Yaprak Morali Austnes', 'activity': 'anim_q002.5_yaprak'}, {'date': '2014-06-18', 'hours': '2.15', 'text': '2014-06-18 - Vibeke Cleaverley Rodriguez: 2.2 hours', 'user': 'Vibeke Cleaverley Rodriguez', 'activity': 'anim_q002.5_vibeke'}, {'date': '2014-06-24', 'hours': '1.37', 'text': '2014-06-24 - Vibeke Cleaverley Rodriguez: 1.4 hours', 'user': 'Vibeke Cleaverley Rodriguez', 'activity': 'anim_q002.5_vibeke'}, {'date': '2014-09-01', 'hours': '4.00', 'text': '2014-09-01 - Yaprak Morali Austnes: 4.0 hours', 'user': 'Yaprak Morali Austnes', 'activity': 'anim_q002.5_yaprak'}, {'date': '2014-09-17', 'hours': '1.31', 'text': '2014-09-17 - Vibeke Cleaverley Rodriguez: 1.3 hours', 'user': 'Vibeke Cleaverley Rodriguez', 'activity': 'anim_q002.5_vibeke'}, {'date': '2014-10-07', 'hours': '5.00', 'text': '2014-10-07 - Yaprak Morali Austnes: 5.0 hours', 'user': 'Yaprak Morali Austnes', 'activity': 'anim_q002.5_yaprak'}, {'date': '2014-10-08', 'hours': '2.00', 'text': '2014-10-08 - Yaprak Morali Austnes: 2.0 hours', 'user': 'Yaprak Morali Austnes', 'activity': 'anim_q002.5_yaprak'}, {'date': '2014-10-09', 'hours': '1.00', 'text': '2014-10-09 - Yaprak Morali Austnes: 1.0 hours', 'user': 'Yaprak Morali Austnes', 'activity': 'anim_q002.5_yaprak'}, {'date': '2015-05-22', 'hours': '3.85', 'text': '2015-05-22 - Khim Roger Tengesdal: 3.9 hours', 'user': 'Khim Roger Tengesdal', 'activity': 'anim_q002.5_yaprak'}, {'date': '2015-06-01', 'hours': '4.58', 'text': '2015-06-01 - Khim Roger Tengesdal: 4.6 hours', 'user': 'Khim Roger Tengesdal', 'activity': 'anim_q002.5_yaprak'}, {'date': '2015-06-03', 'hours': '0.83', 'text': '2015-06-03 - Khim Roger Tengesdal: 0.8 hours', 'user': 'Khim Roger Tengesdal', 'activity': 'anim_q002.5_yaprak'}], 'summary': [{'start': '2014-06-03', 'days': 3.6000000000000001, 'end': '2014-10-09', 'user': 'Yaprak', 'actual_days': 8}, {'start': '2014-06-05', 'days': 1.2, 'end': '2014-09-17', 'user': 'Vibeke', 'actual_days': 5}, {'start': '2015-05-22', 'days': 1.2, 'end': '2015-06-03', 'user': 'Khim', 'actual_days': 3}]}",
 u'_note_count': u"{'open_comment': 0, 'open': 1, 'open_todo': 1, 'closed': 0, 'open_sticky': 0}",
 u'bid_days': 34.3,
 u'code': u'q002.5_s005.0_anim',
 u'due_date': datetime.datetime(2014, 10, 10, 13, 0),
 u'duration': 0.0,
 u'duration_str': None,
 'entity_type': 'Task',
 'hello': '393012',
 u'id': 25622L,
 'metadata': {'days': [{'activity': 'anim_q002.5_yaprak',
                        'date': '2014-06-03',
                        'hours': '7.67',
                        'text': '2014-06-03 - Yaprak Morali Austnes: 7.7 hours',
                        'user': 'Yaprak Morali Austnes'},
                       {'activity': 'anim_q002.5_vibeke',
                        'date': '2014-06-05',
                        'hours': '1.68',
                        'text': '2014-06-05 - Vibeke Cleaverley Rodriguez: 1.7 hours',
                        'user': 'Vibeke Cleaverley Rodriguez'},
						...
                       {'activity': 'anim_q002.5_yaprak',
                        'date': '2015-06-03',
                        'hours': '0.83',
                        'text': '2015-06-03 - Khim Roger Tengesdal: 0.8 hours',
                        'user': 'Khim Roger Tengesdal'}],
              'summary': [{'actual_days': 8,
                           'days': 3.6,
                           'end': '2014-10-09',
                           'start': '2014-06-03',
                           'user': 'Yaprak'},
                          {'actual_days': 5,
                           'days': 1.2,
                           'end': '2014-09-17',
                           'start': '2014-06-05',
                           'user': 'Vibeke'},
                          {'actual_days': 3,
                           'days': 1.2,
                           'end': '2015-06-03',
                           'start': '2015-05-22',
                           'user': 'Khim'}]},
 'note_count': {'closed': 0,
                'open': 1,
                'open_comment': 0,
                'open_sticky': 0,
                'open_todo': 1},
 u'projectname': u'knutsen',
 u'remaining': 28.2,
 u'shot_id': 17457L,
 u'start_date': datetime.datetime(2014, 10, 10, 13, 0),
 u'status': u'fin',
 u'step': u'anim',
 u'usernames': u'Frode',
 u'worked': 6.1}
"""

##from qshot.api.find import find
##import qshot
##
##shots = find('Shot',
##             projectname = 'knutsen',
##             seqname = ('q025.0', 'q026.0', 'q027.0', 'q035.0', 'q036.0', 'q037.0', 'q038'),
##             joinedload = ['tasks'],
##             return2 = True)
##
##"""
##ANIM bid days genereres fra sekvensens lengde og en output på 4 sekunder pr. dag. Oppgi verdien i dager. (Siden vi ikke tracker BLOCK som et eget steg i Tripletex, hopper vi over den i første omgang her.) All tiden legges inn i ANIM, og det er ANIM som definerer sluttdato.
##
##LIGHT genereres fra (antall shots i sekvensen * 1,6)/ 7,5 for å få tallet i dager
## eks: 10 shots * 1,6 gir 16 timer / 7,5 gir BID DAYS: 2,13
##
##COMP genereres fra (antall shots i sekvensen * 1,2)/ 7,5
## eks 10 shots * 1,2 gir 12 timer / 7,5 gir BID DAYS: 1,6
##"""
##fps = 24
##for shot in shots.records:
##	frames = shot.cut_duration
##	for task in shot.tasks:
##		if task.step == 'anim':
##			frames_per_day = float(4 * 24) # seconds * frames
##			bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
##			print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))
##
##		if task.step == 'anim':
##			frames_per_day = float(4 * 24) # seconds * frames
##			bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
##			print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))
##
##shots_by_seq = {}
##for s in shots.records:
##	shots_by_seq.setdefault(s.seqname, [])
##	shots_by_seq[s.seqname].append(s)
##
##for seq, shotss in shots_by_seq.items():
##	for t
##s