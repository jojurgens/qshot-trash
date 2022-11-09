from __future__ import print_function
import os, sys, datetime, time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path
from qshot.sql.helpers import execute
import qshot.sql.model as m
#import ujson
import datetime
from qshot import Path
import qshot.sql.events as ev
ev.NO_EVENTS2 = True
import ast

FUCKED = []
def check_fuck(entity_type, main_projects=False):
	print('check_fuck %s %s' % (entity_type, main_projects), end=' ')
	if entity_type in ('Project','User'):
		entities = execute(("SELECT id, _thumbnail, retired FROM %s"
			               " WHERE _thumbnail IS NOT NULL AND retired=0") % entity_type)
	elif main_projects:
		entities = execute(("SELECT id, _thumbnail, retired FROM %s"
			               " WHERE _thumbnail IS NOT NULL AND retired=0"
		                   " AND projectname NOT IN ('solan2','solan1','hakkebakke','pelle2','odd','solan2_animatic2','solan2_animatic35','kongsberg_ics','knerten_03','rulletrappen')") % entity_type)
	else:
		entities = execute(("SELECT id, _thumbnail, retired FROM %s"
			               " WHERE _thumbnail IS NOT NULL AND retired=0"
		                   " AND projectname IN ('solan2','solan1','hakkebakke','pelle2','odd','solan2_animatic2','solan2_animatic35','kongsberg_ics','knerten_03','rulletrappen')") % entity_type)
	fuckers = []
	print(' - %s entities' % len(entities))

	for ent in entities:
		text = ent['_thumbnail']
		if text in ('','{}','None'):
			fuckers.append(ent)
			continue
##		try:
		if not text.startswith('{') \
	       or not text.endswith('}') :
			raise OSError(text)
		data = eval(text)
		assert 'thumbnail_path' in data or 'filmstrip_path' in data
##		except Exception as err:
##			print err
##			fuckers.append(ent)
##	if fuckers:
##		for f in fuckers:
##			table = m.TABLES[entity_type.capitalize()]
##			ent = table.find_one(table.id==f['id'])
##			ent._thumbnail = None
##		table.commit()
##		print ','.join([str(e['id']) for e in fuckers])

if __name__=='__main__':
	tm = time.time()
	for typ in ['Asset', 'Assetfile', 'Movie', 'Note', 'Playlist', 'Project', 'Sequence', 'Shot', 'Take', 'Task', 'User', 'Version', 'activity']:
		if typ not in ('asdasdd',):
			check_fuck(typ, main_projects=len(sys.argv)>1)
	print('Ran in %s seconds' % round(time.time()-tm, 3))

##	for typ in m._HAS_THUMBNAIL:
##		print """
##UPDATE %s SET _thumbnail=NULL WHERE _thumbnail='';
##UPDATE %s SET _thumbnail=NULL WHERE _thumbnail='None';
##UPDATE %s SET _thumbnail=NULL WHERE _thumbnail='{}';
##UPDATE %s SET _thumbnail2=NULL WHERE _thumbnail2='';
##UPDATE %s SET _thumbnail2=NULL WHERE _thumbnail2='None';
##UPDATE %s SET _thumbnail2=NULL WHERE _thumbnail2='{}';
##""" % (typ,typ,typ,typ,typ,typ)