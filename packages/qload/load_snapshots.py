import sys

if __name__=='__main__':
	from qload import load_snapshots
	snaps = load_snapshots.loadSnapshotList(r'N:/heltsuper/feature/footage/q901.1/anim')
	sys.exit(0)

from qshot.qsix import basestring, map2
from random import randint
import json

try:
	import qtemplates
except:
	from qshot.lib import qtemplates

import qshot
from qshot import api
import qshot.sql.model as m
from qshot import constants as qc
from qshot import icons2 as qicons
from qshot import loggers, Path
from qshot.config.tasks.step import STEPS3
from qshot.qt import QtGui, Qt

from . import CHECK_FILE, SCAN_SNAPSHOT_DIR
from . import constants as c
from . import lib
from . import publish_scratch
from . import requests
from .paths import AssetVariation, AssetMissingVariation
from .publish_scratch import MISSING_FILES_THUMBNAIL, _DEFAULT_THUMBNAIL

LOG = loggers.getLogger(__name__)



if 1:
	def loadSnapshotList(sourceData, # type: AssetVariation | str
						 just_the_path=False,
						 fuckingHackOhMyGod=None, # type: int
						 map_entity=None, # type: bool
						 return_missing_hack = False
						 ):
		path_full = None

		if isinstance(sourceData, basestring):
			path_full = sourceData
		else:
			path_full = sourceData['full_path']

		path_full = Path(path_full).fslash
		if path_full.isfile():
			path_full = path_full.parent

		LOG.debug('loadSnapshotList for "%s"' % path_full)

		# Find all PublishEvents for given file, filtering by full path
		publishevents = requests.publishevents_by_path(path_full)

		# infinite recurse on extract() - never mind
		if publishevents:
			if isinstance(publishevents[0], m.PublishEvent):
				qshot.RAISE_HELL('PublishEvent is sql record')
				publishevents = [x.__dict__.copy() for x in publishevents]
			elif not isinstance(publishevents[0], dict):
				publishevents = [x.DATA for x in publishevents]

		if isinstance(sourceData, basestring):
			filename = Path(publishevents[0]['path_full']).name
		else:
			filename = Path(sourceData['dev_path']).name

		snapshotdir = Path(path_full, '_snapshots', filename)
		if not snapshotdir.exists():
			snapshotdir = snapshotdir.replace('/_snapshots', 'snapshots')

		registered_snapshots = [
			Path(path_full, publishevent['snapshot_dir'])
			for publishevent in publishevents
			]

		snapshots = []
		already_registered = []
		if snapshotdir.exists():
			snapshotdir_contents = snapshotdir.listdir()

			for thing in snapshotdir_contents:
				if thing.isfile():
					continue
				elif Path(thing, filename).exists():
					if thing in registered_snapshots:
						#print('Already registered: %s' % thing)
						already_registered.append(thing)
					else:
						snapshots.append(thing)
		##if snapshots:
		##	print('Fond %i orphaned snapshots' % len(snapshots))
		##if already_registered:
		##	print('Fond %i already registered publishevents' % len(already_registered))

		for x in publishevents:
			x['entity_type'] = 'PublishEvent'
			x['PROJECTFILE_WHORE_HACK'] = sourceData
			x['fuckingHackOhMyGod'] = fuckingHackOhMyGod
			if return_missing_hack:
				x['REGISTERED'] = True

		publishevents2 = [pub for pub in publishevents]
		for snap in snapshots:
			screengrab = Path(snap, 'screengrab.png')
			if screengrab.exists():
				thumbnail = json.dumps({
					'JSON': True,
					'thumbnail_path': screengrab,
					'thumbnail_sizes': [[320, 180]]
				})
			else:
				thumbnail = ''
			publishevents2.append({
				'entity_type': 'PublishEvent',
				'code': snap.name,
				'id': id(snap),
				'path_full': path_full,
				'snapshot_dir': snap.replace(path_full, ''),
				'snapshot_dir_full_path': Path(path_full, snap.replace(path_full, '')),
				'message': '-Snippetty SNOP',
				'created_at': Path(snap, filename).created().datetime,
				'created_by_str': 'Unknown User',
				'_thumbnail': thumbnail
			})
			if return_missing_hack:
				publishevents2[-1]['REGISTERED'] = False
			#Path(path_full, snap.replace(path_full, '')).isdir()
		return publishevents2

def fetch_latest_snapshot_thumbnail(projectfiles, inject=True):
	pfile_paths = []
	assetnames = []
	for pfile in projectfiles:
		if 'placeholders' in pfile.thumbnail['thumbnail_path']:
			pfile_paths.append(Path(pfile.full_path).name)
			assetnames.append(pfile['entity']['code'])
	assetnames = '("%s")' %  '", "'.join(tuple(set(map(str, assetnames))))
	filenames = '("%s")' %  '", "'.join(tuple(set(map(str, pfile_paths))))

	from qshot.api import execute_query
	#assetnames = str(tuple([x['entity']['code'] for x in assetnames]
	#like_conditions = (
	#	" OR ".join(
	#		["path_full LIKE '{}%'".format(Path(path).parent) for path in pfile_paths]
	#))
	query = (
		"SELECT snapshot_file, _thumbnail"
		" FROM PublishEvent"
		" WHERE snapshot_file IN {filenames}"
		.format(
			projectname = projectfiles[0]['project']['code'],
			filenames = filenames
		)
	) # 		" GROUP BY path_full LIMIT 1"

	print(query)
	publish_events = execute_query(query)
	print(len(publish_events))

	thumnbnails = {x['snapshot_file']: x['_thumbnail'] for x in publish_events}
	for pf in projectfiles:
		devfile = Path(pf.dev_path).name
		if devfile in thumnbnails:
			print('HOLD KJEFT BIKKJE;', devfile)
			pf.thumbnail = qshot.thumbnail.extract_thumbnail(thumnbnails[devfile])

		else:
			print('PISS', devfile)


##	thumbs = {
##		x['path_full']: x['_thumbnail'] for x in execute_query(query)
##	}
##	for pfile in projectfiles:
##		pfile