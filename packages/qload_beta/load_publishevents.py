import sys

if __name__ == '__main__':
	from qload import load_publishevents

	snaps = load_publishevents.load_publishevents(
	    'N:/sabeltann2/feature/asset/char/pinky/rig/default/dev'
	)
	sys.exit(0)

from qshot.qsix import basestring
import json
import qshot
import qshot.sql.model as m
from qshot import loggers, Path
from . import requests

if qshot.TYPE_CHECKING:
	from .load import AssetVariation # type: ignore

LOG = loggers.getLogger(__name__)


def load_publishevents(sourceData):
	# type: (AssetVariation | str) -> list
	path_full = None

	if isinstance(sourceData, basestring):
		path_full = sourceData
	else:
		path_full = sourceData['full_path']

	path_full = Path(path_full).fslash
	if path_full.isfile():
		path_full = path_full.parent

	LOG.debug('load_publishevents for "%s"' % path_full)

	# Find all PublishEvents for given file, filtering by full path
	publishevents = requests.publishevents_by_path(path_full)

	# infinite recurse on extract() - never mind
	if publishevents:
		if isinstance(publishevents[0], m.PublishEvent):
			qshot.RAISE_HELL('PublishEvent is sql record')
			publishevents = [x.__dict__.copy() for x in publishevents]
		elif not isinstance(publishevents[0], dict):
			publishevents = [x.DATA for x in publishevents]

	publishevents2 = []
	for pub in publishevents:
		snapdir = Path(path_full, pub['snapshot_dir'])

		publishevents2.append({
			'entity_type':    'PublishEvent',
			'code':           snapdir.name,
			'id':             pub['id'],
			'path_full':      path_full,
			'snapshot_dir':   snapdir.replace(path_full, ''),
			'message':        pub['message'],
			'created_at':     pub['created_at'],
			'created_by_str': pub['created_by_str'],
			'snapshot_dir_full_path': Path(path_full, snapdir.replace(path_full, '')),
			'_thumbnail': json.dumps({
				'JSON': True,
				'thumbnail_path': Path(snapdir, 'screengrab.png'),
				'thumbnail_sizes': [[320, 180]]
			})
		})
	return publishevents2


def fetch_latest_snapshot_thumbnail(projectfiles, inject=True):
	pfile_paths = []
	assetnames = []
	for pfile in projectfiles:
		if 'placeholders' in pfile.thumbnail['thumbnail_path']:
			pfile_paths.append(Path(pfile.full_path).name)
			assetnames.append(pfile['entity']['code'])
	assetnames = '("%s")' %  '", "'.join(tuple(set(map(str, assetnames))))
	filenames  = '("%s")' %  '", "'.join(tuple(set(map(str, pfile_paths))))

	from qshot.api import execute_query

	query = (
	    "SELECT snapshot_file, _thumbnail"
	    " FROM PublishEvent"
	    " WHERE snapshot_file IN {filenames}"
	    " ORDER BY snapshot_file, id ASC"
		.format(
	        projectname=projectfiles[0]['project']['code'], filenames=filenames
	    )
	)
	publish_events = execute_query(query)

	thumnbnails = {x['snapshot_file']: x['_thumbnail'] for x in publish_events}
	for pf in projectfiles:
		devfile = Path(pf.dev_path).name
		if devfile in thumnbnails:
			pf.thumbnail = qshot.thumbnail.extract_thumbnail(
			    thumnbnails[devfile], sql=True
			)
