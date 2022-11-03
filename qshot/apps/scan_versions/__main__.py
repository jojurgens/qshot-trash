import os, sys, imp, time
import json

# from qshot: -project kutoppen3 -steps preview -shots q002.0_s006.0 -loglevel DEBUG
# -project kutoppen3 -steps preview -shots q002.0_s006.0 -loglevel DEBUG -skip_thumbnails -manifest "\\storage\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s006.0\\main-v002\_submitdata_2022-08-29_18.31.39.json" -render_dirs "//storage/kutoppen3/feature/output/preview/q002.0/shots/q002.0_s006.0//main-v002"

# from dline:
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

from qshot import loggers
LOG = loggers.getLogger(__name__)

# Stupid hack to force using 'qshot' as username when this runs from Deadline
if os.getenv('ID'):
	os.environ['USERNAME'] = 'qshot'

print(u'\n\n.:*~*:._.:*~*:._.:*~*:._.:*~*:._.:*~*:._.:*~*:._.:*~*:._.:*~*:.:*~*:._.:*~*:._.:*~*:._.:*~*:._.:*~*:._.:*~*:._.:*~*:._.:*~*:.\n')
print('python %s' % ' '.join(sys.argv).replace('/', '\\'))
print(u'.................................................................................................................................')

if not os.path.exists('S:/pipeline'):
	raise OSError('Cannot find S:/pipeline')
try:
	import studio
except:
	sys.path.append(r'S:\pipeline\qscripts\studio\studio-master')
import studio
import studio.path_mapping as paths
LOG.debug('Imported studio: %s' % studio)

def arseparse():
	# -project rekorden -shots q002.0_s001.0 -steps render
	# -project heltsuper -shots q001.0_s006.0 -steps render -log_broadcast -loglevel NAG
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str)
	parser.add_argument('-shots', nargs='*', type=str_to_list)
	#parser.add_argument('-versions', nargs='*', type=str_to_list)
	parser.add_argument('-steps', nargs='*', type=str_to_list, required=True)
	parser.add_argument('-render_rootdir', type=str)
	parser.add_argument('-render_dirs', nargs='*', type=str_to_list)
	parser.add_argument('-set_version_status', type=str)
	parser.add_argument('-set_task_status', type=str)
	parser.add_argument('-manifest', type=str)
	parser.add_argument('-thumbnail_only', action='store_true')
	parser.add_argument('-skip_thumbnails', action='store_true')
	parser.add_argument('-wing', action='store_true')

	#parser.add_argument('-refresh_thumnbnails', action='store_true')
	#parser.add_argument('-refresh_filmstrip', action='store_true')
	return parser

def str_to_list(value):
	if value:
		if value.endswith(','):
			value = value[:-1]
		if all([x.isdigit() for x in value]):
			return int(value)
	return value

ERRORS = []

def run(project, shots, steps, render_rootdir='', render_dirs=None,
		set_version_status='', set_task_status='', thumbnails_only=False,
		manifest='', skip_thumbnails = None, **swallow):
	project = api.resolve('Project', args.project)
	shots, versions = None, None

	if len(steps)==1 and ',' in steps[0]:
		steps = steps[0].split(',') # fuckit

	# -------------------------------------------------------------------------
	if args.shots:
		shots = api.resolve_entities('Shot', args.shots, project=project,
									 joinedload=['versions','sequence'])
		LOG.debug('Resolved shots: %s' % shots)
	else: # fixme: This will run on all shots in movie. Maybe too agressive?
		shots = [s.id for s in project.shots if not s.retired]
		LOG.debug('Using shot ids: %s' % shots)

	# Trow away the SqlAlchemy instances, as we will reconnect session for each shot
	project_id = project.id
	shot_ids = [s.id for s in shots]
	if render_rootdir:
		render_rootdir = paths.driveletter(render_rootdir)
		LOG.debug('render_rootdir: %s' % render_rootdir)
	if render_dirs:
		render_dirs = map(paths.driveletter, render_dirs)
		LOG.debug('render_dirs: %s' % render_dirs)

	found_versions = []
	for shot_id in shot_ids:
		for step in steps:
			try:
				scan_args = dict(project = project_id,
								 shot = shot_id,
								 step = step,
								 render_rootdir = render_rootdir,
								 render_dirs = render_dirs,
								 set_version_status = set_version_status,
								 set_task_status = set_task_status,
								 thumbnails_only = thumbnails_only,
								 skip_thumbnails = skip_thumbnails,
								 manifest = manifest)
				result = scan.scan_shot(**scan_args)
				found_versions.extend(result)
			except ExtractAovError as err:
				ERRORS.append(err)
			except qshot.exc.NothingFoundError as err:
				ERRORS.append(unicode(err))
		qshot.sql.helpers.replace_sessions() # This may run for so long that db connection is disconnected

	if ERRORS:
		for err in ERRORS:
			print(err)
		raise RuntimeError('Scanning versions failed')


if __name__=='__main__':
	if '-wing' in sys.argv or 'dev' in __file__:
		import qshot
		qshot.wing()
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

	import qshot # QShot must be imported AFTER running qshot.startup!
	import _qshot_bootstrap
	from qshot import loggers

	_SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()
	#_qshot_bootstrap.STDOUT_TO_LOGGING = True
	_qshot_bootstrap.setup_logging(level=_SIMPLE_ARGS.get('loglevel', loggers.DEBUG),
	                               add_socket_handler = True,
	                               add_stdout_handler = True,
	                               format_template='%(levelname)6s: %(message)s # %(filename)s, %(funcName)s(), line %(lineno)s')
	LOG.debug('Imported Qshot: %s' % qshot)

	from qshot import api
	import qshot.apps.scan_versions.scan_versions as scan
	from qshot.apps.scan_versions.helpers import ExtractAovError
	reload(scan)
	#--------------------------------------------------------------------------

	args = arseparse().parse_args()
	run(**args.__dict__)

"""
-project kutoppen3 -steps assetsim -shots q005.0_s004.0 -loglevel DEBUG -set_version_status rev -set_task_status view



-project kutoppen3 -steps assetsim -shots q005.0_s004.0 -loglevel DEBUG -skip_thumbnails -manifest "N:/kutoppen3/feature/output/assetsim/q005.0/shots/q005.0_s004.0/main/v001/preview/_submitdata_2022-11-01_19.10.39.json" -render_dirs "N:/kutoppen3/feature/output/assetsim/q005.0/shots/q005.0_s004.0/main/v001/preview"
-project kutoppen3 -steps assetsim -shots q005.0_s004.0 -loglevel DEBUG -skip_thumbnails -manifest "N:/kutoppen3/feature/output/assetsim/q005.0/shots/q005.0_s004.0/main/v001/preview/_submitdata_2022-11-01_19.10.39.json" -render_dirs "N:/kutoppen3/feature/output/assetsim/q005.0/shots/q005.0_s004.0/main/v001/preview" -set_version_status rev -set_task_status view
-project kutoppen3 -steps assetsim -shots q005.0_s004.0 -loglevel DEBUG -thumbnail_only -manifest "N:/kutoppen3/feature/output/assetsim/q005.0/shots/q005.0_s004.0/main/v001/preview/_submitdata_2022-11-01_19.10.39.json" -render_dirs "N:/kutoppen3/feature/output/assetsim/q005.0/shots/q005.0_s004.0/main/v001/preview"

-project heltsuper -steps cache_anim -shots q901.0_s001.0 -loglevel DEBUG -skip_thumbnails -manifest "//qfile02.qvisten.no/heltsuper/feature/output/cache_anim/q901.0/shots/q901.0_s001.0/main/v001/preview/_submitdata_2022-04-07_21.19.57.json" -render_dirs "//qfile02.qvisten.no/heltsuper/feature/output/cache_anim/q901.0/shots/q901.0_s001.0/main/v001/preview"
-project heltsuper -steps cache_anim -shots q901.0_s001.0 -loglevel DEBUG -skip_thumbnails -manifest "//qfile02.qvisten.no/heltsuper/feature/output/cache_anim/q901.0/shots/q901.0_s001.0/main/v001/preview/_submitdata_2022-04-07_21.19.57.json" -render_dirs "//qfile02.qvisten.no/heltsuper/feature/output/cache_anim/q901.0/shots/q901.0_s001.0/main/v001/preview" -set_version_status rev -set_task_status view
-project kutoppen3 -steps preview -shots q002.0_s001.0 q002.0_s002.0 q002.0_s003.0 q002.0_s004.0 q002.0_s005.0 q002.0_s006.0 q002.0_s007.0 q002.0_s008.0 -loglevel DEBUG

"""

