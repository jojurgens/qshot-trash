from __future__ import print_function

import os, sys
sys.argv.extend([
	'-log_to_stdout',
	'-log_format_template',
	'%(levelname)-6s%(funcName)25s %(message)-120s # %(name)s:%(lineno)s'
])
if '-loglevel' not in sys.argv:
	sys.argv.extend(['-loglevel', 'DEBUG'])

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

if os.getenv('USERNAME')=='jo.jurgens' or '-wing' in sys.argv:
	sys.path.insert(0, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-master\qshot\lib\qdebug')
	from helpers import wing # type: ignore
	wing()
	sys.path.pop(0)

INSTAFAIL = 'qscripts' in __file__ or 'dev' in __file__.lower()
if INSTAFAIL:
	import _qshot_bootstrap
	_qshot_bootstrap.ERRORLOGGER = False

import qshot
from qshot.qsix import unicode, map2
from qshot import loggers

if qshot.TYPE_CHECKING:
	from typing import Callable, Literal, Optional as op, Union as un
	from qshot.sql.model import Project, Shot
	from qshot.api.typehint_helpers import ProjectEntity, ShotEntity

LOG = loggers.getLogger('qshot.apps.scan_versions')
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

	parser.add_argument(
		'-project', type=str,
		help=('The project to scan. Can be specified by either its id, code '
		      '- or a qshot project entity or record.')
	)
	parser.add_argument(
		'-shots', nargs='*', type=str_to_list,
		help=('The shot(s) to scan. Can be specified by either id, code, '
		      'or qshot shot entities or records.')
	)
	parser.add_argument(
		'-steps', nargs='*', type=str_to_list, required=True,
		help=('A list of steps to scan for, e.g. ["comp", "fx"].')
	)
	parser.add_argument(
		'-render_rootdir', type=str,
		help=('The root directory to scan for renderings. Defaults to an empty '
		      'string, in which case the directory will be decided by qtemplates.')
	)
	parser.add_argument(
		'-render_dirs', nargs='*', type=str_to_list,
		help=('A list of directories to scan for renderings. Defaults to None, '
		      'in which case the scanner will look for subdirs of the root folder.')
	)
	parser.add_argument(
		'-set_version_status', type=str,
		help=('The status to set the VersionEntity to.')
	)
	parser.add_argument(
		'-set_task_status', type=str,
		help=('The status to set the Task to.')
	)
	parser.add_argument(
		'-manifest', type=str,
		help=('The path to a manifest file to use.')
	)
	parser.add_argument(
		'-thumbnail_only', action='store_true',
		help='If True, only scans for thumbnails.'
	)
	parser.add_argument(
		'-skip_thumbnails', action='store_true',
		help='If True, skip scanning thumbnails.'
	)
	parser.add_argument(
		'-shots_with_versions', action='store_true',
		help='Only scans shots that already have versions.'
	)
	parser.add_argument(
		'-wing', action='store_true',
		help='Run in wing mode.'
	)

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
	    shots_with_versions = False,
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
	``shots_with_versions``:
		Only scans shots that already have versions.

	Returns:
	A list of ``Version`` records found during the scan.

	Raises:
	RuntimeError: If scanning versions failed.
	"""
	from qshot.apps.scan_versions import SCAN_ERRORS

	# Resolve project to an SqlAlchemy record
	project = api.resolve_one_strict('Project', args.project) # type: m.Project

	# Check if steps is a comma separated string and convert to list
	if len(steps) == 1 and ',' in steps[0]:
		steps = steps[0].split(',')  # fuckit

	# -------------------------------------------------------------------------

	if shots:
		# If specific shots are provided, resolve them to SqlAlchemy records
		if len(args.shots)==1 and '\n' in args.shots[0]:
			args.shots = args.shots[0].split('\n')
		shots = api.resolve_entities(
			'Shot', args.shots, project=project,
			joinedload=['versions', 'sequence']
		)
		LOG.debug('Resolved shots: %s' % shots)

	elif not shots_with_versions:
		# If no shots are provided AND `shots_with_versions` is True, we will be
		# scanning all shots that already have versions. This is fetched below.
		# If not, we will scan ALL shots on the project, which we\ll fetch now...
		shots = sorted(
			[s for s in project.shots if not s.retired],
			key = lambda s: s.code
		)
		LOG.debug('Using shot ids: %s' % shots)

	if shots_with_versions:
		# Restrict scan to those shots that already do have versions on them
		# ToDo: Scan shots that have active tasks?
		from qshot.sql.model import Version, Shot

		versions_shots = (
			Version.query(Version.shot_id, Shot)
			.join(Shot)
			.filter(
				Version.project_id == project.id,
				Version.step.in_(steps))
			.group_by(Version.shot_id)
		).all()

		if shots:
			versions_shots = [s.id for v, s in versions_shots]
			shots = [s for s in shots if s.id in versions_shots]
		else:
			shots = [s for v, s in versions_shots]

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
	processed = []

	for i, shot_id in enumerate(shot_ids):
		processed.append(shot_id)

		LOG.debug('..........................=project,id, step.in_(steps)......................................')
		LOG.info('Scanning %i of %i shots' % (i+1, len(shot_ids)))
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

	LOG.debug('Finished scanning %i of %i shots' % (i+1, len(shot_ids)))

	# If there were any errors during scanning, print them and raise a `RuntimeError`
	if SCAN_ERRORS:
		print('*' * 100)
		print('ERRORS:')
		for err in SCAN_ERRORS:
			print(err[0])
		print('*' * 100)
		raise RuntimeError(
			'Finished scanning, but some errors occurrred. See details above'
		)

if __name__ == '__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)
	# ...........................................................................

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

# -project sabeltann2 -steps render -shots q055.0_s016.0 -loglevel DEBUG -skip_thumbnails -manifest "//storage.qvisten.no/film/sabeltann2/feature/output/render/q055.0/q055.0_s016.0/FG/_submitdata_2024-10-09_20.14.09.json" -render_dirs "//storage.qvisten.no/film/sabeltann2/feature/output/render/q055.0/q055.0_s016.0/FG/v001" -set_version_status rev -set_task_status view
# -project fullgass -steps preview -shots q201.0_s001.0 -loglevel DEBUG -manifest "\\storage.qvisten.no\film\fullgass\feature\output\preview\q201.0\q201.0_s001.0\main\_submitdata_2024-09-26_11.45.35.json" -render_dirs "\\storage.qvisten.no\film\fullgass\feature\output\preview\q201.0\q201.0_s001.0\main\v003"
# -project sabeltann2 -steps comp -shots q067.0_s006.0 -loglevel DEBUG -log_to_stdout -log_format_template "%(levelname)-6s%(funcName)25s %(message)-120s # %(name)s:%(lineno)s"