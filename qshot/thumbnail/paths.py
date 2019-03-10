__all__ = ['get_thumbnail_paths', 'get_entity_thumbnail_path']
import datetime
import qshot
import qshot.lib.helpers as h
from qshot import Path

def get_thumbnail_paths(entity_type, projectname, id,
                        source='', filename='', annotated=False):
	import qshot.sql.model as m
	assert entity_type in m.TABLES.keys()
	assert isinstance(id, (int,long))

	storage = qshot.storage(projectname)
	thumbdir = storage / 'thumbnails/{entity_type}/{id}/'.format(**locals())

	if entity_type in ('Note', 'Assetfile'):
		if not source:
			raise Exception('Need source argument when entity_type is Note or Assetfile')
		thumbname = Path(source).stem
		thumbname = h.str_safe(thumbname) + '_%i.{0}'
	elif filename:
		thumbname = h.str_safe(filename) + '_%i.{0}'
	else:
		thumbname = 'thumbnail_%i.{0}'

	data = {
	    'root': storage / 'thumbnails',
	    'base': ('{projectname}/{entity_type}/{id}/{thumbname}'\
	             .format(projectname=projectname,
	                     entity_type=entity_type,
	                     thumbname=thumbname,
	                     id=id))
	}
	if source:
		data['cache'] = _thumbnail_source_backup_path(entity_type, projectname, id, source, annotated)
	else:
		data['cache'] = None
	data['path'] = data['root'] + '/' + data['base']

	if qshot.database_config.test_db:
		data['path'] = data['path'].replace('/qshot_storage2/',
		                                    '/qshot_storage2/test/')
	return data

def _thumbnail_source_backup_path(entity_type, projectname, entity_id, source, annotated=False):
	import qshot.sql.model as m # lazy import
	if entity_type=='Version':
		return None
	assert entity_type in m.TABLES.keys()
	assert isinstance(entity_id, (int,long))
	assert isinstance(source, basestring)
	storage = qshot.storage(projectname)

	if entity_type in (qshot.constants.GALLERY, 'Note'):
		if annotated:
			source = Path(source)
			base, ext = source.splitext()
			source_backup = base + '_annotated' + ext
		else:
			source_backup = Path(storage + '/attachments',
				                 projectname, entity_type, entity_id,
			                     h.str_safe(Path(source).name))
	elif entity_type != 'Version':
		source_backup = Path(storage + '/thumbnail_source',
		                     projectname, entity_type, entity_id,
		                     h.str_safe(Path(source).name))
	else:
		source_backup
	return source_backup

def get_entity_thumbnail_path(entity, size=320, inject=False,
                         transparent_if_missing=True, return_qpath=False):
	from qshot.thumbnail import extract_thumbnail
	entdict = entity if isinstance(entity, dict) else entity.__dict__
	if 'version_latest' in entdict:
		thumbnail = extract_thumbnail(entdict['version_latest'], inject=inject)
	else:
		thumbnail = extract_thumbnail(entdict, inject=inject)
	if thumbnail:
		if '%' in thumbnail['thumbnail_path']:
			result = thumbnail['thumbnail_path'] % size
		else:
			result = thumbnail['thumbnail_path']

	if not result and transparent_if_missing:
		result = "C:/qvisten_pipeline/qshot/icons/gui/transparent.png"

	if result and return_qpath:
		return Path(result)
	return result
