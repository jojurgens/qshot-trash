# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import, division
import time
from random import randint

import qshot
import qshot.core.exceptions
from qshot import loggers
import qshot.config as CONFIG
import qshot.sql.model as m
Note = m.Note
import qshot.sql.events as events

from . import db
from . import _base as base
from . import note as api_note

_log = loggers.getLogger(__name__)


# used by qshot.gui.create_entities.CreateSequence
def create_sequence(code        = '',
                    project     = '',
                    description = '',
                    assert_unique = True,
					return_type = 'record',
                    commit = True):
	'''Create a Sequence record. The ``project`` and ``code`` arguments are required.

	This only sets the main asset data and links to a project. Thunbnails,
	tasks, shots, notes etc must be added to the new asset afterwards.'''

	_log.notice('create SEQUENCE')

	args = locals().copy()

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_one('Project', project)

	if assert_unique and project.id is not None:
		assets_w_same_code = db.execute_query(
		    "SELECT id, code from Sequence where code='%s' and project_id=%s"
			% (code, project.id)
		)
		if assets_w_same_code:
			raise qshot.core.exceptions.UniqueNameError(
				"A Sequence named '%s' already exists on project '%s'"
				% (code, project.code)
			)

	ARGS = {}
	columns = m.Sequence.columns()
	for k, v in locals().copy().items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Sequence(**ARGS)
	ENTITY.add_to_session()

	if commit:
		ENTITY.commit()
	elif return_type=='entity':
		raise Exception('cant return record when no commit')
	return base._return_entitity(ENTITY, return_type)

def create(*args, **kwargs):
	qshot.RAISE_HELL('renamed function create')
	return create_sequence(*args, **kwargs)

def set_length(projectname='', seqs=None, commit=True,
			   precommit=False, dry_run=False, randomize=False,  **kwargs): # fixme: Move this to maintenance?
	"""Set the combined length of all shots as lengh of sequence"""
	# FixMe: Make this a maintenance script
	# ToDo: Use api
	# ToDo: Should shot count include 0 length shots
	YELLOW, CYAN, RESET = [kwargs.get(x, '') for x in ('YELLOW', 'CYAN', 'RESET')] # colored output

	changes = []
	if not seqs:
		seqs = m.Sequence.find(
			m.Sequence.projectname==projectname,
			joinedload=['shots'],
			precommit=precommit
		)

	for seq in seqs:
		if randomize:
			seq_length = randint(24, 5000)
		else:
			shots = [s for s in seq.shots
					 if s.cut_duration and not s.retired and s.status!='omt']
			seq_length = sum([s.cut_duration for s in shots])

		if randomize:
			shot_count = randint(1, 100)
		else:
			# When counting shots, we include shots with 0 length
			# [(s.cut_duration, s.retired, s.status) for s in seq.shots]
			shots2 = [s for s in seq.shots
					  if s.cut_duration and not s.retired and s.status!='omt']
			shot_count = len(shots2)

		if seq_length != seq.cut_duration:
			msg = ((seq.projectname+ ': ' + YELLOW + '%s: '%seq.code) + CYAN +
				   ('Change length from %s to %s'
					% (seq.cut_duration, seq_length)) + RESET)
			print(msg)
			changes.append([seq, 'cut_duration', seq_length])

		if shot_count != seq.shot_count:
			msg = (seq.projectname+ ': ' + YELLOW + ('%s: '%seq.code) + CYAN +
				   ('Change shotcount from %s to %s'
					% (seq.shot_count, shot_count)) + RESET)
			print(msg)
			changes.append([seq, 'shot_count', shot_count])

		seconds = seq_length // (seq.project.fps or qshot.constants.FPS_DEFAULT)
		if str(seconds) != str(seq.seconds): # it's varchar in database. whatthe flying fuck
			msg = (seq.projectname+ ': ' + YELLOW + ('%s: '%seq.code) + CYAN +
				   ('Change seconds from %s to %s'
					% (seq.seconds, seconds)) + RESET)
			print(msg)
			changes.append([seq, 'seconds', seconds])

	if changes and not dry_run:
		for seq, attr, value in changes:
			setattr(seq, attr, value)
		_log.debug('Commit changes to sequence lengths')
		if commit:
			m.Sequence.commit()
	else:
		_log.debug('No changes to sequence lengths')
	return changes