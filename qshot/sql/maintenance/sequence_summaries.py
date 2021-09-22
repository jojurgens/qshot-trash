
from __future__ import print_function

if __name__=='__main__':
	import os, sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot.sql.model import Sequence, Shot
import qshot.sql.model as m
import qshot.sql.events

def assets_timeofday(projectname):
	no_ebents = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = True

	seqs = Sequence.find(Sequence.projectname==projectname)
	if not seqs:
		return

	updates = []
	for seq in seqs:
		prnt = []
		shots = Shot.find(Shot.sequence_id==seq.id, joinedload=['assets'])
		#print seq.code
		chars, sets, tod = [], [], []
		for s in shots:
			chars.extend([ass.code for ass in s.assets if ass.type.lower()=='char'])
			sets.extend([ass.code for ass in s.assets if ass.type.lower()=='set'])
			if s.time_of_day:
				tod.append(s.time_of_day)

		chars, sets, tod = ', '.join(sorted(set(chars))), ', '.join(sorted(set(sets))), ', '.join(sorted(set(tod)))
		sets = sets[:880]

		for column, new_value in [('char_names', chars),
								  ('location', sets),
								  ('time_of_day', tod)]:
			current_value = seq[column]
			if current_value != new_value:
				updates.append([seq, column, current_value, new_value])
				prnt.append(updates[-1])

		if prnt:
			print( '\n' + seq.code)
			for seq, column, current_value, new_value in prnt:
				print('%s: %s' % (column, new_value))
			print( '-' * 80)

	for seq, column, current_value, new_value in updates:
		seq[column] = new_value

	seq.commit()
	qshot.sql.events.NO_EVENTS2 = False

def shotnames_shotlengths(projectname, commit=True, events=False):
	no_ebents = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = True

	seqs = m.Sequence.find(m.Sequence.projectname==projectname,
						   joinedload=['shots'])
	if not seqs:
		return

	for seq in seqs:
		has_frames = True
		framecount = 0
		for s in seq.shots:
			if s.seqname != seq.code and seq.code!='q999':
				print('seqname mismatch %s %s' % (s.seqname, seq.code))
			if s.cut_duration:
				framecount += s.cut_duration
			else:
				has_frames = False
		if has_frames:
			if seq.cut_duration != framecount:
				PRINT('Change frame_count on %s/%s from %s to %s' \
					  % (seq.projectname, seq.code, seq.cut_duration, framecount))
				setattr(seq, 'cut_duration', framecount)
				setattr(seq, 'seconds', str(framecount // 24))

		shot_count = len(seq.shots)
		if seq.shot_count != shot_count:
			PRINT('Change shot_count on %s/%s from %s to %s' \
				  % (seq.projectname, seq.code, seq.shot_count, shot_count))
			setattr(seq, 'shot_count', len(seq.shots))

	if commit:
		m.Sequence.commit()
	qshot.sql.events.events = False

# from api.sequence:
"""
def set_length(projectname, seqs=None, preview=False, commit=True, precommit=False,
			   dry_run=False, CYAN='', RESET=''): # fixme: Move this to maintenance

	# FixMe: Make this a maintenance script
	# ToDo: Use api
	# ToDo: Support filters
	tm = time.time()
	changes = []
	if not seqs:
		seqs = m.Sequence.find(m.Sequence.projectname==projectname,
			                   joinedload=['shots'],
							   precommit=precommit)
	_log.debug('Update sequence length & shot count on %i seqs' % len(seqs))

	for seq in seqs:
		shots = [s for s in seq.shots
		         if s.cut_duration and not s.retired and s.status!='omt']
		shot_count = len(shots)
		seq_length = sum([s.cut_duration for s in shots])

		if seq_length != seq.cut_duration:
			msg = (('%s: '%seq.code) + CYAN +
				   ('Change length from %s to %s'
					% (seq.cut_duration, seq_length)) + RESET)
			_log.nag(msg)
			print(msg)
			changes.append([seq, 'cut_duration', seq_length])

		if shot_count != seq.shot_count:
			msg = (('%s: '%seq.code) + CYAN +
				   ('Change shotcount from %s to %s'
					% (seq.shot_count, shot_count)) + RESET)
			_log.nag(msg)
			print(msg)
			changes.append([seq, 'shot_count', shot_count])

		# Just to be on the safe side - no wait, this is covered already
		if seq.cut_duration is None and not seq_length and shots:
			qshot.RAISE_HELL('UPDATE Sequence SET cut_duration = 0 WHERE id=%s;' % seq.id)
			changes.append([seq, 'cut_duration', 0])
		if seq.shot_count is None and not shot_count and shots:
			qshot.RAISE_HELL('UPDATE Sequence SET shot_count = 0 WHERE id=%s;' % seq.id)
			changes.append([seq, 'shot_count', 0])

	if changes and commit:
		if preview:
			raise qshot.exc.ArgumentError("Cannot update database when 'preview' is True")

		if not dry_run and changes:
			for seq, attr, value in changes:
				setattr(seq, attr, value)
			_log.debug('Commit changes to sequence lengths')
			m.Sequence.commit()
	else:
		_log.debug('No changes to sequence lengths')
"""


def run(projectname):
	shotnames_shotlengths(projectname)
	assets_timeofday(projectname)


if __name__=='__main__':
	shotnames_shotlengths(sys.argv[1])
	assets_timeofday(sys.argv[1])