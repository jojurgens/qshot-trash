from __future__ import print_function, division
import sys, time
import datetime as dt
import re
from fnmatch import fnmatch
from qshot.qsix import map2

SYNCPOINT_GROUP = 'connect_version_render-1.1'

if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

	import qshot.programs.qube._qube_bootstrap as _qube_bootstrap
	#_qube_bootstrap.qshot_bootstrap()
	UPDATED_AFTER = _qube_bootstrap.fuck_this_shit(SYNCPOINT_GROUP, False)

from qshot import Path
from qshot.sql.model import Shot, Version, Renderjob, commit
import qshot.projectpaths.version_path as version_path
import qshot.programs.qube._qb as qb
import qshot.programs.qube.qube_db as qdb
from qshot.programs.qube.resolve import REGEX_SHOT

# Don't save info to events table, it'll just be a shitload of useless records
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

def connect_shot(shot):
	time_total, current_avg, total_avg = time.time(), [], []

	version_configs = []
	total_count = 0

	versions = Version.find(Version.shot_id==shot.id,
	                        Version.step.in_(['preview', 'render']),
	                        joinedload=['renderjobs'],
	                        precommit=False)

	for v in versions:
		# Construct the versions path. This uses the default projectdir if path
		# saved on version is relative only
		vdir = version_path.get_path(v, fullres=False).parent

		# Look for the config folder
		confdir = vdir / '.config'
		if confdir.exists():
			files = confdir.listdir('*.py')
			total_count += 1
			version_configs.append([shot, v, files])
		else:
			print('CANT FIND %s' % confdir)

	if not version_configs:
		return

	shotcount, jobcount = 0, 0
	version_renders = {}
	for shot, version, conf_files in version_configs:
		shotcount +=1
		for conf_file in conf_files:
			job_ids = conf_file.name.split('submit_jobs_')[1]\
				                    .split('_')[0]\
			                        .split('-')
			if job_ids:
				# We don't really want to hit the Qube db with queries for all
				# render jobs on every shot all the way back to the beginning.

				# For each version that we check, we *should* be able to asume
				# that it is okay if it has renderjobs connected, but if a job
				# is resubmitted or retried later on, there will be new renderjobs
				# that need to be connected to the version in question.

				job_ids = map2(int, job_ids)
				renderjobs_ids = [rj.id for rj in version.renderjobs]
				if all([job_id in renderjobs_ids for job_id in job_ids]):
					##print('All RenderJobs already connected on %s (%s)'
					##      % (v, ','.join(map(str, job_ids))))
					##sys.stdout.flush()
					continue
				# -------------------------------------------------------------

				tm = time.time()
				# Find corresponding jobs in Qube
				if all([id < 400000 for id in job_ids]):
					job_ids
					continue

				qjobs = qb.jobinfo(filters={'id': [int(id) for id in job_ids]})
				if qjobs:
					# Find all jobs with same label (in case users have resubmitted jobs in Qube gui)
					labels = list(set([j['label'] for j in qjobs]))
					qjobs_w_label = qb.jobinfo(filters={'label': labels}) # eg 046d0430-2414-11e9-84de-1860247dfd52

					# Find the corresponding entries in the RenderJob table
					rjobs = Renderjob.find(Renderjob.id.in_([j['id'] for j in qjobs_w_label]))
				else:
					# Jobs have probably been deleted in Qube - cannot search for labels
					print('Found no Qube jobs with ids', job_ids)
					rjobs = Renderjob.find(Renderjob.id.in_(job_ids))
					qjobs_w_label = [{'id': rj.id, 'name': rj.name, 'status': rj.status} for rj in rjobs]
					labels = []

				msg = [
					'shot:       %s' % shot,
					'version:    %s' % version,
					'conf_file:  %s' % conf_file,
					'job ids:    %s' % ', '.join(map2(str, job_ids)),

					'qube jobs:  %s' % '\n            '.join(['%s/%s (%s)' % (j['id'], j['name'], j['status']) for j in qjobs_w_label]),
					'renderjobs: %s' % ', '.join(map2(str, [j.id for j in rjobs])),
					'labels:     %s' % '\n            '.join([l for l in labels])
					]
				print('\n'.join(msg))
				print('\n')
				sys.stdout.flush()
				current_avg.append(time.time()-tm)
				total_avg.append(time.time()-tm)

				# Connect database records
				for rjob in rjobs:
					if ' (qshot, ' in rjob.name:
						rjob.version = None
						rjob.shot = None
						rjob._thumbnail = None
					else:
						jobcount += 1
						rjob.version = version
						rjob.shot = shot
						rjob._thumbnail = version._thumbnail
						version_renders.setdefault((version.code, version.id),
							                       {'version': version, 'renders': []})
						version_renders[(version.code, version.id)]['renders'].append(rjob)

				if jobcount % 10 == 0:
					print(('Finished {jobcount} jobs ({shotcount} shots) in {tm_secs:.2f} sec/{tm_mins:.2f} min\n'
				          '    Current average: {avg_curr:.2f}, Total average: {avg_total:.2f}')
				          .format(avg_curr = sum(current_avg) / len(current_avg),
				                  avg_total = sum(total_avg) / len(total_avg),
				                  tm_secs = time.time()-time_total,
				                  tm_mins = (time.time()-time_total) / 60,
				                  **locals()))
					current_avg = []
					sys.stdout.flush()
					commit()

	# Store job ids as string on versions, to make them visible on versions in
	# gui without needing an extra db query or join
	for (version_code, version_id), entities in version_renders.items():
		##print entities['version']
		##print '    ' + '\n    '.join(['{}/{}'.format(rj.id, rj.name)
		##                              for rj in entities['renders']])
		ids = [rj['id'] for rj in entities['renders']]
		entities['version']._metadata = ' '.join(map2(str, ids))

	commit()

def run(updated_after=None):
	next_syncpoint = dt.datetime.now()
	if updated_after is None:
		updated_after = qdb.get_syncpoint(SYNCPOINT_GROUP)['updated_at']

	if not isinstance(updated_after, dt.datetime):
		raise TypeError("'updated_after' must be a datetime instance")

	jobs = qb.jobinfo2(basicFields=['id','name'],
	                   updatedAfter=updated_after)
	print('Found %i updated jobs' % len(jobs))

	for projectname in ('knutsen2', ):
		shotnames = []
		for j in jobs:
			if (projectname in j['name']
				and any([x in j['name'] for x in ('ass','arnold','nuke')])):
				shotname = re.search(REGEX_SHOT, j['name'])
				if shotname:
					shotname = shotname.group()
					shotnames.append(shotname)
		shotnames = sorted(set(shotnames))

		if shotnames:
			shots = Shot.find(Shot.projectname==projectname,
			                  Shot.code.in_(shotnames))
			total = time.time()
			print('Found %i shots' % len(shots))
			for shot in shots:
				connect_shot(shot)
			print('Connected {0} shots in {1:.2f} seconds'.format(len(shots), time.time()-total))
			sys.stdout.flush()

	qdb.set_syncpoint(SYNCPOINT_GROUP, next_syncpoint, None)

if __name__=='__main__':
	run(UPDATED_AFTER)