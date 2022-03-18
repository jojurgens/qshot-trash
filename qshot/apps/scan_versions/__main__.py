import os, sys, imp, time
import json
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
		set_version_status='', set_task_status='',
		manifest='', **swallow):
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
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

	import _qshot_bootstrap
	from qshot import loggers
	_SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()
	#_qshot_bootstrap.STDOUT_TO_LOGGING = True
	_qshot_bootstrap.setup_logging(level=_SIMPLE_ARGS.get('loglevel', loggers.NOTICE),
	                               add_socket_handler=True,
	                               add_stdout_handler=True,
	                               format_template='%(levelname)6s: %(funcName)s: %(message)s')

	import qshot
	if qshot.DEBUGMODE:
		try:
			import qshot.lib.debug as debug
			debug.wing()
		except:
			pass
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
	if args.wing or qshot.DEBUGMODE:
		qshot.wing()
	run(**args.__dict__)

##	"""
##	rekorden 891
##	elkompis 108
##	supersilly_pilot 5
##	likefintsomfor 2
##	accellerator 12
##	aukrust_preshow 21
##	battlefield 5
##	traktorbanen 172
##	aukrustdoku 198
##	2020_partnertrailer 124
##	"""
##	from qshot.sql.model import Version
##	projects = 'kardemommeby heltsuper'.split(' ')
##	projects = 'rekorden elkompis supersilly_pilot likefintsomfor accellerator aukrust_preshow battlefield traktorbanen aukrustdoku 2020_partnertrailer'.split(' ')
##	versions = Version.find(Version.projectname.in_(projects),
##							#Version.id.in_([197573]),
##							Version._filetypes=='exr',
##							#Version.tagstr!='exr ok',
##							joinedload=['shot'],
##							precommit=False)
##	shots = {v.shot.id: v.shot for v in versions}
##
##	found_versions = []
##	for shotname in sorted(shots):
##		for step in ['render', 'preview']:
##			try:
##				result = scan_shot(versions[0].project, shots[shotname], step, metadata={})
##				found_versions.extend(result)
##			except Exception as err:
##				print(repr(err))
##	found_versions
##	time.sleep(600)