# -*- coding: utf-8-*-
from __future__ import print_function as _print_function
import os, sys
import datetime as dt

SYNCPOINT_GROUP = 'qshot_autotask-1.2'
DRY_RUN = False

if __name__=='__main__':
	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
	import _qube_bootstrap
	sys.path.pop(0)

	_qube_bootstrap.qshot_bootstrap()
	UPDATED_AFTER = _qube_bootstrap.fuck_this_shit(SYNCPOINT_GROUP, DRY_RUN)

from qshot import api
import qshot.sql.model as m
import qshot.config.tasks as config_tasks

if DRY_RUN:
	m.Task.DONT_EVEN_THINK_ABOUT_IT = True


#FIXME:Should have a 'failing' status or something for jobs w SOME failed frames
QS_VIEW = 'view'
QS_PEND = 'pend'
QS_START= 'started'
QS_RUN = 'run'

QB_RUN = 'running'
QB_BLOCK = 'blocked'
QB_PEND = 'pending'
QB_COMPL = 'complete'
QB_KILLED = 'killed'
QB_FAILED = 'failed'
MAX_SYNCPOINT_OFFSET = 600 # maximum deviation from syncpoint when setting statuses to view

PRINTALOT = 1
SPACE = ' ' * 4

class SetRenderStatus(object):
	"""
	System for setting status on render tasks in Qshot so that they
	match Qube status for any render belonging to a shot.
	"""
	def __init__(self, syncpoint, renderjobs=None, taskdict=None):
		self.result = []
		self.ignore = []
		self.statuses = {}
		self.resolved = []
		self._messages = []
		self._changes = []
		self.renderjobs, self.taskdict, self.syncpoint = renderjobs, taskdict, syncpoint

	def run(self, dry_run=DRY_RUN):
		makemessage = self.makemessage
		if self.renderjobs is None:
			self.renderjobs, self.taskdict = self.get_data(self.syncpoint)

		renderjobs, taskdict = self.renderjobs, self.taskdict
		for key in sorted(taskdict.keys()):
			task = taskdict[key] # Qshot render task
			jobs = renderjobs.get(key) # Qube job

			if not jobs:
				# Only have jobs for other steps, not this one
				continue
			if PRINTALOT>1:
				msg1, msg2 = ('{code}/{status}'.format(**task),
				              ', '.join(['{id}/{status}'.format(**j) for j in jobs]))
				print('%s\n%s - %s' % ('-'*100, msg1, msg2))
				del msg1, msg2

			if task['code'] in self.resolved:
				if PRINTALOT:
					print("Task %s already resolved" % task['code'])
				continue

			if all([j['status']=='blocked' for j in jobs]):
				# From chat (sorry, Cedric):
				# Når jobber er blocka i Qube (gule) så kan det være fordi en ass
				# står i kø, eller fordi user har blocka jobben. Skal man da sette
				# task til Qube Pending eller bare ignorere inntil ass er done
				# og jobben unblockes
				# Kan fort bli mange jobber som vises som pending mens de EGENTLIG
				# bare er gamle blocka drittjobber - så foreløbig kjører jeg at det
				# er først når Arnold jobben er unblocked at task settes til pending
				if PRINTALOT: # rendundant? same as below? @i3093u309
					print('All jobs blocked - ignore')
				continue
			del j, key

			if jobs:
				# by_status: jobs that have been updated since syncpoint for one particular
				# shot/rendertype (preview or render), keyed by type and Qube status
				by_status = dict((j['status'],[]) for j in jobs)

				# HMMM: If we have some that are blocked and some that are running,
				# we only really need to parse the running jobs
				##if QB_RUN in by_status:
				##	for k in (QB_BLOCK, QB_PEND, QB_
				if by_status.keys()==['blocked']:
					if PRINTALOT: # rendundant? same as above? @i3093u309
						print('All jobs blocked 2 - ignore')
					continue

				j, x = None, None # set breakpoint here
				for j in jobs:
					if any([x in j['name'] for x in ('/prep]', '/light]', 'ignore_task')]):
						if PRINTALOT:
							print("Ignore light/prep job '%s'" % j['name'])
						continue # Borja hack
					else:
						by_status[j['status']].append(j)
				del j, x; j, st, prnt = None, None, None

				for st in (QB_BLOCK, QB_PEND, QB_RUN, QB_COMPL):
					# print/log a bunch'a stuff
					if st in by_status:
						prnt = [SPACE+("{rendertype:<15} {id} - {status}/{tstatus} ({name})"
						               ).format(tstatus=task['status'] or 'None', **j)
						        for j in by_status[st]]
						self._messages.append(['\n%s\n' % task['code']] + prnt)
						if PRINTALOT>1:
							print('\n'.join(prnt))
				del j, st, prnt

				if by_status.get(QB_RUN):
					# Any of the jobs have status running, so set Qshot status to 'run'
					msg = makemessage("{task} - Qube 'running' on {count} job{s} ({ids})",
									  task, QS_RUN, by_status.get(QB_RUN), 1)
					self.update_task(QS_RUN, task, by_status[QB_RUN], dry_run=dry_run, msg=msg, hello=1)

				elif by_status.get(QB_PEND):

					if any([j.get(QB_COMPL) for j in by_status[QB_PEND]]):
						msg = makemessage("{task} - Qube 'pending' on {count} job{s}, some frames completed ({ids})",
										  task, QS_START, by_status.get(QB_PEND), 2)

						self.update_task(QS_START, task, by_status[QB_PEND], dry_run=dry_run, msg=msg, hello=2)
					else:
						msg = makemessage("{task} - Qube 'pending' on {count} job{s}, no completed frames  ({ids})",
										  task, QS_PEND, by_status[QB_PEND], 3)
						#print(msg)
						self.update_task(QS_PEND, task, by_status[QB_PEND], dry_run=dry_run, msg=msg, hello=3)

				elif by_status.get(QB_COMPL):
					# Set complete jobs to view, if this'n that
					## ['wtg', 'rdy', 'urg', 'ip', 'smhld', QS_VIEW, 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'omt']
					if task['status'] in ['', None, 'wtg', 'smhld', 'rdy', 'urg',
					                      'ip', QS_PEND, QS_START, QS_RUN]:
						ok = False # Maximum deviation from syncpoint when setting statuses to view
						for j in by_status[QB_COMPL]:
							if not ok and j['timecomplete'] > self.syncpoint:
								# Jobs have completed since last syncpoint.
								# Unless it's been too long since the last sync,
								# we will set the task status to View
								offset = (j['timecomplete'] - self.syncpoint)
								if offset <= dt.timedelta(MAX_SYNCPOINT_OFFSET):
									ok = True
						if ok:
							msg = makemessage("{task} - Qube 'complete' on {count} job{s} ({ids})",
											  task, QS_VIEW, by_status[QB_COMPL], 4)

							self.update_task(QS_VIEW, task, by_status[QB_COMPL],
							                 dry_run=dry_run, msg=msg, hello=4)
						else:
							# Been to long, and we can't know for sure whether
							# the job was completed, failed or deleted.
							# Just remove any pend/started/run status if that's
							# what's currently set
							# FIXME: Does it make sense to set these to Waiting?
							#        Shouldn't they in some way reflect the Light status?
							#        Maybe...
							#            Light apr/fin = fin
							#            Light ip whatev, jobs HAVE run = OnHold
							# Booff baff bingo?
							msg = makemessage("{task} - Jobs completed too long ago ({ids})",
											  task, QS_PEND, by_status[QB_COMPL], 5)

							self.update_task('wtg', task, by_status[QB_COMPL],
							                 dry_run=dry_run, msg=msg, hello=5)
					elif PRINTALOT:
						print(SPACE+"Ignore - task has status '%s'" % task['status'])

				else:
					for ign in (QB_FAILED, QB_KILLED):
						if by_status.get(ign):# or by_status.get(QB_KILLED):
							# Too much magic to try to set a status for these
							if PRINTALOT:
								print("Ignore %s jobs: %s" % (ign, ', '.join([j['name'] for j in by_status[ign]])))

		##if not self._changes:
		##	print('\nNo task status changes to save\n')
		if not dry_run:
			print('%s\nSave changes:\n\n%s' % ('-'*100, '\n'.join(self._changes)))
			task.commit()

	def get_data(self, syncpoint):
		import qshot.programs.qube.qube_cache as qube_cache
		# Fetch all jobs from Qshot's renderjob table. We use this rather than querying Qube, as they include the shot id
		renderjobs_querystr = '\n '.join(("SELECT * FROM renderjob",
										  "WHERE id>222222",
										  "AND project_id=1202", # kutoppen2
										  "AND (timestart > '{0}'",
										  "     OR timesubmit > '{0}'",
										  "     OR timecomplete > '{0}'",
										  "     OR updated_at > '{0}'",
										  "     OR (status IN ('running','pending') AND status_override=''))",
										  "AND rendertype LIKE 'render%%'",
										  "ORDER BY id")).format(syncpoint.strftime('%Y-%m-%d %H:%M:%S'))

		renderjobs = api.execute_query(renderjobs_querystr)
		shot_ids = [x['shot_id'] for x in renderjobs]
		# Find all shots that are connected to the jobs we got
		shots = api._fnd('Shot', id=shot_ids)
		tasks = shots.fetch_tasks(step=['preview','render']) # ugly old task fetching. This has changed in Qshot 3.5
		taskdict = tasks.to_dict2(('shot_id','step'))

		renderjobs2 = {}
		for job in renderjobs:
			# Crappy way to guess if this is a preview render or full render.
			rendertype = determine_rendertype(job)

			key = (job['shot_id'], rendertype)
			renderjobs2.setdefault(key, [])
			renderjobs2[key].append(job)

		if PRINTALOT>2:
			for (job_id, rtype), jobs in renderjobs2.items():
				print('%s/%s - %s' % (job_id, rtype.ljust(8), ', '.join(['%s/%s' % (j['id'], j['name']) for j in jobs])))

		return renderjobs2, taskdict

	def _new_status_lower_than_current(self, task, new_status):
		if not task['status']:
			return True
		statuses = self.get_statuses(task['projectname'])
		old = statuses[task['status']]
		new = statuses[new_status]
		if old.code==QS_RUN and new.code in (QS_PEND, QS_START):
			return True

		is_lower = old.weight < new.weight
		#if PRINTALOT>1:
		print(SPACE+'task has %s status: old:%s/%s, new: %s/%s - result: %s'
			  % ('lower' if is_lower else 'higher', old.code, old.weight,
				 new.code, new.weight, old.weight <= new.weight))
		return is_lower

	def update_task(self, value, task, jobs, echo=True, dry_run=False, msg='', hello=None, force=False):
		#if not msg:
		#	msg
		msgstr = '%s - %s' % (dt.datetime.now().strftime('%Y-%m-%d_%H.%M'),
							  msg.replace('\n', ' ').replace('\t', ' ').replace('  ', ' '))
		metadata = str({'taskstatus': msgstr})
		if task.status==value:
			#print(SPACE+' status unchanged')
			if not dry_run:
				task.setattr('_metadata', metadata)
			return
		if not self._new_status_lower_than_current(task, value):
			if not dry_run:
				metadata = str({'taskstatus': msgstr + ' - No change, because current task status is higher'})
				task.setattr('_metadata', metadata)
			print('New status is lower than existing one. Abortarooni')
			self._new_status_lower_than_current(task, value)
			self.ignore.append([task, jobs, value])
			return
		self.result.append([task, jobs, value])

##		msg=("UPDATE TASK {code} '{old}' > '{new}' - jobs: {jobs}) *"
##		     .format(code = task['code'],
##		             old = task['status'],
##		             new = value,
##		             jobs = '; '.join(['{id}/{name} ({status})'.format(**x) for x in jobs])))
##		self._messages[-1].append(msg)
##		self._changes.append(msg)
##		if echo:
##			print(msg)

		self.resolved.append(task['code'])
		if not dry_run:
			task.setattr('status', value)
			task.setattr('_metadata', metadata)

	def get_statuses(self, projectname):
		if projectname not in self.statuses:
			statuses = config_tasks.get_statuses('Task', projectname, step='render')
			statuses = dict(((st.code, st) for st in statuses))
			self.statuses[projectname] = statuses
		return self.statuses[projectname]

	def makemessage(self, text, task, new_status, jobs, hello):
		text = text.format(task = task['code'],
						   old_status = task['status'],
						   new_status = new_status,
						   count = len(jobs),
						   s = '' if len(jobs)==1 else 's',
						   ids = ' '.join(map(str, [j['id'] for j in jobs])))
		if task['status'] == new_status:
			print('%s #%s - No change' % (text, hello))
		else:
			changestr = ("\n\tChange task from '{old_status}' to '{new_status}'"
						 .format(old_status=task['status'], new_status=new_status))
			print('%s #%s%s' % (text, hello, changestr))
			return '%s - %s' % (text, changestr)
		return text


def determine_rendertype(job):
	"""Crappy way to guess if this is a preview render or full render"""
	# move this to api or something
	preview_types = ('render_preview', 'render_still', 'render_test')
	rendertype = job['rendertype'].lower()
	rendertype_override = job['rendertype_override'].lower()

	if rendertype_override:
		is_preview = rendertype_override in preview_types
	else:
		is_preview = rendertype in preview_types
	return 'preview' if is_preview else 'render'

def run(updated_after=None, dry_run=DRY_RUN):
	import qshot.programs.qube._qube_bootstrap as _qube_bootstrap
	import qshot.programs.qube.qube_db as qdb
	new_syncpoint = dt.datetime.now()
	if updated_after is None:
		updated_after = _qube_bootstrap.get_syncpoint(SYNCPOINT_GROUP)

	print('Updating task status for changes since %s' % updated_after)
	statussetter = SetRenderStatus(updated_after)
	statussetter.run(dry_run=dry_run)

	print('\n')
	qdb.set_syncpoint(SYNCPOINT_GROUP, new_syncpoint, commit=not dry_run)

	if statussetter._changes:
		qdb.set_syncpoint2('qube_tasksync2', new_syncpoint, '\n'.join(statussetter._changes),
		                   commit=not dry_run)



if __name__=='__main__':
	run(UPDATED_AFTER)

"""
    Ignore - task has status 'apr'
    Ignore - task has status 'apr'
q021.0_s004.0_render - Qube 'complete' on 1 job (['469468']) #4
	Change task from pend to 'view'
    task has lower status: old:pend/14, new: view/19 - result: True
    Ignore - task has status 'apr'
    Ignore - task has status 'apr'
Ignore failed jobs: kutoppen2 q033.0_s021.0 - bg still v002 still (arnold, raymond) [qrender 3.1c]
    Ignore - task has status 'apr'
    Ignore - task has status 'apr'
Ignore killed jobs: kutoppen2 q015.0_s001.0 - main preview v002 preview (arnold, Nimesh.Zala)
Ignore killed jobs: kutoppen2 q015.0_s002.0 - main preview v002 preview (arnold, Nimesh.Zala)
Ignore killed jobs: kutoppen2 q015.0_s003.0 - main preview v002 preview (arnold, Nimesh.Zala)
Ignore killed jobs: kutoppen2 q015.0_s004.0 - main preview v001 preview (arnold, Nimesh.Zala)
q015.0_s005.0_preview - Qube 'complete' on 1 job (['469801']) #4
	Change task from run to 'view'
    task has lower status: old:run/18, new: view/19 - result: True
q011.5_s006.0_preview - Qube 'complete' on 1 job (['469084']) #4
	Change task from pend to 'view'
    task has lower status: old:pend/14, new: view/19 - result: True
q000.8_s006.0_render - Qube 'running' on 1 job (['469679']) #1
	Change task from pend to 'run'
    task has lower status: old:pend/14, new: run/18 - result: True
q000.8_s008.0_render - Qube 'complete' on 1 job (['469682']) #4
	Change task from pend to 'view'
    task has lower status: old:pend/14, new: view/19 - result: True
q000.8_s010.0_render - Qube 'running' on 1 job (['469688']) #1
	Change task from pend to 'run'
    task has lower status: old:pend/14, new: run/18 - result: True
q000.8_s012.0_render - Qube 'running' on 1 job (['469691']) #1
	Change task from pend to 'run'
    task has lower status: old:pend/14, new: run/18 - result: True
q000.8_s014.0_render - Qube 'running' on 1 job (['469685']) #1
	Change task from pend to 'run'
    task has lower status: old:pend/14, new: run/18 - result: True
q000.8_s015.0_render - Qube 'running' on 1 job (['469694']) #1
	Change task from pend to 'run'
    task has lower status: old:pend/14, new: run/18 - result: True
q039.0_s021.0_render - Qube 'running' on 1 job (['467820']) #1
	Change task from pend to 'run'
    task has lower status: old:pend/14, new: run/18 - result: True
q039.0_s024.0_render - Qube 'complete' on 1 job (['467974']) #4
	Change task from run to 'view'
    task has lower status: old:run/18, new: view/19 - result: True
q002.0_s002.0_render - Qube 'running' on 1 job (['468749']) #1 - No change
    Ignore - task has status 'apr'
    Ignore - task has status 'apr'
q033.0_s018.5_render - Qube 'running' on 1 job (['469649']) #1 - No change
    Ignore - task has status 'apr
"""