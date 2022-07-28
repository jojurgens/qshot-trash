#!/usr/bin/python
# -*- coding: utf-8-*-
from __future__ import print_function
from __future__ import division
import os, sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

"""
ANIM
sequence_seconds / 5


LIGHT genereres fra (antall shots i sekvensen * 1,6)/ 7,5 for å få tallet i dager
 eks: 10 shots * 1,6 gir 16 timer / 7,5 gir BID DAYS: 2,13


COMP genereres fra (antall shots i sekvensen * 1,2)/ 7,5
 eks 10 shots * 1,2 gir 12 timer / 7,5 gir BID DAYS: 1,6

"""
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True

##EXCLUDE = [
##    ('q058.0','anim'),
##    ('lalalal','light')
##]

def set_bid_days(shots):
	tasks = {}
	changes = []
	sequence_seconds = shots[0].sequence.cut_duration // 24

	for s in shots:
		if not s.sequence.old_name:
			print('Sequence sec per day not set on',s.seqname)
			return []
		for t in s.tasks:
			tasks.setdefault(t.step,[])
			tasks[t.step].append(t)

	for t in tasks['anim']:
##		if (s.seqname, 'anim') in EXCLUDE:
##			continue
		try:
			sec_per_day = float(s.sequence.old_name)
		except:
			continue
		bid_days = round((sequence_seconds // sec_per_day), 1)

		if t.bid_days != bid_days:
			print('%s - old: %s, new: %s' % (t.code, t.bid_days, bid_days))
			changes.append((t.code, 'anim', t.id, t.bid_days, bid_days))
			t.bid_days = bid_days

	for t in tasks['comp']:
##		if (s.seqname, 'comp') in EXCLUDE:
##			continue
		#bid_days = round(len(shots) * 1.2 / 7.5, 1)
		bid_days = round(len(shots) * 1.07 // 7.5, 1)
		if t.bid_days != bid_days:
			print('%s - old: %s, new: %s' % (t.code, t.bid_days, bid_days))
			changes.append((t.code, 'comp', t.id, t.bid_days, bid_days))
			t.bid_days = bid_days

	for t in tasks['light']:
##		if (s.seqname, 'light') in EXCLUDE:
##			continue
		days = 4.75 + (len(shots) * 0.62) + (sequence_seconds // 10.0)
		bid_days = round(days//7.5, 1)
		#if bid_days < 1:
		#	bid_days = 1.0
		if t.bid_days != bid_days:
			print('%s - old: %s, new: %s' % (t.code, t.bid_days, bid_days))
			previous_bid_days = round(t.bid_days, 1) if t.bid_days else 0
			changes.append((t.code, 'light', t.id, previous_bid_days, bid_days))
			t.bid_days = bid_days

	#if changes:
	#	print s.seqname+': 4.75 + (%s * 0.62) + (%s / 10.0) = %s ' % (len(shots), sequence_seconds, t.bid_days)
	if not changes:
		print('No changes on', s.seqname)
	return changes
	# LIGHT
"""
	4,75 + ((14*0,62) + (35/10))

	EXPLAINED:
	4,75 + ((a*0,62) + (b/10))
	4,75	=	minimum time 7,5h pr. q, minus gjennomsnittlig shotlengde i hele filmen.

	a	=	sequence.shot.count

	0,62	=	shots pr day multiplier satt ned for å kompensere for de 7,5 timene som er gitt i grunnverdi.

	b	=	sequence lenght
"""



if __name__=='__main__':
	import qshot.api as api
	shots = api.find('Shot',
	                 projectname='knutsen',
	                 joinedload=['tasks','sequence'])
	#shots = [s for s in shots.records if s.seqname not in ('q666.0','q667.0')]
	#average_shot_length = sum([s.cut_duration for s in shots]) / len(shots)

	shots_by_seq = {}
	for s in shots.records:
		shots_by_seq.setdefault(s.seqname, [])
		shots_by_seq[s.seqname].append(s)

	CHANGES = []
	for seq in sorted(shots_by_seq.keys()):
		CHANGES.extend(set_bid_days(shots_by_seq[seq]))
	if CHANGES:
		import qshot.sql.model as m
		import datetime as dt
		text = []
		for c in CHANGES:
			text.append('Changed Default Days on {0} (id {2}) from {3} to {4}'.format(*c))
		activity = m.Activity(code = 'update_bid_days_'+dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'),
		                      name = 'Update task default days',
		                      project_id = shots.records[0].project_id,
		                      projectname = 'knutsen',
		                      text = '\n'.join(text),
		                      data = CHANGES)
		#activity.add_to_session()
		#activity.commit()
	shots.records[0].commit()