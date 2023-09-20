# -*- coding: utf-8 -*-
"""
This module is used for scanning a specified project and shots in Qshot.

Run a scanner for the specified project and shots, and allows options to customize
scanning process such as setting version and task status, specifying directories to
scan for renderings, skipping thumbnails and more.
"""

import os
import sys
from argparse import ArgumentParser
from typing import Union, Dict, List, Optional

if __name__ == '__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

INSTAFAIL = 'dev' in __file__.lower() or 'qscripts' in __file__
if INSTAFAIL:
	import _qshot_bootstrap
	_qshot_bootstrap.ERRORLOGGER = False

import _qshot_bootstrap
import qshot.apps.scan_versions.scan_versions as scan
from qshot import api, loggers
from qshot.apps.scan_versions.helpers import ExtractAovError
from qshot.qsix import unicode
import qshot.core.exceptions
import qshot.sql.helpers
from qshot import api
import qshot.apps.scan_versions.scan_versions as scan
from qshot.apps.scan_versions.helpers import ExtractAovError
from qshot.qsix import map2

try:
	from studio import path_mapping
except:
	sys.path.append(r'S:\pipeline\qscripts\studio\studio-master')
from studio import path_mapping


from qshot import loggers
LOG = loggers.getLogger(__name__)
LOG.debug('Imported Qshot: %s' % qshot)

if 1: # TYPE_CHECKING:
	from qshot.api import ProjectEntity, ShotEntity
	from qshot.sql.model import Project, Shot
# Constants
PIPELINE_PATH = 'S:/pipeline'
##QSHELL_PATH = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-master\qshot\lib\qdebug'

##if os.getenv('USERNAME') == 'jo.jurgens' or '-wing' in sys.argv:
##	from qshot.lib.qdebug import wing
##	wing()
##	sys.path.pop(0)

if os.getenv('ID'):
	# Stupid hack to force using 'qshot' as username when this runs from Deadline
	os.environ['USERNAME'] = 'qshot'

# Initialize logger
LOG = loggers.getLogger(__name__)

ERRORS = []


def resolve_paths(render_rootdir: str = '', render_dirs: Optional[List[str]] = None):
	"""
	Converts UNC paths to drive letter paths for render directories.
	"""
	if render_rootdir:
		render_rootdir = path_mapping.driveletter(render_rootdir)
		LOG.debug(f'render_rootdir: {render_rootdir}')

	if render_dirs:
		render_dirs = map2(path_mapping.driveletter, render_dirs)
		LOG.debug(f'render_dirs: {render_dirs}')

	return render_rootdir, render_dirs


def _parse_arguments() -> ArgumentParser:
	"""
	Parses command line arguments.
	"""
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str)
	parser.add_argument('-shots', nargs='*', type=_str_to_list)
	parser.add_argument('-steps', nargs='*', type=_str_to_list, required=True)
	parser.add_argument('-render_rootdir', type=str)
	parser.add_argument('-render_dirs', nargs='*', type=_str_to_list)
	parser.add_argument('-set_version_status', type=str)
	parser.add_argument('-set_task_status', type=str)
	parser.add_argument('-manifest', type=str)
	parser.add_argument('-thumbnail_only', action='store_true')
	parser.add_argument('-skip_thumbnails', action='store_true')
	parser.add_argument('-wing', action='store_true')

	return parser


def _str_to_list(value: str) -> Union[int, str]:
	"""
	Convert comma separated string values to a list.
	"""
	if value:
		if value.endswith(','):
			value = value[:-1]
		if all([x.isdigit() for x in value]):
			return int(value)
	return value


def run(project: Union[int, str, Dict, Project, ProjectEntity],
		shots: List[Union[int, str, Dict, Shot, ShotEntity]],
		steps: List[str],
		render_rootdir: str = '',
		render_dirs: Optional[List[str]] = None,
		set_version_status: str = '',
		set_task_status: str = '',
		thumbnails_only: bool = False,
		manifest: str = '',
		skip_thumbnails: Optional[List] = None,
		raise_exceptions = True,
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
	# Resolve project to an SqlAlchemy record
	project = api.resolve('Project', project)

	# Check if steps is a comma separated string and convert to list
	if len(steps) == 1 and ',' in steps[0]:
		steps = steps[0].split(',')

	# If specific shots are provided, resolve them to SqlAlchemy records
	if shots:
		shots = api.resolve_entities('Shot', shots, project=project, joinedload=['versions', 'sequence'])
		LOG.debug(f'Resolved shots: {shots}')
	else:
		# If no shots are provided, scan all non-retired shots in the project
		shots = [s for s in project.shots if not s.retired]
		LOG.debug(f'Using shot ids: {shots}')

	# Save ids for later use and convert paths
	project_id = project.id
	shot_ids = [s.id for s in shots]
	render_rootdir, render_dirs = resolve_paths(render_rootdir, render_dirs)

	# Run scanner for each shot in each step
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
				except (ExtractAovError, qshot.core.exceptions.NothingFoundError) as err:
					ERRORS.append((unicode(err), scan_args))

		# Reconnect to the database for each shot, as the `scan_shot` function may run for a long time
		qshot.sql.helpers.replace_sessions()

	# If there were any errors during scanning, print them and raise a `RuntimeError`
	if ERRORS:
		for err in ERRORS:
			print(err[0])
		raise RuntimeError('Scanning versions failed')
	return found_versions

if __name__ == '__main__':
	args = _parse_arguments().parse_args()
	run(**args.__dict__)



##def _tracefunc(frame, event, arg, skip_sqlalchemy=False):
##	try:
##		if event == "call":
##			filename = frame.f_code.co_filename
##			funcname = frame.f_globals["__name__"] + "." + frame.f_code.co_name
##			#if (
##			#	'qshot' in filename
##			#	and 'qpath' not in filename
##			#	and not any(
##			#		[
##			#			frame.f_globals["__name__"]
##			#			in ('qshot.api.entitylist_base', 'qshot.lib.dicts')
##			#		]
##			#	)
##			#	and not any(
##			#		[
##			#			funcname
##			#			in (
##			#				'qshot.api.cache.__getitem__',
##			#				'qshot.api.project.__init__',
##			#				'qshot.api.project._parse_properties',
##			#				'qshot.api.entitylist.__init__',
##			#			)
##			#		]
##			#	)
##			#):
##			if frame.f_globals["__name__"] == 'qshot.apps.scan_versions':
##				try:
##					loc = str(frame.f_locals)[:100]
##					print("call", frame.f_globals["__name__"] + "." + frame.f_code.co_name, loc)
##				except:
##					print("call", frame.f_globals["__name__"] + "." + frame.f_code.co_name, '<frame.f_locals>')
##
##				#elif event == "return":
##				#	try:
##				#		arg = str(arg)[:100]
##				#		print("return", frame.f_globals["__name__"] + "." + frame.f_code.co_name, arg)
##				#	except:
##				#		print("return", frame.f_globals["__name__"] + "." + frame.f_code.co_name, '<arg>')
##	except:
##		pass
##	return _tracefunc