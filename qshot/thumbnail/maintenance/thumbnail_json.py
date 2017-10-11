import datetime
from qshot import Path
from qshot.sql.helpers import execute
import ujson
import qshot.sql.events as ev
ev.NO_EVENTS2 = True

def sync_thumbnail_columns(entity_type):
	entities = execute(("SELECT id, _thumbnail, retired FROM %s"
	                   " WHERE _thumbnail IS NOT NULL AND _thumbnail!=''") % entity_type)
	updates = {}
	for ent in entities:
		if ent['_thumbnail'] == '':
			updates[ent['id']] = None
			continue

		try:
			thumbdata = eval(ent['_thumbnail'])
		except:
			if not ent['retired']:
				# the following assetfiles have fucked thumbnail: 14135 14143 14147 14151 14295 14299 14310 14312 14313 14315 14317 14328 14330
				# tried to add rame nums for waaaay too long movies
				#print ent['id'],
				continue
		updates[ent['id']] = ent['_thumbnail']

	print 'Update %i entities' % len(entities)

	from qshot.sql.model import TABLES
	table = TABLES[entity_type]
	records = table.query_include_retired().filter(table.id.in_(updates.keys()))
	records = dict((x.id, x) for x in records)
	for id, text in updates.items():
		record = records[id]
		record._thumbnail = text
	table.commit()
	print 'done'

if __name__=='__main__':
	sync_thumbnail_columns('Version')