if __name__=='__main__':
	import os, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup, x)


import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.lib.helpers as h
import qshot.config as CONFIG

import qshot.thumbnail.modify_thumbnail as _modify_thumbnail
import qshot.thumbnail.create_filmstrip as _create_filmstrip
import qshot.thumbnail.create_thumbnail as _create_thumbnail

import qshot.loggers as _loggers
LOG = _loggers.register_logger('qshot.shame')


def thumbnail_path_2015(entity_type, projectname, id,
                        source='', filename='', annotated=False):
	LOG.nag('')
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
	                     id=id)),
	    #'ext':  ext,
	    #'sizes': sizes,
	    #'cache': thumbnail_source_backup(entity_type, projectname, id, source, annotated)
	}
	if source:
		data['cache'] = thumbnail_source_backup(entity_type, projectname, id, source, annotated)
	else:
		data['cache'] = None
	data['path'] = data['root'] + '/' + data['base']

	if qshot.database_config.test_db:
		data['path'] = data['path'].replace('/qshot_storage2/',
		                                    '/qshot_storage2/test/')
	return data

def thumbnail_source_backup(entity_type, projectname, entity_id, source, annotated=False):
	LOG.debug('')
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

def copy_source_image_th25(entity_type, projectname, entity_id, source):
	LOG.debug('')
	thumbpaths = thumbnail_path_2015(entity_type, projectname, entity_id, source)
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
# complete mess awful mess

def refresh_thumbnails(*args, **kwargs):
	return _modify_thumbnail.refresh_thumbnails2(*args, **kwargs)

def clear_thumbnails(*args, **kwargs):
	# FilmStrip delegate fails when thumbnail is missing but filmstrip exists
	# Deal with later
	return [_modify_thumbnail.clear_thumbnails(*args, **kwargs),
	        _modify_thumbnail.clear_filmstrips(*args, **kwargs)]

def clear_filmstrips(*args, **kwargs):
	return _modify_thumbnail.clear_filmstrips(*args, **kwargs)

def create_filmstrip(*args, **kwargs):
	return _create_filmstrip.create(*args, **kwargs)

def create_gallery_thumbnail(**kwargs):
	import time
	tm = time.time()
	result = _create_thumbnail.create(**kwargs)
	print 'THUMBNAIL TOTAL: {0:.2f}'.format(time.time()-tm)
	return result

def create_asset_thumbnail(entity, source, **kwargs):
	kwargs.pop('entity_type',None)
	return _create_thumbnail.create(entity, entity_type='Asset', source=source, **kwargs)

def create_note_thumbnail(*args, **kwargs):
	import qshot.thumbnail.entity_types as enttyp
	return enttyp.create_note_thumbnail(*args, **kwargs)

def create_from_drop(**kwargs):
	return _create_thumbnail.create(**kwargs)

def create_workfile_thumbnail(**kwargs):
	return _create_thumbnail.create(**kwargs)

def filmstrip_montage(*args, **kwargs):
	return _create_filmstrip.filmstrip_montage(*args, **kwargs)

def copy_source_image(*args, **kwargs):
	return _create_thumbnail.copy_source_image(*args, **kwargs)

##def _attach_thumbnail_to_shit(entity, path):
##	# Fuck this, we only gonna accept {entity_type,id}; entity; record; context
##	#import qshot.api as api
##	#entity = api.resolve(entity)
##	return _create_thumbnail.create(entity, source=path)


if __name__=='__main__':
	#import qshot.api as api
	#prf = api.find_one('ProjectFile', id=1)
	#api.resolve('ProjectFile', {'entity_type': 'ProjectFile', 'id': 1})
	_create_thumbnail.create({'entity_type': 'ProjectFile', 'id': 1},
	                         source=r"C:\Users\joju\Documents\ShareX\Screenshots\2016-03\maya_2016-03-03_14-37-00.png")



##def create_thumbnail(*args, **kwargs):
##	what = kwargs.pop('what')
##	if what == 'note_dropped_attachment':
##		import qshot.thumbnail.entity_types as th25_entity_types
##		return th25_entity_types.save_note_thumbnail_th25(*args, **kwargs)
##
##	elif what == 'note_annotated_attachment':
##		import qshot.thumbnail.entity_types as th25_entity_types
##		return th25_entity_types.save_note_thumbnail_th25(*args, **kwargs)
##
##	elif what in ('gallery_create', 'CreateAsset',
##	              'EntityPage__on_received_drop'):
##		return _create_thumbnail.create(*args, **kwargs)
##	else:
##		raise Exception('fuck faen')