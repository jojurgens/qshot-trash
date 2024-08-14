from __future__ import print_function, absolute_import
from qshot.qsix import basestring, map2

# ujson is a lot faster than standard json. msgpack is even faster when it
# comes to deserializing, but it's not completely reliable
##import ujson as _json
import json as _json
import datetime # type: ignore
import qshot
import qshot.api
from qshot import Path
from qshot import loggers
from .config_thumbnail import *
from .paths import get_thumbnail_paths

LOG = loggers.getLogger(__name__)

# This is used while debugging batch convert jobs
_ERRORS = {
    'filmstrip source missing': [],
    'thumbnail source missing': [],
    'ImageMagickError': []
}
ERROR_HANDLING = 'ignore' # 'report', 'strict, 'ignore'


def extract_thumbnail(entity, sql=False, inject=False, minimal=False): # thumb-json-2021
	"""
	Extracts thumbnail information from an entity or a json string.
	:param entity: A json string, thumbnail dict or an entity to extract thumbnail information from.
	:param sql: Silly argument name. Splits thumbnail_sizes and filmstrip_sizes into lists of ints,
	            and adds separate `thumbnail` and `filmstrip` dicts to the reyturne thumbnail data.
	:param inject: Set the thumbnail dict as an attribute on the entity.
	:param minimal: Only return the thumbnail_path and filmstrip_path.
	"""
	if entity is None:
		return None
	if entity=='deferred_load':
		return {}

	if isinstance(entity, basestring):
		thumbnail_str = entity # type: str
	elif isinstance(entity, dict):
		thumbnail_str = entity.get('_thumbnail', '') # type: str
	else:
		try:
			thumbnail_str = entity._thumbnail # type: str # type: ignore
		except:
			thumbnail_str = ''

	if thumbnail_str in (None, {}, 'deferred', ''):
		return {}
	try:
		thumbnail = _json.loads(thumbnail_str) # type: dict
	except:
		# Once more, with feeling. Setting `strict=False` is a bad idea, but whatevva
		try:
			thumbnail = _json.loads(thumbnail_str, strict=False) # type: dict
		except Exception as err:
			print('Thumbnail decode error: %s - %s' % (err, thumbnail_str))
			thumbnail = {}

	if minimal:
		minithumb = {}
		for k in ('thumbnail_path', 'filmtrip_path'):
			if thumbnail.get(k):
				minithumb[k] = thumbnail[k]

		if '%' in minithumb.get('thumbnail_path', ''):
			if minithumb.get('thumbnail_sizes')==[[320, 320]]:
				minithumb['thumbnail_path'] = minithumb['thumbnail_path'] % 320
			else:
				minithumb['thumbnail_path'] = minithumb['thumbnail_path'] % 320

		if '%' in minithumb.get('filmstrip_path', ''):
			minithumb['filmstrip_path'] = minithumb['filmstrip_path'] % 320
		thumbnail = minithumb

	if sql:
		# Split thumbnail_sizes and filmstrip_sizes into lists of ints
		if ',' in thumbnail.get('thumbnail_sizes', ''):
			thumbnail['thumbnail_sizes'] = map2(int, thumbnail['thumbnail_sizes'].split(','))

		filmstrip_dict = {}
		thumbnail_dict  = {}
		for k, v in thumbnail.items():
			if k.startswith('filmstrip_'):
				filmstrip_dict[k.replace('filmstrip_','')] = v
			elif k.startswith('thumbnail_'):
				thumbnail_dict[k.replace('thumbnail_','')] = v
		thumbnail['filmstrip'] = filmstrip_dict
		thumbnail['thumbnail'] = thumbnail_dict

	if inject:
		from qshot.api import Entity
		if isinstance(entity, Entity):
			entity.__dict__['thumbnail'] = thumbnail
		else:
			entity['thumbnail'] = thumbnail
	return thumbnail


def copy_attachment_to_storage(entity_type, projectname, entity_id, source):
	"""
	Copies an attachment to the qshot storage folder, and returns the new path.
	"""
	LOG.debug('')
	thumbpaths = get_thumbnail_paths(entity_type, projectname, entity_id, source)
	#LOG('%s, %s, %s' % (entity_type, id, source))
	source = Path(source)
	source_backup = Path(thumbpaths['cache'])

	source_exists = source not in ('.','') and source.exists()

	if source_exists and not source_backup.exists():
		source.copy(source_backup)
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