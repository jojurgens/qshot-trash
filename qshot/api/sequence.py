# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import
import time
import qshot
import qshot.config as CONFIG
import qshot.sql.model as m
Note = m.Note
import qshot.sql.events as events
from qshot.lib.helpers import assert_raises
from qshot import loggers
_log = loggers.getLogger(__name__)

from . import db
from . import _base as base
from . import note as api_note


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

def set_length(projectname, seqs=None, preview=False, commit=True,
			   precommit=False, dry_run=False, randomize=False, **kwargs): # fixme: Move this to maintenance
	"""Set te combined length o all shots as lengh of sequence"""
	# FixMe: Make this a maintenance script
	# ToDo: Use api
	# ToDo: Should shot count include 0 length shots
	YELLOW, CYAN, RESET = [kwargs.get(x, '') for x in ('YELLOW', 'CYAN', 'RESET')]

	if randomize:
		# just set random numbers
		from random import randint

	tm = time.time()
	changes = []
	if not seqs:
		seqs = m.Sequence.find(m.Sequence.projectname==projectname,
			                   joinedload=['shots'],
							   precommit=precommit)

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

	if changes:
		if preview:
			raise qshot.exc.ArgumentError("Cannot update database when 'preview' is True")

		if not dry_run and changes:
			for seq, attr, value in changes:
				setattr(seq, attr, value)
			_log.debug('Commit changes to sequence lengths')
		if commit:
			m.Sequence.commit()
	else:
		_log.debug('No changes to sequence lengths')


"""sequence_summaries
aukrust2020: q210.0: Change shotcount from 5 to 0
heltsuper: q002.0: Change shotcount from 1 to 0
heltsuper: q003.0: Change shotcount from 1 to 0
heltsuper: q004.0: Change shotcount from 1 to 0
heltsuper: q005.0: Change shotcount from 1 to 0
heltsuper: q005.3: Change shotcount from 1 to 0
heltsuper: q005.6: Change shotcount from 1 to 0
heltsuper: q008.0: Change shotcount from 1 to 0
heltsuper: q009.0: Change shotcount from 1 to 0
heltsuper: q016.0: Change shotcount from 1 to 0
heltsuper: q024.0: Change length from 449 to 333
heltsuper: q024.0: Change shotcount from 6 to 5
heltsuper: q030.0: Change shotcount from 1 to 0
heltsuper: q036.0: Change shotcount from 1 to 0
heltsuper: q037.0: Change length from 189 to 0
heltsuper: q037.0: Change shotcount from 1 to 0
heltsuper: q038.0: Change shotcount from 1 to 0
heltsuper: q039.0: Change shotcount from 1 to 0
heltsuper: q048.0: Change shotcount from 1 to 0
heltsuper: q049.0: Change shotcount from 1 to 0
heltsuper: q050.0: Change shotcount from 1 to 0
heltsuper: q051.0: Change shotcount from 1 to 0
heltsuper: q052.0: Change shotcount from 1 to 0
heltsuper: q053.0: Change shotcount from 1 to 0
heltsuper: q054.0: Change shotcount from 1 to 0
heltsuper: q057.0: Change shotcount from 1 to 0
heltsuper: q058.0: Change shotcount from 1 to 0
heltsuper: q059.0: Change shotcount from 1 to 0
heltsuper: q060.0: Change shotcount from 1 to 0
heltsuper: q063.0: Change shotcount from 1 to 0
heltsuper: q064.0: Change shotcount from 1 to 0
heltsuper: q065.0: Change shotcount from 1 to 0
heltsuper: q066.0: Change shotcount from 1 to 0
heltsuper: q067.0: Change shotcount from 1 to 0
heltsuper: q068.0: Change shotcount from 1 to 0
heltsuper: q069.0: Change shotcount from 1 to 0
heltsuper: q070.0: Change shotcount from 1 to 0
heltsuper: q071.0: Change shotcount from 1 to 0
heltsuper: q072.0: Change shotcount from 1 to 0
heltsuper: q073.0: Change shotcount from 1 to 0
heltsuper: q079.2: Change shotcount from 1 to 0
heltsuper: q079.4: Change shotcount from 1 to 0
heltsuper: q079.6: Change shotcount from 1 to 0
heltsuper: q079.8: Change shotcount from 1 to 0
heltsuper: q080.0: Change shotcount from 1 to 0
heltsuper: q082.0: Change shotcount from 1 to 0
heltsuper: q083.0: Change shotcount from 1 to 0
heltsuper: q084.0: Change shotcount from 1 to 0
heltsuper: q094.0: Change shotcount from 1 to 0
heltsuper: q095.0: Change shotcount from 1 to 0
heltsuper: q097.0: Change shotcount from 1 to 0
heltsuper: q098.0: Change shotcount from 1 to 0
heltsuper: q099.0: Change shotcount from 1 to 0
heltsuper: q100.0: Change shotcount from 1 to 0
heltsuper: q101.0: Change shotcount from 1 to 0
heltsuper: q102.0: Change shotcount from 1 to 0
heltsuper: q104.0: Change shotcount from 1 to 0
heltsuper: q105.0: Change shotcount from 1 to 0
heltsuper: q106.0: Change shotcount from 1 to 0
heltsuper: q108.0: Change shotcount from 1 to 0
heltsuper: q109.0: Change shotcount from 1 to 0
heltsuper: q110.0: Change shotcount from 1 to 0
heltsuper: q111.0: Change shotcount from 1 to 0
heltsuper: q112.0: Change shotcount from 1 to 0
heltsuper: q113.0: Change shotcount from 1 to 0
heltsuper: q114.0: Change shotcount from 1 to 0
heltsuper: q115.0: Change shotcount from 1 to 0
heltsuper: q116.0: Change shotcount from 1 to 0
heltsuper: q117.0: Change shotcount from 1 to 0
heltsuper: q118.0: Change shotcount from 1 to 0
heltsuper: q119.0: Change shotcount from 1 to 0
heltsuper: q120.0: Change shotcount from 1 to 0
heltsuper: q121.0: Change shotcount from 1 to 0
heltsuper: q122.0: Change shotcount from 1 to 0
heltsuper: q123.0: Change shotcount from 1 to 0
heltsuper: q124.0: Change shotcount from 1 to 0
heltsuper: q125.0: Change shotcount from 1 to 0
heltsuper: q126.0: Change shotcount from 1 to 0
heltsuper: q127.0: Change shotcount from 1 to 0
heltsuper: q430.0: Change shotcount from 3 to 0
heltsuper: q440.0: Change shotcount from 1 to 0
heltsuper: q460.0: Change shotcount from 7 to 0
heltsuper: q666.0: Change shotcount from 1 to 0
kardemommeby: q024.0: Change shotcount from 19 to 17
kardemommeby: q080.0: Change shotcount from 28 to 27
kardemommeby: q095.0: Change shotcount from 7 to 0
kardemommeby: q096.0: Change shotcount from 10 to 0
kardemommeby: q165.3: Change shotcount from 1 to 0
kardemommeby: q201.0: Change length from 522 to 0
kardemommeby: q201.0: Change shotcount from 6 to 0
kardemommeby: q203.0: Change length from 33 to 0
kardemommeby: q203.0: Change shotcount from 1 to 0
kardemommeby: q204.0: Change length from 1866 to 668
kardemommeby: q204.0: Change shotcount from 10 to 4
kardemommeby: q205.0: Change shotcount from 4 to 0
kardemommeby: q206.0: Change length from 338 to 0
kardemommeby: q206.0: Change shotcount from 3 to 0
kardemommeby: q207.0: Change length from 218 to 0
kardemommeby: q207.0: Change shotcount from 2 to 0
kardemommeby: q300: Change length from 404 to 0
kardemommeby: q300: Change shotcount from 4 to 0
kardemommeby: q310.0: Change length from 205 to 192
kardemommeby: q310.0: Change shotcount from 19 to 18
kardemommeby: q400.0: Change length from 15900 to 0
kardemommeby: q400.0: Change shotcount from 15 to 0
kardemommeby: q410.0: Change length from 47398 to 0
kardemommeby: q410.0: Change shotcount from 31 to 0
kardemommeby: q666.0: Change length from 4220 to 2329
kardemommeby: q666.0: Change shotcount from 43 to 29
kardemommeby: q667.0: Change length from 831 to 0
kardemommeby: q667.0: Change shotcount from 16 to 0
kardemommeby: q668.0: Change length from 1224 to 0
kardemommeby: q668.0: Change shotcount from 7 to 0
kardemommeby: q850.0: Change length from None to 0
kardemommeby: q850.0: Change shotcount from 1 to 0
omegafish: q001.0: Change length from None to 0
omegafish: q001.0: Change shotcount from 1 to 0
omegafish: q002.0: Change length from None to 0
omegafish: q002.0: Change shotcount from 1 to 0
3dswril: q001.0: Change length from None to 750
3dswril: q001.0: Change shotcount from 3 to 1
qshot_test_project: q000.0: Change length from 213 to 189
qshot_test_project: q000.0: Change shotcount from 9 to 8
qshot_test_project: q001.0: Change length from None to 0
qshot_test_project: q001.0: Change shotcount from 1 to 0
2020_partnertrailer: q001.0: Change length from 1619 to 1578
2020_partnertrailer: q001.0: Change shotcount from 28 to 27
"""