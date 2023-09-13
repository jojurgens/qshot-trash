
from __future__ import print_function

if __name__=='__main__':
	import os, sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot.qsix import basestring
from qshot.sql.model import Sequence, Shot
import qshot.sql.model as m
import qshot.sql.events
from qshot import api

DRY_RUN = False
if DRY_RUN:
	m.Sequence.commit = None

def assets_timeofday(projectname_or_seqs=None):
	no_events = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = True

	if isinstance(projectname_or_seqs, basestring):
		seqs = Sequence.find(Sequence.projectname==projectname_or_seqs,
							 precommit=False)
	else:
		seqs = qshot.api.resolve('Sequence', projectname_or_seqs, precommit=False)
	if not seqs:
		return

	updates = []
	for seq in seqs:
		prnt = []
		# FixMe: query all shots with assets befor looping to make queries faster
		shots = Shot.find(Shot.sequence_id==seq.id,
						  joinedload=['assets'],
						  precommit=False)

		chars, sets, tod = [], [], []
		for s in shots:
			chars.extend([ass.code for ass in s.assets if ass.type.lower()=='char'])
			sets.extend([ass.code for ass in s.assets if ass.type.lower()=='set'])
			if s.time_of_day:
				tod.append(s.time_of_day)

		chars, sets, tod = (', '.join(sorted(set(chars))),
							', '.join(sorted(set(sets))),
							', '.join(sorted(set(tod))))
		sets = sets[:880]

		for column, new_value in [('char_names', chars),
								  ('location', sets),
								  ('time_of_day', tod)]:
			current_value = seq[column]
			if current_value != new_value:
				updates.append([seq, column, current_value, new_value])
				prnt.append(updates[-1])

		if prnt:
			print('\n' + seq.code)
			for seq, column, current_value, new_value in prnt:
				print('%s: %s' % (column, new_value))
			print('-' * 80)

	if updates and not DRY_RUN:
		for seq, column, current_value, new_value in updates:
			seq[column] = new_value

		seq.commit()
	qshot.sql.events.NO_EVENTS2 = no_events
	return updates
"""
def shotnames_shotlengths(projectname, commit=not DRY_RUN, events=False):
	no_events = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = True

	seqs = m.Sequence.find(m.Sequence.projectname==projectname,
						   joinedload=['shots'],
						   precommit=False)
	if not seqs:
		return

	api.sequence.set_length('', seqs, commit=False, dry_run=DRY_RUN)

	if commit:
		m.Sequence.commit()
	qshot.sql.events.events = False
"""

def run(projectname):
	#shotnames_shotlengths(projectname)
	assets_timeofday(projectname)


if __name__=='__main__':
	shotnames_shotlengths(sys.argv[1])
	assets_timeofday(sys.argv[1])