from __future__ import print_function, absolute_import
import os
from qshot.api import execute_query
import json
import datetime
from qshot import Path
from qshot.thumbnail import extract_thumbnail
from qshot.qsix import unicode
from qshot.qsix import basestring

def json_serial(obj):
	if isinstance(obj, datetime.datetime):
		return obj.strftime('%Y-%m-%d%H:%M:%S.%f')
	elif isinstance(obj, Path):
		return unicode(obj).replace('\\', '/')
	#elif isinstance(obj, basestring):
	#	return obj.replace('\\', '/')
	return obj


KNOWN_KEYS = [
	'JSON',
	'created_at',
	'ext',
	'filmstrip_frames',
	'filmstrip_gapsize',
	'filmstrip_path',
	'filmstrip_sizes',
	'moved',
	'shot_id',
	'source',
	'source_in',
	'source_out',
	'step',
	'thumbnail_path',
	'thumbnail_sizes',
	'thumbnail_sourceframe',
	'time_convert',
	'version_id',

	# asset:
	'thumbnail_origin',
	'thumbnail_source_date',
	'thumbnail_source',
	'thumbnail_source_filesize',
	'thumbnail_fit',
	'thumbnail_date',
	'thumbnail_source_dimensions',
	'thumbnail_crop'
]

UNKNOWN_KEYS = {}

TABLES = [
	'activity',
	'asset',
	'assetfile',
	'candidate',
	'cutitem',
	'cutlist',
	'movie',
	'note',
	'playitem',
	'playlist',
	'project',
	'projectfile',
	'publishevent',
	'renderjob',
	'sequence',
	'shot',
	'slate',
	'smlightsetup',
	'take',
	'task',
	'user',
	'version'
]

def update_thumb2(entity_type):#, projectname):
	#entities = execute_query("SELECT id, CODE, _thumbnail FROM %s WHERE projectname='%s'"
	#						 % (entity_type, projectname))
	entities = execute_query(("SELECT id, _thumbnail FROM %s WHERE _thumbnail != ''"
							  " AND _thumbnail IS NOT NULL"
							  " AND _thumbnail NOT LIKE '%%JSON%%'")  % entity_type)
	updates = []
	restores = []

	for i, s in enumerate(entities):
		if entity_type=='Note' and s['id'] in (31953, 31954, 31955):
			continue
		# S:/pipeline/qshot_storage2/attachments/delete989898/Assetfile/21636/photoshop_2018-07-13_14.05.58/Artist_makes_Disney_characters_struggle_with_the_reality_of_our_modern_world_and_the_result_is_controversial_5a5726f40bef8_700.png
		if i % 1000 == 0:
			print('%s: %i of %i' % (entity_type, i+1, len(entities)))
		if s['_thumbnail']:
			thumbnail_text = s['_thumbnail'].replace('\\', '/')
			if 'Artist_makes_Disney_characters_struggle_with_the_reality_of_our_modern_world_and_the_result_is_controversial' in thumbnail_text:
				continue
			thumbdict_eval = extract_thumbnail(thumbnail_text)
			thumbdict_eval.pop('filmstrip', None)
			thumbdict_eval.pop('thumbnail', None)

			for k, v in thumbdict_eval.items():
				if isinstance(v, basestring) and '\\' in v:
					thumbdict_eval[k] = unicode(v).replace('\\', '/')
				if isinstance(v, basestring) and "'" in v:
					thumbdict_eval[k] = unicode(v).replace("'", "***")

			thumbdict_json = thumbdict_eval.copy()
			thumbdict_json['JSON'] = True
			for k, v in thumbdict_json.items():
				if isinstance(v, basestring) and '\\' in v:
					thumbdict_json[k] = unicode(v).replace('\\', '/')
				if isinstance(v, basestring) and "'" in v:
					thumbdict_json[k] = unicode(v).replace("'", "\'")

			thumbjson = json.dumps(thumbdict_json, default=json_serial, sort_keys=True)
			thumbjson2 = json.loads(thumbjson)

			update_stmnt = ("UPDATE %s SET _thumbnail='%s' WHERE id=%i;"
							% (entity_type, thumbjson, s['id']))
			restore_stmnt = ("UPDATE %s SET _thumbnail='%s' WHERE id=%i;"
							 % (entity_type, str(thumbdict_eval).replace("'", '"'), s['id']))
			updates.append(update_stmnt)
			restores.append(restore_stmnt)


##			update = ("UPDATE %s SET _thumbnail2='%s' WHERE id=%i;"
##					  % (entity_type, thumbjson, s['id']))
			#print(update)

			for k in thumbjson2:
				if k not in KNOWN_KEYS:
					UNKNOWN_KEYS.setdefault(entity_type, [])
					if k not in UNKNOWN_KEYS[entity_type]:
						UNKNOWN_KEYS[entity_type].append(k)
						print('Unknown key: %s %s' % (entity_type, k))

##		else:
##			statements.append("UPDATE Shot` SET _thumbnail2='' WHERE id=%i;" % s['id'])
	return updates, restores

if __name__=='__main__':
	ALL_UPDATES = []
	ALL_RESTORES = []

	for t in TABLES:
		if os.path.exists(r'c:\qvisten_pipeline\jsonthumbs\u2pdates\%s.sql' % t):
			print('Skip %s' % t)
		else:
			updates, restores = update_thumb2(t)
			ALL_UPDATES.extend(updates)
			ALL_RESTORES.extend(restores)
			print('Write %i changes on %s' % (len(updates), t))

			with open(r'c:\qvisten_pipeline\jsonthumbs\updates\%s.sql' % t, 'w') as f:
				f.write('\n'.join(updates))
			with open(r'c:\qvisten_pipeline\jsonthumbs\restores\%s.sql' % t, 'w') as f:
				f.write('\n'.join(restores))
	print('Total: %i changes' % len(ALL_UPDATES))

	with open(r'c:\qvisten_pipeline\jsonthumbs\ALL_UPDATES3.sql', 'w') as f:
		f.write('\n'.join(ALL_UPDATES))
	with open(r'c:\qvisten_pipeline\jsonthumbs\ALL_RESTORES3.sql', 'w') as f:
		f.write('\n'.join(ALL_RESTORES))

if UNKNOWN_KEYS:
	print('UNKNOWN_KEYS')
	import pprint
	pprint.pprint(UNKNOWN_KEYS)


"""
{'cutitem': [u'thumbnail_created_at',
             u't-rev',
             u'f-rev',
             u'filmstrip_framenums',
             u'filmstrip_created_at',
             u'MISSING'],
 'cutlist': [u'thumbnail_created_at',
             u't-rev',
             u'f-rev',
             u'filmstrip_framenums',
             u'filmstrip_created_at'],
 'movie': [u'MISSING',
           u'filmstrip_error',
           u'filmstrip_framenums',
           u'thumbnail_created_at',
           u't-rev',
           u'f-rev',
           u'filmstrip_created_at',
           u'self.ext',
           u'filmtrip_moved'],
 'note': [u'movie',
          u'MISSING',
          u'filmstrip_error',
          u'f-rev',
          u'filmstrip_framenums',
          u'filmstrip_created_at',
          u'self.ext',
          u'thumb_template',
          u'thumbnail_source_origin',
          u'thumbnail_source_path',
          u'thumbnail_created_at',
          u't-rev',
          u'filmtrip_moved',
          u'rv_session_path',
          u'type',
          u'data'],
 'playitem': [u'thumbnail_created_at',
              u't-rev',
              u'f-rev',
              u'filmstrip_framenums',
              u'filmstrip_created_at',
              u'MISSING'],
 'playlist': [u'thumbnail_created_at',
              u't-rev',
              u'f-rev',
              u'filmstrip_framenums',
              u'filmstrip_created_at'],
 'project': [u'thumb_template'],
 'renderjob': [u'thumbnail_created_at',
               u't-rev',
               u'f-rev',
               u'filmstrip_framenums',
               u'filmstrip_created_at',
               u'MISSING'],
 'sequence': [u'filmtrip_moved',
              u'MISSING',
              u'filmstrip_error',
              u'filmstrip_framenums',
              u'thumbnail_created_at',
              u't-rev',
              u'f-rev',
              u'filmstrip_created_at'],
 'slate': [u'thumbnail_created_at',
           u't-rev',
           u'f-rev',
           u'filmstrip_framenums',
           u'filmstrip_created_at',
           u'MISSING'],
 'take': [u'MISSING',
          u'filmstrip_error',
          u'filmstrip_framenums',
          u'thumbnail_created_at',
          u't-rev',
          u'f-rev',
          u'filmstrip_created_at'],
 'task': [u'MISSING',
          u'filmstrip_error',
          u'filmstrip_framenums',
          u'f-rev',
          u'filmstrip_created_at',
          u'self.ext',
          u'movie',
          u'thumb_template',
          u'thumbnail_source_origin',
          u'thumbnail_source_path',
          u'thumbnail_created_at',
          u't-rev',
          u'filmtrip_moved']}
		  """