import os, sys, time
tm = time.time()

# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------


try:
	import qb
except:
	# probably running standalone
	sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
	import qb

import logging
from fnmatch import fnmatch
import qshot
import qshot.api as api
import qshot.programs.qube.qube_jobinfo as qs_jobinfo
print 'imports:',round(time.time()-tm, 3)

def qube_gui_command(operation, arg, jobids):
	print( "qshot/qube_gui_command: %s %s, %s" \
	              % (operation, arg, jobids))
	tm = time.time()
	jobs = qb.jobinfo(id=jobids)
	print 'qb.jobinfo:',round(time.time()-tm, 3)

	for job in jobs:
		timing = qs_jobinfo._time2datetime(job)
		projectname, shotname, step = entities_from_jobname(job)

		##print
		##print 'projectname:', projectname
		##print 'shotname:   ', shotname
		##print 'step:       ', projectname

		shot = api.find_one('Shot', code=shotname, projectname=projectname)
		isinstance(shot, api.ShotEntity)
		##print 'Found %s' % shot

		task = [t for t in shot.tasks if t.step==step][0]
		isinstance(task, api.TaskEntity)
		##print 'Found %s' % task

		if arg==task.status:
			print 'No changes to apply on %s' % task.code
			continue

		import qshot.config_tasks as qst
		new_status,x,y = qst.get_status_name_icon_weight(arg)
		if not task.status:
			old_status = '<None>'
		else:
			old_status,x,y = qst.get_status_name_icon_weight(task.status)
		message = ("\nQube job '%s' (%i)\nSubmitted: %s, Completed: %s\n\nDo you want to change the task\n'%s' in '%s'\n"
		           "from '%s' to '%s'? (Last changed %s)") \
		    % (job['name'], job['id'],
		       timing['timestart'],
		       timing['timecomplete'],
		       task.code, projectname, old_status, new_status,
		       task.status_changed)

		print '-'*100
		print
		if len(jobids)>1:
			ask = raw_input('Press C and Enter to skip, or Enter to apply:\n' + message + '\n')
			if ask.lower()=='c':
				continue
		else:
			raw_input('Press Enter to apply:\n' + message + '\n')

		task.setattr('status', arg)
		activity = {'group':'qube_set_status',
		            'projectname': projectname,
		            'text': message.replace('\n',' ').split('want to ')[1],
		            'project_id': shot.project_id,
		            'task_id': task.id,
		            'shot_id': shot.id}
		task.commit(batch_update_activity=activity)

	raw_input('Done. Press Enter to close this window')

def entities_from_jobname(job):
	name = job['name']
	if name.startswith('[qvisten] '):
		name = name.replace('[qvisten] ','')
	projectname  = name.split(':')[0]

	if ': q' in name:
		shotname = 'q'+name.split(': q')[1][:12]
	elif 'Houdini_sim q' in name:
		shotname = 'q'+name.split('Houdini_sim q')[1][:12]
	elif ': cache ' in name:
		#shotname = 'q'+name.split(': cache ')[1]
		raw_input('Cannot set statuses on cache tasks')
		return
	else:
		raw_input('Cannot figure out what shot this is')
		return

	if '(ass' in name or '(arnold' in name or '(redshift' in name:
		step = 'render'
	elif fnmatch(name, 'cache*anim'):
		step = 'cache_anim'
	elif 'houdini' in name.lower():
		step = 'water'
	elif 'cleanup' in name:
		step = 'cleanup'
	elif 'comp' in name:
		step = 'comp'
	else:
		raw_input('Cannot figure out what task step this is')
		return
	return projectname, shotname, step


if __name__=='__main__':
	operation, arg, jobids = sys.argv[1:]
	jobids = map(int, jobids.split(','))
	qube_gui_command(operation, arg, jobids)