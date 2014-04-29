#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot.sql.model import Shot,Task
import qshot.sql.events
qshot.sql.events.NO_EVENTS
shots = Shot.find(Shot.projectname=='solan')

##for s in shots:
##	tt = dict((t.step, t) for t in s.tasks)
##	if s.comments:
##		tt['comp'].comment = s.comments
##	if s.comments_cleanup:
##		tt['cleanup'].comment = s.comments_cleanup
##Shot.commit()


shots = dict((s['code'], s) for s in shots)
tasks = Task.find(Task.projectname=='solan', Task.step=='anim')
tasks = dict((t.shot.code, t) for t in tasks)

from qshot import Path
takedata = Path('C:/_drive/solan_takes_dump.pcl').read(pickle=True)

takes_by_shot = {}
for t in takedata:
	takes_by_shot.setdefault(t['shot'], [])
	takes_by_shot[t['shot']].append(t)

taske = {}
i = 0
for shotname in sorted(takes_by_shot.keys()):
	takes = takes_by_shot[shotname]
	print shotname

	if not takes:
		continue
	if shotname in shots:
		shot = shots[shotname]
		main_take = [t for t in takes if t['layer']=='animation']
		if main_take:
			main_take = main_take[0]
		else:
			main_take = takes[0]

		if shotname in tasks:
			task = tasks[shotname]
		else:
			task = Task(shotname+'_anim', step='anim')

		#if main_take['animator'] and task.usernames!=main_take['animator']:
		task.usernames = main_take['animator']
		if main_take['notes']:# and task.usernames!=main_take['animator']:
			task.comment = main_take['notes']+'<br>'
			if main_take['lighting_camera']:
				task.comment += '<br>camera: %s<br>'%main_take['lighting_camera']
		elif main_take['lighting_camera']:
			task.comment = 'camera: %s<br>'%main_take['lighting_camera']

		if main_take['finished']:
			date = ' - ' + main_take['finished'].strftime('%b %d, %Y')
		else:
			date = ''

		task.comment += '%i take%s%s' % (len(takes), ('','s')[len(takes)>1], date)

		task.shot = shots[shotname]
		task.project = shots[shotname].project
		task.status = 'fin'

		Task.session.add(task)

		i += 1
		if i==10:
			Task.session.commit()
			i = 0

Task.session.commit()
Task




	#prinxt s.code, s.comments_cleanup
##import os, sys, time
### ------------------------------------------------------------------------------
##dirname = os.path.dirname
##here = dirname(dirname(dirname(dirname(__file__))))
##for i, p in enumerate(sys.path):
##	if 'qshot' in p and p!=here:
##		sys.path[i] = here
##		break
##if not any(['qshot' in x for x in sys.path]):
##	sys.path.append(here)
##try:
##	del(dirname,  here, i, p, x)
##except:
##	pass
##
### ------------------------------------------------------------------------------
##
##import qshot.programs.shotgun_model as qb
##from qshot.sql.model import Shot
##from qshot.lib.helpers import str_safe, strip_silly
##from qshot.sql import init
##import qshot.loggers
##from qshot.programs.shotgun_model import get_user
##
##
##def rename_tasks(tasks):
##	for t in tasks:
##		t.content = '%s_%s' % (t.entity['name'], t.step.code.lower())
##	tasks.commit()
##	1
##SESSION = init()#(echo=0, pool_recycle=10)
##
##from qshot.shotlist import get_sequences
##seqnames = get_sequences('pelle2')
##
##for seq in seqnames:
##	#if int(seq[1:4])<64:
##	#	continue
##	prinxt '\nSYNCING SEQUENCE',seq
##	sg_tasks = qb.Task.find(
##		filters=[['project.Project.name', 'is', 'pelle2'],
##		         ['entity.Shot.code', 'starts_with', seq]],
##		fields=['content','task_assignees','sg_status_list'])
##	###rename_tasks(sg_tasks)
##	##from qshot.lib.qpath import Path
##	##tits = sg_tasks.extract()
##	tasks = dict((t.content, t) for t in sg_tasks)
##	##
##	##titss = [(t.content, t.id) for t in sg_tasks]
##	##f = Path('s:/pipeline/tasks.pcl').write(tits, pickle=True)
##
##
##	shots = SESSION.query(Shot).filter(Shot.projectname=='pelle2',
##		                               Shot.seqname==seq)
##
##	#updates = {}
##	sg_task = None
##	steps = ('anim', 'light', 'render', 'vfx', 'comp')
##	for shot in shots:
##		#updates[shot] = dict((k,{}) for k in steps)
##		for step in steps:
##			taskname = '%s_%s' % (shot.code, step)
##			sg_task = tasks.get(taskname.replace('vfx','fx'))
##			if sg_task:
##				artist = getattr(shot, 't_%s_artist' % step)
##
##				if artist:
##					if artist=='Morten':
##						artist = 'Morten Overlie'
##					elif artist=='Fredrik':
##						artist = 'Fredrik Fottland'
##					elif artist=='Fredrik':
##						artist = 'Fredrik Fottland'
##					elif artist=='Thomas':
##						artist = 'Thomas Kis'
##
##					user = get_user(artist)
##
##					if not user:
##						prinxt 'MISSING USER: %s %s - %s' % (shot.code, step, artist)
##						sg_task.task_assignees = []
##					else:
##						sg_task.task_assignees = [user]
##				else:
##					sg_task.task_assignees = []
##
##				try:
##					sg_task.status_list = getattr(shot, 't_%s_status' % step)
##				except:
##					pass
##				#sg_task.description = getattr(shot, 't_%s_comment' % step)
##
##
##	if not sg_tasks:
##		continue
##	pending = sg_tasks.__pending__.copy() # debug
##	if not sg_tasks.__pending__:
##		#import pprint
##		#prinxt pprint.pformat(updates)
##		prinxt seq, 'no changes'
##	else:
##		1
##	sg_tasks.commit()
##	2
##
##
