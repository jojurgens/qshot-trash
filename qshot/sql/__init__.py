import os, sys
import qshot

TABLES_JOIN = {}
"""Filled by qshot.sql.helpers.setup_many_to_many()"""

USE_SESSION_ERROR_CALLBACK = True#not qshot.DEV
CATCH_SQL_COMMIT_ERRORS = True#not qshot.DEV

EXCEPTION_CALLBACK = None
"""Very hacky way of showing sessions errors in Qshot gui"""

FLASK_SQA_HACK = False

AUTO_ADD = True
AUTO_COMMIT = True

CONNECTION_POOLING = True
"""Impose a limit on the number of open connections"""

CHECK_CONNECTION_BEFORE_QUERY = qshot.LOCATION != 'oslo'
"""Hack to test for broken SQL connections before executing a query. Usually
this happens because the Qvisten VPN connection is very unstable, so we
don't do it for users at the Oslo studio. """

PRINT_SESSION_ID = False

LAZYLOAD = {
    #'Shot.tasks': 'select',

    'Shot.media': 'select',
    'Media.shot': 'select',

    'Version.media': 'select',
    'Media.version': 'select',

    'Shot.versions': 'select',
    'Version.shot': 'subquery',

    'Take.versions': 'select',
    'Version.take': 'select',

    'Sequence.versions': 'select',
    'Version.sequence': 'select',
}

def whore(x): # oh, jurgens...
	return x[0].upper() + x[1:]

def capitalize(x):
	return x[0].upper() + x[1:]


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