import os, sys, imp, time
import logging

def arseparse():
	# -project heltsuper -shots q001.0_s006.0 -steps render -log_broadcast -loglevel NAG
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str)
	parser.add_argument('-shots', nargs='*', type=str_to_list)
	#parser.add_argument('-versions', nargs='*', type=str_to_list)
	parser.add_argument('-steps', nargs='*', type=str_to_list, required=True)
	parser.add_argument('-refresh_thumnbnails', action='store_true')
	parser.add_argument('-refresh_filmstrip', action='store_true')
	parser.add_argument('-metadata', type=str)
	return parser

def str_to_list(value):
	if value:
		if value.endswith(','):
			value = value[:-1]
		if all([x.isdigit() for x in value]):
			return int(value)
	return value

#for i, x in enumerate(sys.argv):
#	if '\n' in x:
#		sys.argv[i] = ' '.join(x.split('\n'))

x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()

while 1:

	import _qshot_bootstrap
	_SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()
	#_qshot_bootstrap.STDOUT_TO_LOGGING = True
	_qshot_bootstrap.setup_logging(level=_SIMPLE_ARGS.get('loglevel', logging.INFO),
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
	from qshot.apps.scan_versions.scan_versions import scan_shot

	#--------------------------------------------------------------------------

	print('"' + '"'.join(sys.argv) + '"')
	print('-' * 100)
	args = sys.argv
	print('"' + '" "'.join(sys.argv) + '"')
	print('-' * 100)

	"""
	rekorden 891
	elkompis 108
	supersilly_pilot 5
	likefintsomfor 2
	accellerator 12
	aukrust_preshow 21
	battlefield 5
	traktorbanen 172
	aukrustdoku 198
	2020_partnertrailer 124
	"""
	from qshot.sql.model import Version
	projects = 'kardemommeby heltsuper'.split(' ')
	projects = 'rekorden elkompis supersilly_pilot likefintsomfor accellerator aukrust_preshow battlefield traktorbanen aukrustdoku 2020_partnertrailer'.split(' ')
	versions = Version.find(Version.projectname.in_(projects),
							#Version.id.in_([197573]),
							Version._filetypes=='exr',
							#Version.tagstr!='exr ok',
							joinedload=['shot'],
							precommit=False)
	shots = {v.shot.id: v.shot for v in versions}

	found_versions = []
	for shotname in sorted(shots):
		for step in ['render', 'preview']:
			try:
				result = scan_shot(versions[0].project, shots[shotname], step, metadata={})
				found_versions.extend(result)
			except Exception as err:
				print(repr(err))
	found_versions
	time.sleep(600)
##	args = arseparse().parse_args()
##
##	project = api.resolve('Project', args.project)
##	shots, versions = None, None
##	if args.shots:
##		shots = api.resolve_entities('Shot', args.shots, project=project,
##									 joinedload=['versions','sequence'])
##	else:
##		shots = [s for s in project.shots if not s.retired]
##	#if args.versions:
##	#	versions = api.resolve('Versions', args.versions, project=project)
##	found_versions = []
##	for shot in shots:
##		for step in args.steps:
##			result = scan_shot(project, shot, step, metadata=args.metadata)
##			found_versions.extend(result)
##	found_versions