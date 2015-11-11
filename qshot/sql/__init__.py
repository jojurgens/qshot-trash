import os, sys
TABLES_JOIN = {} # filled by qshot.sql.helpers.setup_many_to_many()
TABLES = {} # filled by qshot.sql.model

if 'Maya2014' in sys.executable:
	# temp hack
	if os.path.exists(r'C:\Users\joju\SkyDrive\python\site-packages-py27-64'):
		sys.path.insert(0, r'C:\Users\joju\SkyDrive\python\site-packages-py27-64')
	else:
		sys.path.insert(0, r'S:\pipeline\external\python\site-packages-py27-64')
elif 'nuke' in sys.executable.lower():
	sys.path.insert(0, r'C:\qvisten_pipeline\programfiles\rv\qvisten')
else:
	import qshot
	if 'external/sqlalchemy' not in sys.path[0]:
		if os.name=='nt':
			sys.path.insert(0, (qshot.ROOT_EXTERNAL+'/external/sqlalchemy').replace('/','\\'))
		else:
			sys.path.insert(0, (qshot.ROOT_EXTERNAL+'/external/sqlalchemy'))

# Make sure that *our* version of SqlALchemy is imported
if 'sqlalchemy' not in sys.path[0]:
	import qshot
	sys.path.insert(0, qshot.ROOT_EXTERNAL + '/sqlalchemy')
	import sqlalchemy

def whore(x):
	return x.capitalize()
def cap(x):
	return x.capitalize()
capitalize = cap

"""
SELECT
  count(`Task`.`step`) AS `count_1`,
  `Task`.`step`
FROM
  `Task`
WHERE
  `Task`.`retired` != 1 OR
  `Task`.`retired` IS NULL AND
  `Task`.`projectname` = 'hakkebakke_pilot' AND
  `Task.status` = 'rev' AND
  `Task.usernames` = 'Jo' AND
  `Task.link_type` = 'Shot'
GROUP BY
  `Task`.`step`
ORDER BY
  `Task`.`code`
"""





##		# This also works but is more complex
##		# if this had been m2m, we would HAVE touse this
##		# o2m m2m m2o o2o
##		medias = Media.query().join(Media.version)\
##		    .filter(Version.id.in_(version_ids)).all()
##		# sql:
##		"""
##		SELECT `Media`.id, `Media`.sg, `Media`.code, `Media`.created_at, `Media`.updated_at, `Media`.retired, `Media`.path_root, `Media`.path_base, `Media`.type, `Media`.start, `Media`.end, `Media`.length, `Media`.padding, `Media`.status, `Media`.oldest, `Media`.newest, `Media`.days, `Media`.age_difference, `Media`.size, `Media`.path_full, `Media`.missing_frameranges, `Media`._errors, `Media`.updated_by_id, `Media`.created_by_id, `Media`.project_id
##		FROM `Media`
##			INNER JOIN `x_Version_Media` AS `x_Version_Media_1` ON `Media`.id = `x_Version_Media_1`.`Media_id`
##			INNER JOIN `Version` ON `Version`.id = `x_Version_Media_1`.`Version_id`
##		WHERE (`Media`.retired != 1 OR `Media`.retired IS NULL)
##			AND `Version`.id IN (54)
##		"""
##
##		# easier to remember; more complex query (0.3s vs 0.002s)
##		"""
##		medias = Media.find(Media.versions.any(Version.id.in_(version_ids)))
##
##		# sql:
##		SELECT `Media`.id, `Media`.sg, `Media`.code, `Media`.created_at, `Media`.updated_at, `Media`.retired, `Media`.path_root, `Media`.path_base, `Media`.type, `Media`.start, `Media`.end, `Media`.length, `Media`.padding, `Media`.status, `Media`.oldest, `Media`.newest, `Media`.days, `Media`.age_difference, `Media`.size, `Media`.path_full, `Media`.missing_frameranges, `Media`._errors, `Media`.updated_by_id, `Media`.created_by_id, `Media`.project_id
##		FROM `Media`
##		WHERE (`Media`.retired != 1 OR `Media`.retired IS NULL)
##			AND (EXISTS (SELECT 1 FROM `x_Version_Media`, `Version`
##			WHERE `Media`.id = `x_Version_Media`.`Media_id`
##				AND `Version`.id = `x_Version_Media`.`Version_id`
##			AND `Version`.id IN (54)))
##				ORDER BY `Media`.code
##		"""
##
##		# maybe do something like this:
##		"""
##		Media.find_by_relative(Media.versions, Version, Version.id.in_(version_ids))
##		Media.find_by_relative(Media.versions, Version.id.in_(version_ids)) # introspect!
##		Media.find_relation(Media.versions, Version.id.in_(version_ids))
##		Media.find_join(attr, table, expression)
##
##		# or lets monkey around
##		Media.versions.join(Version.id.in_...
##		# nah, scre it. any is easy enough, the use join internally
##
##		# for EXACT MATCH or something like that:
##
##		sess.query(Document).\
##                filter(Document.tags.any(Tag.id.in_([t.id for t in tag_list])).\
##                filter(~Document.tags.any(~Tag.id.in_([t.id for t in tag_list]))
##
##		http://docs.sqlalchemy.org/ru/latest/orm/query.html#the-query-object
##		http://permalink.gmane.org/gmane.comp.python.sqlalchemy.user/23064
##
##		...
##		alice_bob_books = Book.query.filter(Book.author.in_(all_authors)).all()
##		# NotImplementedError: in_() not yet supported for relationships.  For a simple many-to-one, use in_() against the set of foreign key values.
##
##		alice_bob_books = Book.query.filter(
##		Book.author_id.in_([ i.id for i in all_authors ])).all()  #Works.
##		http://paste.pound-python.org/show/3308/
##
##		API:
##
##		qs.find('Media', [['versions', 'in', [{'type': 'Version', 'id': 29}])
##
##
##		"""