from __future__ import print_function
import time
import qshot.programs.qube.qube_db # Sets sys.paths and stuff
import qb
from qshot import Path
from qshot.sql.model import Shot, Version, Renderjob, commit
import qshot.projectpaths.version_path as version_path

# Don't save info to events table, it'll just be a shitload of useless records
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

def connect_shot(shot):
	version_configs = []
	for v in [v for v in shot.versions if v.step in ('preview', 'render')]:
		# Construct the versions path. This uses the default projectdir if path
		# saved on version is relative only
		vdir = version_path.get_path(v, fullres=False).parent

		# Look for the config folder
		confdir = vdir / '.config'
		if confdir.exists():
			files = confdir.listdir('*.py')
			version_configs.append([shot, v, files])
		else:
			print('CANT FIND %s' % confdir)

	if not version_configs:
		return

	version_renders = {}
	for shot, version, conf_files in version_configs:
		for conf_file in conf_files:
			versions_ids = conf_file.name.split('submit_jobs_')[1]\
				                          .split('_')[0]\
				                          .split('-')
			if versions_ids:
				# Find corresponding jobs in Qube
				qjobs = qb.jobinfo(filters={'id': [int(id) for id in versions_ids]})
				if not qjobs:
					continue

				# Find all jobs with same label (in case users have resubmitted jobs in Qube gui)
				labels = list(set([j['label'] for j in qjobs]))
				qjobs_w_label = qb.jobinfo(filters={'label': labels}) # eg 046d0430-2414-11e9-84de-1860247dfd52

				# Find the corresponding entries in the RenderJob table
				rjobs = Renderjob.find(Renderjob.id.in_([j['id'] for j in qjobs_w_label]))

				msg = [
					'shot:       %s' % shot,
					'version:    %s' % version,
					'conf_file:  %s' % conf_file,
					'job ids:    %s' % ', '.join(map(str, versions_ids)),

					'qube jobs:  %s' % '\n            '.join(['%s/%s (%s)' % (j['id'], j['name'], j['status']) for j in qjobs_w_label]),
					'renderjobs: %s' % ', '.join(map(str, [j.id for j in rjobs])),
					'labels:     %s' % '\n            '.join([l for l in labels])
					]
				print('\n'.join(msg))
				print('\n')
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


	# Store job ids as string on versions, to make them visible on versions in
	# gui without needing an extra db query or join
	for (version_code, version_id), entities in version_renders.items():
		##print entities['version']
		##print '    ' + '\n    '.join(['{}/{}'.format(rj.id, rj.name)
		##                              for rj in entities['renders']])
		ids = [rj['id'] for rj in entities['renders']]
		entities['version']._metadata = ' '.join(map(str, ids))

	commit()

if __name__=='__main__':
	import time
	shots = Shot.find(Shot.projectname=='sabeltann',
	                  joinedload=['versions'])
	total = time.time()
	for shot in shots:
		connect_shot(shot)
	print('Connected {0} shots in {1:.2f} seconds'.format(len(shots), time.time()-total))