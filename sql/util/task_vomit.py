import os, sys, time
# ------------------------------------------------------------------------------
dirname = os.path.dirname
here = dirname(dirname(dirname(dirname(__file__))))
for i, p in enumerate(sys.path):
	if 'qshot' in p and p!=here:
		sys.path[i] = here
		break
if not any(['qshot' in x for x in sys.path]):
	sys.path.append(here)
try:
	del(dirname,  here, i, p, x)
except:
	pass

# ------------------------------------------------------------------------------

import qshot.programs.shotgun_model as qb
from qshot.sql.model import Shot
from qshot.lib.helpers import str_safe, strip_silly
from qshot.sql import init
import qshot.loggers
from qshot.programs.shotgun_model import get_user


def rename_tasks(tasks):
	for t in tasks:
		t.content = '%s_%s' % (t.entity['name'], t.step.code.lower())
	tasks.commit()
	1
SESSION = init()#(echo=0, pool_recycle=10)

from qshot.shotlist import get_sequences
seqnames = get_sequences('pelle2')

for seq in seqnames:
	#if int(seq[1:4])<64:
	#	continue
	print '\nSYNCING SEQUENCE',seq
	sg_tasks = qb.Task.find(
		filters=[['project.Project.name', 'is', 'pelle2'],
		         ['entity.Shot.code', 'starts_with', seq]],
		fields=['content','task_assignees','sg_status_list'])
	###rename_tasks(sg_tasks)
	##from qshot.lib.qpath import Path
	##tits = sg_tasks.extract()
	tasks = dict((t.content, t) for t in sg_tasks)
	##
	##titss = [(t.content, t.id) for t in sg_tasks]
	##f = Path('s:/pipeline/tasks.pcl').write(tits, pickle=True)


	shots = SESSION.query(Shot).filter(Shot.projectname=='pelle2',
		                               Shot.seqname==seq)

	#updates = {}
	sg_task = None
	steps = ('anim', 'light', 'render', 'vfx', 'comp')
	for shot in shots:
		#updates[shot] = dict((k,{}) for k in steps)
		for step in steps:
			taskname = '%s_%s' % (shot.code, step)
			sg_task = tasks.get(taskname.replace('vfx','fx'))
			if sg_task:
				artist = getattr(shot, 't_%s_artist' % step)

				if artist:
					if artist=='Morten':
						artist = 'Morten Overlie'
					elif artist=='Fredrik':
						artist = 'Fredrik Fottland'
					elif artist=='Fredrik':
						artist = 'Fredrik Fottland'
					elif artist=='Thomas':
						artist = 'Thomas Kis'

					user = get_user(artist)

					if not user:
						print 'MISSING USER: %s %s - %s' % (shot.code, step, artist)
						sg_task.task_assignees = []
					else:
						sg_task.task_assignees = [user]
				else:
					sg_task.task_assignees = []

				try:
					sg_task.status_list = getattr(shot, 't_%s_status' % step)
				except:
					pass
				#sg_task.description = getattr(shot, 't_%s_comment' % step)


	if not sg_tasks:
		continue
	pending = sg_tasks.__pending__.copy() # debug
	if not sg_tasks.__pending__:
		#import pprint
		#print pprint.pformat(updates)
		print seq, 'no changes'
	else:
		1
	sg_tasks.commit()
	2


