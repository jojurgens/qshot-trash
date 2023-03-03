from __future__ import print_function, absolute_import
from qshot.qsix import basestring, map2
import sys
import datetime
try:
	# ujson is a lot faster than standard json. msgpack is even faster when it
	# comes to deserializing, but it's not completely reliable
	import ujson as _json
except:
	import json as _json

import qshot
from qshot import Path
from qshot import constants as c
from qshot import loggers
import qshot.lib.helpers as h
import qshot.config as CONFIG

from .config_thumbnail import *
from .paths import get_thumbnail_paths, get_entity_thumbnail_path

LOG = loggers.getLogger(__name__)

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

def _eval_old_thumbnail(text):
	if text in ('None',''):
		return {}
	if text.startswith('{') and text.endswith('}'):
		if sys.version_info.major==3:
			# Stored text may contain long
			text = text.replace('L,', ',').replace('L,', ',').replace('L}', '}')
		try:
			thumb = eval(text)
			for k, v in thumb.items():
				if isinstance(v, Path):
					thumb[k] = str(v.normpath())
			return thumb
		except ValueError:
			text2 = text.replace('\\', '/')
			try:
				return eval(text2)
			except:
				print(text)
				print(repr(err))
				return {}



def extract_thumbnail(entity, sql=False, inject=False, minimal=False): # thumb-json-2021
	"""Old version from Qshot 2 - creating thumbnails broke"""
	if entity is None:
		return None
	if entity=='deferred_load':
		return {}
	if isinstance(entity, basestring):
		thumbnail = entity
	else:
		thumbnail = entity.get(c.THUMBNAIL, {})

	if thumbnail in (None, {}, 'deferred', ''):
		##if inject:
		##	  entity['thumbnail'] = 'deferred'
		return {}

	if 'JSON' in thumbnail:
		thumbnail = _json.loads(thumbnail)
	else:
		# old school eval - deprecating this
		thumbnail = _eval_old_thumbnail(thumbnail)

	#if thumbnail.get('thumbnail_path'):
	#	tpath = thumbnail['thumbnail_path'].replace('\\', '/').replace('S:/pipeline', '//qfile02/pipeline/pipeline')
	#	thumbnail['thumbnail_path'] = tpath

	if minimal:
		qshot.RAISE_HELL('thumbnail minimal')
		for k in ('t-rev', 'ext', 'filmstrip_framenums', 'source', 'source_in',
		          'filmstrip_gapsize', 'thumbnail_sourceframe', 'filmstrip_created_at',
		          'source_out', 'filmstrip_frames', 'filmstrip_sizes', 'thumbnail_created_at',
		          'f-rev', 'MISSING'):
			thumbnail.pop(k, None)
		if 'filmstrip_path' in thumbnail:
			thumbnail['filmstrip_path'] = thumbnail['filmstrip_path'] % 320
		if any([k not in ('thumbnail_path', 'filmstrip_path', 'thumbnail_sizes') for k in thumbnail]):
			qshot.RAISE_HELL('Unknown thumbnail key: %s' % ', '.join(thumbnail.keys()))

	if sql:
		if ',' in thumbnail.get('thumbnail_sizes', ''):
			thumbnail['thumbnail_sizes'] = map2(int, thumbnail['thumbnail_sizes'].split(','))

		thumbnail['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
		                              for k,v in thumbnail.items() if k.startswith('filmstrip_'))
		thumbnail['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
		                              for k,v in thumbnail.items() if k.startswith('thumbnail_'))
	if inject:
		from qshot import api
		if isinstance(entity, qshot.api.Entity):
			entity.__dict__['thumbnail'] = thumbnail
		else:
			entity['thumbnail'] = thumbnail
	return thumbnail


def copy_attachment_to_storage(entity_type, projectname, entity_id, source):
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
		print('MISSING ' + source)
	return source_backup

# The following methods simply route calls on to other functions inside the
# thumbnail package. All calls go through here in order to debug the
# thumbnail code properly, since the whole thing had turned into the a
# complete mess over the years

def refresh_thumbnails(*args, **kwargs):
	from qshot.thumbnail import modify_thumbnail
	return modify_thumbnail.refresh_thumbnails2(*args, **kwargs)

def clear_thumbnails(entities, thumbnail=True, filmstrip=True, delete_files=True):
	args = locals().copy()
	from qshot.thumbnail import modify_thumbnail
	return modify_thumbnail.clear_thumbnails(**args)

def create_filmstrip2(*args, **kwargs):
	from qshot.thumbnail import create_filmstrip
	return create_filmstrip.create(*args, **kwargs)

def create_filmstrip2(*args, **kwargs):
	from qshot.thumbnail import create_filmstrip
	return create_filmstrip.create(*args, **kwargs)

def create_gallery_thumbnail(**kwargs):
	import time
	from qshot.thumbnail import create_thumbnail
	tm = time.time()
	result = create_thumbnail.create(**kwargs)
	print('THUMBNAIL TOTAL: {0:.2f}'.format(time.time()-tm))
	return result

def create_asset_thumbnail(entity, source, **kwargs):
	from qshot.thumbnail import create_thumbnail
	kwargs.pop('entity_type',None)
	return create_thumbnail.create(entity, entity_type='Asset', source=source, **kwargs)

def create_note_thumbnail(*args, **kwargs):
	from qshot.thumbnail import entity_types as enttyp
	return enttyp.create_note_thumbnail(*args, **kwargs)

def create_from_drop(**kwargs):
	from qshot.thumbnail import create_thumbnail
	return create_thumbnail.create(**kwargs)

def create_workfile_thumbnail(**kwargs):
	from qshot.thumbnail import create_thumbnail
	return create_thumbnail.create(**kwargs)

def filmstrip_montage(*args, **kwargs):
	from qshot.thumbnail import create_filmstrip
	return create_filmstrip.filmstrip_montage(*args, **kwargs)

def copy_source_image(*args, **kwargs):
	from qshot.thumbnail import create_thumbnail
	return create_thumbnail.copy_source_image(*args, **kwargs)