from __future__ import print_function
import qshot.constants as c
from qshot.sql.helpers import execute
from qshot.sql.model import Task, Shot
from qshot.qsix import range2
S = Shot
import time
TM = time.time()
tits = []
TASK_COLUMNS = (Task.id,Task.code, getattr(Task, c.THUMBNAIL), Task.retired,
                Task.created_by_str, Task.updated_by_str, Task.created_at, Task.updated_at,
                Task.step, Task.status, Task.usernames, Task.start_date,
                Task.due_date, Task.duration, Task.bid_days, Task.duration_str,
                Task.worked, Task.link_type, Task._note_count)

SHOT_COLUMNS = (
    S.audio, S.audio_offset, S.code, S.created_at, S.created_by_str,
    S.cut_duration, S.cut_in, S.cut_out, S.description, S.dialogue,
    S.dialogue_english, S.edit_in, S.edit_out, S.id, S.location,
    S.project_id, S.projectname, S.rotate, S.scenename,
    S.seqname, S.sequence_id,
     S.sm_anim,
    S.sm_camera, S.sm_mattepaint,
    S.sm_moco, S.sm_notes, S.sm_passes, S.sm_prop_anim,
    S.sm_rig, S.sm_set, S.sm_vfx, S.tagstr,
    S.time_of_day, S.title, S.updated_at, S.updated_by_str)

#              query   columns   execute
# localhost    5.1     1.85      1.5
# qman         7.3     2.85      2.5
# grini vpn    9.5     4.2       3.8
# web h       10.6     5.1       4.9

# fastest: 11.14%

for i in range2(5):
####	TM = time.time()
####	tats = Task.query(precommit=False).filter(Task.projectname=='knutsen').all()
####	print 'query   columns   execute'
####	print 'task query: %s seconds' % (round(time.time()-TM, 3))
####
####	TM = time.time()
####	tats = Task.query(precommit=False, *TASK_COLUMNS).filter(Task.projectname=='knutsen').order_by(Task.id).all()
####	print 'task columns: %s seconds' % (round(time.time()-TM, 3))
####
####	TM = time.time()
####	tats = execute('SELECT * FROM Task WHERE retired=0 AND project_id=408')
####	print 'task execute: %s seconds' % (round(time.time()-TM, 3))
	print('-------------------------------------------------------------')
	TM = time.time()
	tats = Shot.query(precommit=False).filter(Shot.project_id==408).all()
	print('query   columns   execute')
	print('Shot query: %s seconds' % (round(time.time()-TM, 3)))

	TM = time.time()
	tats = Shot.query(precommit=False, *SHOT_COLUMNS).filter(Shot.project_id==408).order_by(Shot.id).all()
	print('Shot columns: %s seconds' % (round(time.time()-TM, 3)))

	TM = time.time()
	columns = viewkeys(Shot.columns(relationships=False))
	tats = execute('SELECT %s FROM Shot WHERE retired=0 AND project_id=408' % ','.join(columns))
	print('Shot execute1: %s seconds (%i columns)' % (round(time.time()-TM, 3), len(columns)))

	TM = time.time()
	columns = ('audio audio_offset code created_at created_by_str'
	        ' cut_duration cut_in cut_out description dialogue'
	        ' dialogue_english edit_in edit_out id location'
	        ' project_id projectname scenename seqname sequence_id tagstr'
	        ' time_of_day title updated_at updated_by_str').split(' ')
	tats = execute('SELECT %s FROM Shot WHERE retired=0 AND project_id=408' % ','.join(columns))
	print('Shot execute2: %s seconds (%i columns)' % (round(time.time()-TM, 3), len(columns)))


	TM = time.time()
	tats = execute('''SELECT audio, audio_offset, code,
    cut_duration, cut_in, cut_out, description, edit_in, edit_out, id,
    project_id, projectname, rotate, seqname, sequence_id, tagstr
	FROM Shot WHERE retired=0 AND project_id=408''')
	print('Shot execute3: %s seconds (%i columns)' % (round(time.time()-TM, 3), len(tats[0])))
	print('====================================================================')

##TM = time.time()
##for i in range(1000):
##	tm = time.time()
##	tats = Task.query(*TASK_COLUMNS).order_by(Task.id)\
##	    .limit(1000).offset(1000*i)
##	tits.extend(tats)
##	print '%i tasks in %s seconds' % (len(tits), round(time.time()-TM, 3)), ' -- ',tats[0].id,tats[-1].id, round(time.time()-tm, 3)
##	Task.session.flush()
##print '%i tasks in %s seconds' % (len(tits), round(time.time()-TM, 3))
##tits