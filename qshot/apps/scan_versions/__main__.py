import os, sys, imp, time
import json
if not os.path.exists('S:/pipeline'):
	raise OSError('Cannot find S:/pipeline')
try:
	import studio
except:
	sys.path.append(r'S:\pipeline\qscripts\studio\studio-master')
import studio.path_mapping as paths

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

	# -------------------------------------------------------------------------
	if args.shots:
		shots = api.resolve_entities('Shot', args.shots, project=project,
									 joinedload=['versions','sequence'])
	else:
		shots = [s.id for s in project.shots if not s.retired]

	# Trow away the SqlAlchemy instances, as we will reconnects session for each shot
	project_id = project.id
	shot_ids = [s.id for s in shots]
	if render_rootdir:
		render_rootdir = paths.driveletter(render_rootdir)
	if render_dirs:
		render_dirs = map(paths.driveletter, render_dirs)

	found_versions = []
	for shot_id in shot_ids:
		for step in steps:
			try:
				result = scan.scan_shot(project_id, shot_id, step,
										render_rootdir = render_rootdir,
										render_dirs = render_dirs,
										set_version_status = set_version_status,
										set_task_status = set_task_status,
										thumbnails_only = thumbnails_only,
										skip_thumbnails = skip_thumbnails,
										manifest = manifest)
				found_versions.extend(result)
			except scan.ExtractAovError as err:
				ERRORS.append(err)
			except qshot.exc.NothingFoundError as err:
				ERRORS.append(unicode(err))
		qshot.sql.helpers.replace_sessions() # This may run for so long that db connection is disconnected

	if ERRORS:
		for err in ERRORS:
			print(err)
		raise RuntimeError('Scanning versions failed')


if __name__=='__main__':
	if '-wing' in sys.argv:
		qshot.wing()
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

	import qshot # QShot must be imported AFTER running qshot.startup!
	print(qshot)
	import _qshot_bootstrap
	from qshot import loggers

	_SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()
	#_qshot_bootstrap.STDOUT_TO_LOGGING = True
	_qshot_bootstrap.setup_logging(level=_SIMPLE_ARGS.get('loglevel', loggers.NOTICE),
	                               add_socket_handler=True,
	                               add_stdout_handler=True,
	                               format_template='%(levelname)6s: %(funcName)s: %(message)s')
	
	from qshot import api
	import qshot.apps.scan_versions.scan_versions as scan
	reload(scan)
	#--------------------------------------------------------------------------

	print('"' + '"'.join(sys.argv) + '"')
	print('-' * 100)
	args = sys.argv
	print('"' + '" "'.join(sys.argv) + '"')
	print('-' * 100)

	args = arseparse().parse_args()
	run(**args.__dict__)

# -project heltsuper -steps render -shots q901.0_s001.0 -loglevel DEBUG -skip_thumbnails -set_task_status rev -set_version_status view -manifest "\\qfile02.qvisten.no\heltsuper\feature\output\render\q901.0\shots\q901.0_s001.0\\main-v054\_submitdata_2022-03-18_15.34.52.json" -render_dirs "//qfile02.qvisten.no/heltsuper/feature/output/render/q901.0/shots/q901.0_s001.0//main-v054"
