from qshot import Path
from qshot.sql.model import Shot, Version, Renderjob
import qshot.projectpaths.version_path as version_path

# Don't save info to events table, it'll just be a shitload of useless records
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

##versions = Version.find(Version.path_base.like(r'%qbackup02%sabeltann%'))
##for v in versions:
##	print v.path_base
##	print v.path_base.replace(r'\\qbackup02\F\purgatory\N\sabeltann', 'purgatory')
##	print
##	v.path_base = v.path_base.replace(r'\\qbackup02\F\purgatory\N\sabeltann', 'purgatory')
##v.commit()

shot = Shot.find_one(Shot.projectname=='sabeltann',
                     Shot.code=='q033.0_s001.0',
                     joinedload=['versions'])

version_configs = []
for v in [v for v in shot.versions if v.status=='purged']:
	# Construct the versions path. This uses the default projectdir if path saved on version is relative only
	vdir = version_path.get_path(v, fullres=False).parent
	print v
	print v.path_root, v.path_base
	print vdir

	# Look for the config folder
	confdir = vdir / '.config'
	if confdir.exists():
		files = confdir.listdir('*.py')
		version_configs.append((shot, v, files])
	else:
		print('CANT FIND %s' % confdir)
	print '*' * 100

#------------------------------------------------------------------------------
# Dummy code
import qshot.programs.qube.qube_db # Sets sys.paths and stuff

for shot, version, conf_file in version_configs:
	versions_ids = 1, 2 # parse py filename

	# Find first corresponding jobs in Qube
	qjobs = qb.jobinfo(filters={'id': [id for id in versions_ids]})

	# Find all jobs with the same label (in case users have resubmitted jobs in Qube gui)
	qjobs_w_label = qb.jobinfo(filters={'label':  qjobs[0]['label']}) # eg 046d0430-2414-11e9-84de-1860247dfd52

	# Find the corresponding entries in the RenderJob table
	rjobs = Renderjob.find(Renderjob.id.in_([j['id'] for j in qjobs_w_label]))


	for rjob in rjobs:
		rjob.version = version
		rjob.shot = shot
