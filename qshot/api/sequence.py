# -*- coding: utf-8-*-
from __future__ import print_function
import time
import qshot
import qshot.config as CONFIG
import qshot.sql.model as m
Note = m.Note
import qshot.sql.events as events
from qshot.lib.helpers import assert_raises

if qshot.debug.API_REORGANIZE:
	from .. import db
	from .. import _base as base
else:
	import db
	import _base as base
import note as api_note

import qshot.loggers2 as _loggers
_log = _loggers.getLogger(__name__)

# used by qshot.gui.create_entities.CreateSequence
def create_sequence(code        = '',
                    project     = '',
                    description = '',
                    assert_unique = True,
                    commit = True):
	'''Create a Sequence record. The ``project`` and ``code`` arguments are required.

	This only sets the main asset data and links to a project. Thunbnails,
	tasks, shots, notes etc must be added to the new asset afterwards.'''

	_log.notice('create SEQUENCE')

	args = locals().copy()

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_entity('Project', project)

	if assert_unique and project.id is not None:
		assets_w_same_code = db.execute_query(
		    "SELECT id, code from Sequence where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise base.UniqueNameError("A Sequence named '%s' already exists on project '%s'"
			                           % (code, project.code))

	ARGS = {}
	columns = m.Sequence.columns()
	for k, v in locals().copy().items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Sequence(**ARGS)
	ENTITY.add_to_session()

	if commit:
		ENTITY.commit()

	return ENTITY

def create(*args, **kwargs):
	qshot.RAISE_HELL('renamed function create')
	return create_sequence(*args, **kwargs)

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