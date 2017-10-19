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
		print '%s/%s: update %i entities' % (entity_type, projectname, len(entities))
	else:
		entities = execute(("SELECT id, _thumbnail, retired FROM %s"
		                    " WHERE _thumbnail IS NOT NULL AND _thumbnail!='' %s") % (entity_type,thumb_2_null))
		print '%s: update %i entities' % (entity_type, len(entities))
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
	records = table.query_include_retired().filter(table.id.in_(updates.keys()))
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
	print 'GO FUCK YOURSELF'##""" % (typ,typ,typ)