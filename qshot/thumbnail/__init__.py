import datetime
try:
	# ujson is a lot faster than standard json. msgpack is even faster when it
	# comes to deserializing, but it's not completely reliable
	import ujson as _json
except:
	import json as _json

import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.lib.helpers as h
import qshot.config as CONFIG

from config_thumbnail import *
from paths import get_thumbnail_paths, get_entity_thumbnail_path

import qshot.loggers2 as _loggers
LOG = _loggers.getLogger(__name__)

# This is used while debugging batch convert jobs
_ERRORS = {
    'filmstrip source missing': [],
    'thumbnail source missing': [],
    'ImageMagickError': []
}
ERROR_HANDLING = 'ignore' # 'report', 'strict, 'ignore'
THUMBNAIL_JSON = False
THUMBNAIL_COMPARE = False
from qshot import Path
from paths import *

def _eval_old_thumbnail(text):
	if text in ('None',''):
		return {}
	if text.startswith('{') and text.endswith('}'):
		try:
			return eval(text)
		except ValueError:
			text2 = text.replace('\\', '/')
			try:
				return eval(text2)
			except:
				print(text)
				print(repr(err))
				return {}


def extract_thumbnail(entity, sql=False, inject=False):
	"""Old version from Qshot 2 - creating thumbnails broke"""
	if not sql:
		qshot.RAISE_HELL('thumbnail extract')
	if entity=='deferred_load':
		return {}
	if isinstance(entity, basestring):
		text = entity

	# Todo: thumbnail placeholder data MUST be set by the reader
	thumbnail = entity['_thumbnail2'] if THUMBNAIL_JSON else entity['_thumbnail']
	if THUMBNAIL_COMPARE:
		compare   = entity['_thumbnail'] if THUMBNAIL_JSON else entity['_thumbnail2']
	else:
		compare = None

	if thumbnail in (None,{},'deferred',''):
		##if inject:
		##	  entity['thumbnail'] = 'deferred'
		return {}

	if compare in (None,{},'deferred',''):
		compare = ''

	if THUMBNAIL_JSON:
		thumbnail = _json.loads(thumbnail)
		if compare:
			compare = _eval_old_thumbnail(compare)
	else:
		# old school eval
		thumbnail = _eval_old_thumbnail(thumbnail)
		if compare:
			compare = _json.loads(compare)

	if compare:
		print('%s\n%s' % (thumbnail['thumbnail_path'], compare['thumbnail_path']))
		assert unicode(thumbnail['thumbnail_path']) == unicode(compare['thumbnail_path'])

	if sql:
		if ',' in thumbnail.get('thumbnail_sizes', ''):
			thumbnail['thumbnail_sizes'] = map(int, thumbnail['thumbnail_sizes'].split(','))

		thumbnail['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
		                              for k,v in thumbnail.items() if k.startswith('filmstrip_'))
		thumbnail['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
		                              for k,v in thumbnail.items() if k.startswith('thumbnail_'))
	if inject:
		entity['thumbnail'] = thumbnail
	return thumbnail


def copy_source_image_th25(entity_type, projectname, entity_id, source):
	LOG.debug('')
	thumbpaths = get_thumbnail_paths(entity_type, projectname, entity_id, source)
	#LOG('%s, %s, %s' % (entity_type, id, source))
	source = Path(source)
	source_backup = Path(thumbpaths['cache'])

	source_exists = source not in ('.','') and source.exists()

	if source_exists and not source_backup.exists():
		source.copy(source_backup)
		#except:
		#	print 'FAIL', ent, source
	elif not source_exists:
		print 'MISSING', source
	return source_backup

# The following methods simply route calls on to other functions inside the
# thumbnail package. All calls go through here in order to debug the
# thumbnail code properly, since the whole thing had turned into the a
# complete mess over the years

def refresh_thumbnails(*args, **kwargs):
	import modify_thumbnail
	return modify_thumbnail.refresh_thumbnails2(*args, **kwargs)

def clear_thumbnails(entities, thumbnail=True, filmstrip=True, delete_files=True):
	args = locals().copy()
	import modify_thumbnail
	return modify_thumbnail.clear_thumbnails(**args)

def create_filmstrip2(*args, **kwargs):
	import create_filmstrip
	return create_filmstrip.create(*args, **kwargs)

def create_filmstrip2(*args, **kwargs):
	import create_filmstrip
	return create_filmstrip.create(*args, **kwargs)

def create_gallery_thumbnail(**kwargs):
	import time
	import create_thumbnail
	tm = time.time()
	result = create_thumbnail.create(**kwargs)
	print 'THUMBNAIL TOTAL: {0:.2f}'.format(time.time()-tm)
	return result

def create_asset_thumbnail(entity, source, **kwargs):
	import create_thumbnail
	kwargs.pop('entity_type',None)
	return create_thumbnail.create(entity, entity_type='Asset', source=source, **kwargs)

def create_note_thumbnail(*args, **kwargs):
	import qshot.thumbnail.entity_types as enttyp
	return enttyp.create_note_thumbnail(*args, **kwargs)

def create_from_drop(**kwargs):
	import create_thumbnail
	return create_thumbnail.create(**kwargs)

def create_workfile_thumbnail(**kwargs):
	import create_thumbnail
	return create_thumbnail.create(**kwargs)

def filmstrip_montage(*args, **kwargs):
	import create_filmstrip
	return create_filmstrip.filmstrip_montage(*args, **kwargs)

def copy_source_image(*args, **kwargs):
	import create_thumbnail
	return create_thumbnail.copy_source_image(*args, **kwargs)