from __future__ import print_function, absolute_import
from qshot.qsix import long
from qshot.qsix import basestring
__all__ = ['get_thumbnail_paths', 'get_entity_thumbnail_path']
import datetime
import qshot
import qshot.lib.helpers as h
from qshot import Path

def get_thumbnail_paths(entity_type, projectname, id,
                        source='', filename='', annotated=False):
	import qshot.sql.model as m

	assert entity_type in m.TABLES.keys()
	assert projectname not in m.TABLES.keys()
	assert isinstance(id, (int,long))

	if entity_type in ('Note', 'Assetfile'):
		if not source:
			raise Exception('Need source argument when entity_type is Note or Assetfile')
		thumbname = Path(source).stem
		thumbname = h.str_safe(thumbname) + '_%i.{0}'
	elif filename:
		thumbname = h.str_safe(filename) + '_%i.{0}'
	else:
		thumbname = 'thumbnail_%i.{0}'

	data = {'root': qshot.environment.storage(projectname) / 'thumbnails'}
	if entity_type in ('PublishEvent', 'Version'):
		# This had to be changed because some folders grew to 50 000 subfolders.
		# We really don't want to touch this code in too many places, so we're
		# only fixing this here. Hopefully, other entity types won't have tens
		# of thousands of thumbnail folders per project
		id_folder = int(round(id, -3))
		data['base'] = ('{projectname}/{entity_type}/{id_folder}/{id}/{thumbname}'
		                .format(**locals()))
	else:
		data['base'] = ('{projectname}/{entity_type}/{id}/{thumbname}'
		                .format(**locals()))

		assert data['base'] == ('{projectname}/{entity_type}/{id}/{thumbname}'\
		                        .format(projectname=projectname,
		                                entity_type=entity_type,
		                                thumbname=thumbname,
		                                id=id))

	if source:
		data['cache'] = _thumbnail_source_backup_path(entity_type, projectname, id, source, annotated)
	else:
		data['cache'] = None
	data['path'] = data['root'] + '/' + data['base']

	if qshot.database_config().test_db:
		data['path'] = data['path'].replace('/qshot_storage2/',
		                                    '/qshot_storage2/test/')
	return data

def _thumbnail_source_backup_path(entity_type, projectname, entity_id, source, annotated=False):
	import qshot.sql.model as m # lazy import
	if entity_type=='Version':
		return None
	assert entity_type in m.TABLES.keys()
	assert projectname not in m.TABLES.keys()
	assert isinstance(entity_id, (int,long))
	assert isinstance(source, basestring)
	storage = qshot.environment.storage(projectname)

	if entity_type in ('Note', 'Assetfile'):
		if annotated:
			source = Path(source)
			base, ext = source.splitext()
			source_backup = base + '_annotated' + ext
		else:
			source_backup = Path(storage + '/attachments',
			                     projectname, entity_type, entity_id,
			                     h.str_safe(Path(source).name))

	elif entity_type=='PublishEvent':
		# March 2019: This had to be changed because the PublishEvent folder
		# grew to 55 000 subfolders. We really don't want to touch this code
		# in too many places, so we're only fixing this here. We'll do it properly
		# soon(er or later) - and also implement subfolders for other entity types
		# 14 000 version folders seem to work okay though
		id_folder = int(round(entity_id, -3))
		source_backup = Path(storage + '/thumbnail_source',
		                     projectname, entity_type, id_folder, entity_id,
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

	if isinstance(thumbnail, dict):
		if thumbnail.get('thumbnail_path'):
			if '%' in thumbnail['thumbnail_path']:
				result = thumbnail['thumbnail_path'] % size
			else:
				result = thumbnail['thumbnail_path']
		else:
			result = "C:/qvisten_pipeline/qshot/icons/gui/transparent.png"

	if (not thumbnail or not result) and transparent_if_missing:
		result = "C:/qvisten_pipeline/qshot/icons/gui/transparent.png"

	if result and return_qpath:
		return Path(result)
	return result



if __name__=='__main__':
	pths = thumbnail_path_2015('PublishEvent', '_TESTSHIT', 87011,
	                           source='c:/baja', filename='', annotated=False)
	from pprint import pprint
	pprint(pths)