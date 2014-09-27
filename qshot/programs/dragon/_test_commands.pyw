import sys, random
# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
import qshot.sql.model_sqlite as m
import qshot.api.project as api_project
import qshot.api.user as api_user
import qshot.api.sequence as api_sequence
import qshot.api.shot as api_shot
import qshot.api.task as api_task

import qshot.programs.dragon.commands as take_commands
import qshot.programs.dragon.paths as take_paths
import qshot.programs.dragon.create_take as take_create
take_paths.DRIVE = 'c:/qshot_unittests/'


def setup_project():
	m.set_sqlite_session()
	_PROJECTNAME = 'sm_%i' % random.randint(1,999)
	_SEQNAME     = 'q%03d.0' % random.randint(1,999)
	_SHOTNAME    = '%s_s%03d.0' % (_SEQNAME, random.randint(1,999))
	PRJ   = api_project.create(code=_PROJECTNAME,
		                       rootdir=take_paths.DRIVE+_PROJECTNAME, commit=False)

	SEQ   = api_sequence.create(code=_SEQNAME, project=PRJ, commit=False)

	SHOT  = api_shot.create(code=_SHOTNAME, project=PRJ, sequence=SEQ,
		                    cut_in=1, cut_out=100, edit_in=1, edit_out=100,
		                    audio_shot = take_paths.DRIVE + 'beep.wav',
		                    assert_unique=False, commit=False)

	BOBBY = api_user.create('Bobby', 'Bang', commit=False)
	BILLY = api_user.create('Billy', 'Boing', commit=False)

	#TASK_anim  = api_task.create(SHOT, step='anim',  status='wtg', artist=BOBBY,  commit=False)
	#TASK_light = api_task.create(SHOT, step='light', status='wtg', artist=BILLY,  commit=False)

	PRJ.commit()

	for record in (PRJ, SEQ, SHOT, BOBBY):
		assert record.id == 1

	#return PRJ, SEQ, SHOT, BOBBY, BILLY, TASK_anim, TASK_light
	return {
		'drive': take_paths.DRIVE,
		'project': PRJ,
		'projectname': PRJ.code,
		'sequence': SEQ,
		'seqname': SEQ.code,
		'shot':SHOT,
		'shotname':SHOT.code,
		'scenename': SHOT.code.replace('.','-'),
		'bobby': BOBBY,
		'billy': BILLY,
		#'task_anim': TASK_anim,
		#'task_light': TASK_light
	}

def test_create_shoot_task(values=None):
	values = setup_project()
	take1 = take_create.create_take_db(values['project'], layer='anim1', **values)
	take2 = take_create.create_take_db(values['project'], layer='clean', **values)

	task1 = api_task.create_if(values['shot'], 'shoot', status='yy', commit=False)
	assert task1.id is None
	task1.commit()

	task_update2 = api_task.create_if(values['shot'], 'shoot', status='zz')
	assert task_update2 is task1


if __name__=='__main__':
	test_create_shoot_task()