from __future__ import print_function
import datetime
from qshot import Path
from qshot.sql.helpers import execute
import qshot.sql.model as m
#import ujson
import datetime
from qshot import Path
import qshot.sql.events as ev
ev.NO_EVENTS2 = True
import ast




def sync_thumbnail_columns(entity_type, projectname=''):
	thumb_2_null = 'AND _thumbnail2 IS NULL'
	thumb_2_null = ''
	if projectname:
		entities = execute(("SELECT id, _thumbnail, retired FROM %s"
			               " WHERE _thumbnail IS NOT NULL AND _thumbnail!=''"
		                   " AND projectname='%s' %s") % (entity_type, projectname, thumb_2_null))
		print('%s/%s: update %i entities' % (entity_type, projectname, len(entities)))
	else:
		entities = execute(("SELECT id, _thumbnail, retired FROM %s"
		                    " WHERE _thumbnail IS NOT NULL AND _thumbnail!='' %s") % (entity_type,thumb_2_null))
		print('%s: update %i entities' % (entity_type, len(entities)))
	updates = {}
	for ent in entities:
		if ent['_thumbnail'] in ('',None,'None','{}'):
			updates[ent['id']] = None
		else:
			text = ent['_thumbnail']
			thumbdata = eval(text)
			updates[ent['id']] = ent['_thumbnail']


	from qshot.sql.model import TABLES
	table = TABLES[entity_type.capitalize()]
	records = table.query_include_retired().filter(table.id.in_(list(updates.keys())))
	records = dict((x.id, x) for x in records)
	for id, text in updates.items():
		record = records[id]
		record._thumbnail = text
	table.commit()


if __name__=='__main__':
	for typ in m._HAS_THUMBNAIL:
		if typ in ('Project','User'):
			continue
		for prj in ('kutoppen','solan3','elias','knutsen','solan2','solan1','hakkebakke','pelle2'):
			sync_thumbnail_columns(typ, prj)
	for typ in m._HAS_THUMBNAIL:
		sync_thumbnail_columns(typ)
	print('GO FUCK YOURSELF')##""" % (typ,typ,typ)


"""
import datetime
from qshot import Path
from qshot.sql.helpers import execute

keys = [
    'MISSING',
    'created_at',
    'ext',
    'f-rev',
    'filmstrip',
    'filmstrip_created_at',
    'filmstrip_error',
    'filmstrip_framenums',
    'filmstrip_frames',
    'filmstrip_gapsize',
    'filmstrip_path',
    'filmstrip_sizes',
    'filmtrip_moved',
    'moved',
    'movie',
    'shot_id',
    'source',
    'source_in',
    'source_out',
    'step',
    't-rev',
    'thumbnail',
    'thumbnail_created_at',
    'thumbnail_date',
    'thumbnail_fit',
    'thumbnail_origin',
    'thumbnail_path',
    'thumbnail_sizes',
    'thumbnail_source',
    'thumbnail_source_date',
    'thumbnail_source_dimensions',
    'thumbnail_source_filesize',
    'thumbnail_sourceframe',
    'time_convert',
    'version_id']
keys = dict((k,[0,0]) for k in keys)
keys['_unknown'] = {}


from qshot.sql.model import Thumbnail
import qshot.sql.events as ev
ev.NO_EVENTS2 = True


def get_columns():
	##for s in shots:
	##	try:
	##		thumbnail = eval(s['_thumbnail'])
	##	except:
	##		#print s['id'], s['_thumbnail']
	##		continue
	##	if thumbnail.get('thumbnail_source_filesize'):
	##		print thumbnail.get('thumbnail_source_filesize')
	##	for k in thumbnail.keys():
	##		if k not in keys:
	##			keys['_unknown'].setdefault(k, 0)
	##			keys['_unknown'][k] += 1
	##		elif thumbnail[k] not in ('',None):
	##			keys[k][0] += 1
	##			txt = str(thumbnail[k])
	##			if len(txt) > keys[k][1]:
	##				keys[k][1] = len(txt)
	pass

def sync_versions():
	versions = execute('SELECT code, projectname, project_id, id, shot_id, _thumbnail, retired'
	                   ' FROM Version WHERE _thumbnail IS NOT NULL ORDER BY CODE LIMIT 10')

	for ent in versions:
		try:
			thumbdata = eval(ent['_thumbnail'])
		except:
			print ent['id'], ent['_thumbnail']

		thumb = Thumbnail(code='Version/%s/%s' % (ent['projectname'],ent['code']),
			              version_id=ent['id'],
			              retired=ent['retired'],
			              parent_project_id = ent['project_id'],
			              entity_type = 'Version')

		for k, v in thumbdata.items():
			extra_data = {}
			if k.startswith('thumbnail_'):
				k = k.replace('thumbnail_','t_')
			if k.startswith('filmstrip_'):
				k = k.replace('filmstrip_','t_')

			if hasattr(thumb, k) \
			   and not k.endswith('_id'):
				if isinstance(v, (list,tuple)):
					v = ','.join(map(str, v))
				elif isinstance(v, dict):
					v = str(v)
				elif v and not isinstance(v, (PY3.string, datetime.date, datetime.date,
				                              int, PY3.long_, float)):
					raise TypeError(k)
				setattr(thumb, k, v)
			elif v not in (0,None,''):
				extra_data[k] = v
		if extra_data:
			print extra_data
			thumb.data = extra_data

		thumb.add_to_session()
		thumb.commit()

##from qshot.sql.model import Assetfile
##files = Assetfile.find(Assetfile.name==None)
##
##for f in files:
##	print f.name,
##	f.name = Path(f.code).stem
##	print f.name
##Assetfile.commit()


def sync_gallery():
	versions = execute('SELECT code, projectname, project_id, id, _thumbnail, retired'
	                   ' FROM Assetfile WHERE _thumbnail IS NOT NULL ORDER BY id DESC LIMIT 1000')

	for ent in versions:
		try:
			thumbdata = eval(ent['_thumbnail'])
		except:
			print ent['id'], ent['_thumbnail']

		thumb = Thumbnail(code='Version/%s/%s' % (ent['projectname'],ent['code']),
			              version_id=ent['id'],
			              retired=ent['retired'],
			              parent_project_id = ent['project_id'],
			              entity_type = 'Version')

		for k, v in thumbdata.items():
			extra_data = {}
			if k.startswith('thumbnail_'):
				k = k.replace('thumbnail_','t_')
			if k.startswith('filmstrip_'):
				k = k.replace('filmstrip_','t_')

			if hasattr(thumb, k) \
			   and not k.endswith('_id'):
				if isinstance(v, (list,tuple)):
					v = ','.join(map(str, v))
				elif isinstance(v, dict):
					v = str(v)
				elif v and not isinstance(v, (PY3.string, datetime.date, datetime.date,
				                              int, PY3.long_, float)):
					raise TypeError(k)
				setattr(thumb, k, v)
			elif v not in (0,None,''):
				extra_data[k] = v
		if extra_data:
			print extra_data
			thumb.data = extra_data

		thumb.add_to_session()
		thumb.commit()

if __name__=='__main__':
	sync_gallery()

# def sync_versions():
# ugly bugly trash version:
####shot_ids = [x['id'] for x in execute('SELECT id FROM Shot')]
####seq_ids = [x['id'] for x in execute('SELECT id FROM Shot')]
##versions = execute('SELECT code, projectname, project_id, id, shot_id, _thumbnail, retired FROM Version WHERE _thumbnail IS NOT NULL ORDER BY CODE')
##
##for ent in versions:
##	try:
##		thumbdata = eval(ent['_thumbnail'])
##	except:
##		print ent['id'], ent['_thumbnail']
####	if not ent['retired']:
####		if thumbdata.get('shot_id'):
####			if thumbdata['shot_id'] in shot_ids:
####				#print 'shot_id 1', thumbdata['shot_id']
####				if thumbdata['shot_id'] == ent['shot_id']:
####					#print 'shot_id 2', thumbdata['shot_id'], ent['shot_id'], ent['retired']
####					thumb.shot_id = thumbdata['shot_id']
####		# thumb.version_id seems broken
####		#if thumbdata.get('version_id'):
####			if thumbdata['version_id'] != ent['id']:
####				print 'version_id', thumbdata['version_id'], ent['id']
####versions
##	thumb = Thumbnail(code='Version/%s/%s' % (ent['projectname'],ent['code']),
##	                  version_id=ent['id'],
##	                  retired=ent['retired'],
##	                  parent_project_id = ent['project_id'],
##	                  entity_type = 'Version')
##
##	for k, v in thumbdata.items():
##		extra_data = {}
##		if k.startswith('thumbnail_'):
##			k = k.replace('thumbnail_','t_')
##		if k.startswith('filmstrip_'):
##			k = k.replace('filmstrip_','t_')
##
##		if hasattr(thumb, k) \
##		   and not k.endswith('_id'):
##			if isinstance(v, (list,tuple)):
##				v = ','.join(map(str, v))
##			elif isinstance(v, dict):
##				v = str(v)
##			elif v and not isinstance(v, (PY3.string, datetime.date, datetime.date, int, PY3.long_, float)):
##				raise TypeError(k)
##			setattr(thumb, k, v)
##		elif v not in (0,None,''):
##			extra_data[k] = v
##	if extra_data:
##		print extra_data
##		thumb.data = extra_data
##
##	thumb.add_to_session()
##	thumb.commit()
####for s in shots:
####	try:
####		thumbnail = eval(s['_thumbnail'])
####	except:
####		#print s['id'], s['_thumbnail']
####		continue
####	if thumbnail.get('thumbnail_source_filesize'):
####		print thumbnail.get('thumbnail_source_filesize')
####	for k in thumbnail.keys():
####		if k not in keys:
####			keys['_unknown'].setdefault(k, 0)
####			keys['_unknown'][k] += 1
####		elif thumbnail[k] not in ('',None):
####			keys[k][0] += 1
####			txt = str(thumbnail[k])
####			if len(txt) > keys[k][1]:
####				keys[k][1] = len(txt)
"""