from __future__ import print_function

import os, sys
sys.argv.extend([
	'-log_to_stdout',
	'-log_format_template',
	'%(levelname)-6s%(funcName)25s %(message)-120s - %(name)-45s - %(pathname)s:%(lineno)s'
])
if '-loglevel' not in sys.argv:
	sys.argv.extend(['-loglevel', 'DEBUG'])

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

if os.getenv('USERNAME')=='jo.jurgens':
	sys.path.insert(0, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-master\qshot\lib\qdebug')
	from helpers import wing # type: ignore
	wing()
	sys.path.pop(0)

#-project sabeltann2 -steps slaprender -shots q017.0_s011.0 -loglevel DEBUG -skip_thumbnails -manifest \storage.qvisten.no\film\sabeltann2\feature\output\slaprender\q017.0\q017.0_s011.0\main\v012\_submitdata_2024-03-12_02.49.24.json -render_dirs \storage.qvisten.no\film\sabeltann2\feature\output\slaprender\q017.0\q017.0_s011.0\main\v012 -log_to_stdout
# -project sabeltann2 -steps render -shots q027.0_s001.0 -loglevel DEBUG
# -project sabeltann2 -steps cfxsim slaprender -shots q027.0_s002.0 -loglevel DEBUG
# -project spermageddon -steps render -shots q093.0_s011.0 -loglevel DEBUG
#  -project spermageddon -steps assetsim render comp anim2d crowdsim vfx cache_anim preview -shots q020.0_s001.0 -loglevel DEBUG
# -project sabeltann2 -steps render -shots q401.0_s001.0 -loglevel DEBUG
# -project sabeltann2 -steps cache_anim -shots q015.0_s001.0 -loglevel DEBUG -log_broadcast -log_to_stdout -
# -project sabeltann2 -steps slaprender -shots q018.0_s003.0 -loglevel DEBUG

# -project spermageddon -steps render -shots q093.0_s011.0 -loglevel DEBUG -skip_thumbnails -manifest "//storage.qvisten.no/film/spermageddon/feature/output/render/q093.0/shots/q093.0_s011.0/set-v002/_submitdata_2024-02-13_10.10.34.json" -render_dirs "//storage.qvisten.no/film/spermageddon/feature/output/render/q093.0/shots/q093.0_s011.0/set-v002"

INSTAFAIL = 'qscripts' in __file__
if INSTAFAIL:
	import _qshot_bootstrap
	_qshot_bootstrap.ERRORLOGGER = False

import qshot
from qshot.qsix import unicode, map2
from qshot import loggers

if qshot.TYPE_CHECKING:
	from typing import Callable, Literal
	from qshot.sql.model import Project, Shot
	from qshot.api.typehint_helpers import ProjectEntity, ShotEntity

LOG = loggers.getLogger(__name__)

##import rich.logging
##rich_handler = rich.logging.RichHandler()
##LOG.addHandler(rich_handler)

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
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str)
	parser.add_argument('-shots', nargs='*', type=str_to_list)
	parser.add_argument('-steps', nargs='*', type=str_to_list, required=True)
	parser.add_argument('-render_rootdir', type=str)
	parser.add_argument('-render_dirs', nargs='*', type=str_to_list)
	parser.add_argument('-set_version_status', type=str)
	parser.add_argument('-set_task_status', type=str)
	parser.add_argument('-manifest', type=str)
	parser.add_argument('-thumbnail_only', action='store_true')
	parser.add_argument('-skip_thumbnails', action='store_true')
	parser.add_argument('-wing', action='store_true')
	return parser


def str_to_list(value):
	if value:
		if value.endswith(','):
			value = value[:-1]
		if all([x.isdigit() for x in value]):
			return int(value)
	return value



def run(
	    project,  # type: int | str | dict | ProjectEntity | Project
	    shots,  # type: list[int | str | dict | ShotEntity | Shot]
	    steps,  # type: list[str]
	    render_rootdir = '',  # type: str
	    render_dirs = None,  # type: list[str]
	    set_version_status = '',  # type: list
	    set_task_status = '',
	    thumbnails_only = False,
	    manifest = '',
	    skip_thumbnails = None,
	    **swallow
	):
	"""
	Run a scanner for the specified project and shots.

	Args:
	``project``:
		The project to scan. Can be specified by either its id, code - or a qshot
		project entity or record.
	``shots``:
		The shot to scan. Can be specified by either its id, a code - or qshot
		shot entities or records.
	``steps``:
		A list of steps to scan for, e.g. ["comp", "fx"].
	``render_rootdir``:
		The root directory to scan for renderings. Defaults to '', in which case the
		directory will be decided by qtemplates.
	``render_dirs``:
		A list of directories to scan for renderings. Defaults to None, in which case
		the scanner will simply look for subdirs to the root folder.
	``set_version_status``:
		The status to set the VersionEntity to. Defaults to an empty string.
	``set_task_status``:
		The status to set the TaskEntity to. Defaults to an empty string.
	``thumbnails_only``:
		If True, only scans for thumbnails. Defaults to False.
	``manifest``:
		The path to a manifest file to use. Defaults to an empty string.
	``skip_thumbnails``:
		A list of thumbnail versions to skip. Defaults to None.

	Returns:
	A list of ``Version`` records found during the scan.

	Raises:
	RuntimeError: If scanning versions failed.
	"""
	from qshot.apps.scan_versions import SCAN_ERRORS

	# Resolve project to an SqlAlchemy record
	project = api.resolve('Project', args.project)

	# Check if steps is a comma separated string and convert to list
	if len(steps) == 1 and ',' in steps[0]:
		steps = steps[0].split(',')  # fuckit

	# -------------------------------------------------------------------------
	# If specific shots are provided, resolve them to SqlAlchemy records
	if len(args.shots)==1 and '\n' in args.shots[0]:
		args.shots = args.shots[0].split('\n')
	if args.shots:
		shots = api.resolve_entities(
			'Shot', args.shots, project=project,
			joinedload=['versions', 'sequence']
		)
		LOG.debug('Resolved shots: %s' % shots)
	else:
		# If no shots are provided, scan all non-retired shots in the project
		shots = sorted(
			[s for s in project.shots if not s.retired],
			key = lambda s: s.code
		)
		LOG.debug('Using shot ids: %s' % shots)

	# Trow away the SqlAlchemy instances, as we will reconnect session for each shot
	project_id = project.id
	shot_ids = [s.id for s in shots]

	# If render_rootdir is provided, convert any unc paths to driveletter paths
	if render_rootdir:
		render_rootdir = paths.driveletter(render_rootdir)
		LOG.debug('render_rootdir: %s' % render_rootdir)

	# If render_dirs is provided, convert any unc paths to driveletter paths
	if render_dirs:
		render_dirs = map2(paths.driveletter, render_dirs)
		LOG.debug('render_dirs: %s' % render_dirs)

	found_versions = []
	for shot_id in shot_ids:
		for step in steps:
			scan_args = {
                'project': project_id,
                'shot': shot_id,
                'step': step,
                'render_rootdir': render_rootdir,
                'render_dirs': render_dirs,
                'set_version_status': set_version_status,
                'set_task_status': set_task_status,
                'thumbnails_only': thumbnails_only,
                'skip_thumbnails': skip_thumbnails,
                'manifest': manifest,
				'instafail': INSTAFAIL
            }
			if INSTAFAIL:
				result = scan.scan_shot(**scan_args)
				found_versions.extend(result)
			else:
				try:
					result = scan.scan_shot(**scan_args)
					found_versions.extend(result)
				except ExtractAovError as err:
					SCAN_ERRORS.append((err, scan_args))
				except qshot.exc.NothingFoundError as err:
					SCAN_ERRORS.append((unicode(err), scan_args))

		# Reconnect to the database for each shot, as the `scan_shot` function may run for a long time
		qshot.sql.helpers.replace_sessions()

	# If there were any errors during scanning, print them and raise a `RuntimeError`
	if SCAN_ERRORS:
		print('*'*100)
		print('ERRORS:')
		for err in SCAN_ERRORS:
			print(err[0])
		print('*'*100)
		raise RuntimeError('Finished scanning, but some errors occurrred. See details above')


if __name__ == '__main__':
	if '-wing' in sys.argv or 'dev' in __file__:
		import qshot
		qshot.wing()

	# Add this version of Qshot to top of sys.path when running this file directly
	import os
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)
	#...........................................................................

	import qshot  # QShot must be imported AFTER running qshot.startup!
	import _qshot_bootstrap
	from qshot import loggers

	_SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()
	"""
	_qshot_bootstrap.setup_logging(
        loglevel = _SIMPLE_ARGS.get('loglevel', loggers.DEBUG),
        log_broadcast = True,
        log_prints = True,
        format_template = '%(levelname)6s: %(message)s # %(filename)s, %(funcName)s(), line %(lineno)s',
    )
	"""
	LOG.debug('Imported Qshot: %s' % qshot)

	from qshot import api
	import qshot.apps.scan_versions.scan_versions as scan
	from qshot.apps.scan_versions.helpers import ExtractAovError

	# --------------------------------------------------------------------------

	args = arseparse().parse_args()
	run(**args.__dict__)