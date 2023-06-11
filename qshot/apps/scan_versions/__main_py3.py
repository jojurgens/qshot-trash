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
from typing import Union, Dict, List, Optional, TYPE_CHECKING

if __name__ == '__main__' and sys.version_info.major==2:
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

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

# Import custom libraries and handle environment variables
if os.getenv('USERNAME') == 'jo.jurgens' or '-wing' in sys.argv:
	from qshot.lib.qdebug import wing
	wing()
	sys.path.pop(0)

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


def run(
    project: Union[int, str, Dict, Project, ProjectEntity],
    shots: List[Union[int, str, Dict, Shot, ShotEntity]],
    steps: List[str],
    render_rootdir: str = '',
    render_dirs: Optional[List[str]] = None,
    set_version_status: str = '',
    set_task_status: str = '',
    thumbnails_only: bool = False,
    manifest: str = '',
    skip_thumbnails: Optional[List] = None,
	raise_exceptions = True
    ):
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
            }
			if raise_exceptions:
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


GOOBERS = [
	# exr png tif
	#('spermageddon', 'q202.0_s002.0', 'N:/spermageddon/feature/output/render/q202.0/shots/q202.0_s002.0/main-v005/q202.0_s002.0-main-v005.%05d.exr'),
	# exr
	#('spermageddon', 'q018.0_s002.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s002.0/main-v004/q018.0_s002.0-main-v004.%05d.exr'),

	('spermageddon', 'q018.0_s003.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s003.0/main-v001/q018.0_s003.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s004.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s004.0/main-v001/q018.0_s004.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s005.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s005.0/main-v001/q018.0_s005.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s006.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s006.0/main-v001/q018.0_s006.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s007.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s007.0/main-v001/q018.0_s007.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s008.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s008.0/main-v001/q018.0_s008.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s009.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s009.0/main-v001/q018.0_s009.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s010.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s010.0/main-v001/q018.0_s010.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s011.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s011.0/main-v001/q018.0_s011.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s012.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s012.0/main-v001/q018.0_s012.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s013.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s013.0/fg-v001/q018.0_s013.0-fg-v001.%05d.exr'),
	('spermageddon', 'q018.0_s014.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s014.0/fg-v001/q018.0_s014.0-fg-v001.%05d.exr'),
	('spermageddon', 'q018.0_s015.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s015.0/main-v001/q018.0_s015.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s016.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s016.0/main-v001/q018.0_s016.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s017.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s017.0/main-v001/q018.0_s017.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s018.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s018.0/bg-v001/q018.0_s018.0-bg-v001.%05d.exr'),
	('spermageddon', 'q018.0_s020.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s020.0/main-v001/q018.0_s020.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s021.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s021.0/bg-v001/q018.0_s021.0-bg-v001.%05d.exr'),
	('spermageddon', 'q018.0_s022.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s022.0/main-v001/q018.0_s022.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s023.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s023.0/bg-v001/q018.0_s023.0-bg-v001.%05d.exr'),
	('spermageddon', 'q018.0_s024.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s024.0/main-v001/q018.0_s024.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s025.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s025.0/main-v001/q018.0_s025.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s026.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s026.0/main-v001/q018.0_s026.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s027.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s027.0/main-v001/q018.0_s027.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s028.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s028.0/main-v001/q018.0_s028.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s029.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s029.0/main-v001/q018.0_s029.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s030.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s030.0/main-v001/q018.0_s030.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s031.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s031.0/main-v001/q018.0_s031.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s032.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s032.0/main-v001/q018.0_s032.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s033.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s033.0/main-v001/q018.0_s033.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s034.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s034.0/main-v001/q018.0_s034.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s035.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s035.0/main-v001/q018.0_s035.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s036.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s036.0/main-v001/q018.0_s036.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s037.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s037.0/main-v001/q018.0_s037.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s039.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s039.0/fg-v004/q018.0_s039.0-fg-v004.%05d.exr'),
	('spermageddon', 'q018.0_s040.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s040.0/vfx_skidmarks_v001/vfx_skidmarks_v001.%05d.exr'),
	('spermageddon', 'q018.0_s041.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s041.0/fg-v002/q018.0_s041.0-fg-v002.%05d.exr'),
	('spermageddon', 'q018.0_s042.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s042.0/main-v001/q018.0_s042.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s043.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s043.0/main-v001/q018.0_s043.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s044.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s044.0/main-v001/q018.0_s044.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s045.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s045.0/main-v001/q018.0_s045.0-main-v001.%05d.exr'),
	('spermageddon', 'q018.0_s046.0', 'N:/spermageddon/feature/output/render/q018.0/shots/q018.0_s046.0/main-v001/q018.0_s046.0-main-v001.%05d.exr'),
	('spermageddon', 'q019.0_s033.0', 'N:/spermageddon/feature/output/render/q019.0/shots/q019.0_s033.0/bg-v003/q019.0_s033.0-bg-v003.%05d.exr'),

# total fail:
	#('spermageddon', 'q020.0_s007.0', 'N:/spermageddon/feature/output/render/q020.0/shots/q020.0_s007.0/henrikAovTest-v001/q020.0_s007.0-henrikAovTest-crypto_asset-v001.%04d.exr'),
	('spermageddon', 'q028.3_s006.0', 'N:/spermageddon/feature/output/render/q028.3/shots/q028.3_s006.0/bg-v002/q028.3_s006.0-bg-v002.%05d.exr'),
	('spermageddon', 'q029.6_s011.0', 'N:/spermageddon/feature/output/render/q029.6/shots/q029.6_s011.0/fg-v001/q029.6_s011.0-fg-v001.%05d.exr'),
	('spermageddon', 'q403.0_s004.0', 'N:/spermageddon/feature/output/render/q403.0/shots/q403.0_s004.0/main-v001/q403.0_s004.0-main-v001.%05d.exr'),
]

if __name__ == '__main__':

	#args = _parse_arguments().parse_args()
	#run(**args)

	for pname, shot, rdir in GOOBERS:
		rdir = os.path.dirname(rdir)
		run(pname, shot, ['render'], render_dirs=[rdir])
