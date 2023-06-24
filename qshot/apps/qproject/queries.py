USER_SERVICE_QUERY = """
SELECT
  usrv.code,
  usrv.fm,
  usrv.user_id,
  usrv._username,
  usr.shortname AS "user.shortname",
  usrv.user_fm,
  usrv.user_fm_name,

  usrv._servicename,
  usrv.service_id,
  usrv.service_fm,
  srv.code AS "service.code",
  srv.fm AS "service.fm",

  usrv.status,
  usrv.note,


  usrv.id              ,
  usrv.created_by_str  ,
  usrv.updated_by_str  ,
  usrv.created_at      ,
  usrv.updated_at      ,
  #usrv.retired         ,
  usrv.fm              ,
  #usrv.code            ,
  #usrv.user_id         ,
  #usrv.username        ,
  #usrv.service_id      ,
  #usrv.servicename     ,
  usrv.status          ,
  usrv.note            ,
  #usrv.data            ,
  usrv.start_date      ,
  usrv.end_date        ,
  usrv.mail_support    ,
  usrv.mail_cc         ,
  usrv.mail_subject    ,
  usrv.mail_body       ,
  usrv.meta            ,
  usrv.sync_date       ,
  usrv.sync_status     ,
  usrv.updated_by_id   ,
  usrv.created_by_id   ,
  usrv.user_fm

FROM UserService AS usrv
LEFT OUTER JOIN `User` AS usr ON usrv.user_id = usr.id
LEFT OUTER JOIN `Service` AS srv ON usrv.service_id = srv.id
"""

def get_userservices(filters=None):
	from qshot.api import find
	from qshot.sql.helpers import _sq_exe
	if filters:
		query = find('UserService', filters)
		where = query._queryset.format_query().split('WHERE ')[1]
		where = where.replace('`UserService`', 'usrv')\
			         .replace('`User`', 'usr')\
			         .replace('`Service`', 'srv')
		combined_query = USER_SERVICE_QUERY + ' WHERE ' + where
		data = _sq_exe(combined_query)
	else:
		data = _sq_exe(USER_SERVICE_QUERY + ' WHERE usrv.retired=0')


	for x in data:
		x['entity_type'] = 'UserService'
		#x['project'] = {
		#	'entity_type': 'Project',
		#	'name': x['project_name'],
		#	'code': x['project_code'],
		#	'id': x['project_id'],
		#}
		#if '*' in x['code']:
		#	x['code'] = ''
	return data


PROJECT_SERVICE_QUERY = """
SELECT
  psrv.code,
  psrv.fm,
  psrv.project_id,
  psrv._projectname,
  prj.code AS "project.code",
  prj.name AS "project.name",
  prj.project_type AS "project.type",
  prj.status AS "project.status",
  prj.department AS "project.department",
  prj.fm AS "project.fm",

  psrv._servicename,
  psrv.service_id,
  psrv.service_fm,
  srv.code AS "service.code",
  srv.fm   AS "service.fm",

  psrv.status,
  psrv.note,
  psrv.id              ,
  psrv.created_by_str  ,
  psrv.updated_by_str  ,
  psrv.created_at      ,
  psrv.updated_at      ,
  #psrv.retired         ,
  psrv.fm              ,
  #psrv.code            ,
  #psrv.user_id         ,
  #psrv.username        ,
  #psrv.service_id      ,
  #psrv.servicename     ,
  psrv.status          ,
  psrv.note            ,
  #psrv.data            ,
  #psrv.start_date      ,
  #psrv.end_date        ,
  psrv.mail_support    ,
  psrv.mail_cc         ,
  psrv.mail_subject    ,
  psrv.mail_body       ,
  #psrv.meta            ,
  psrv.sync_date       ,
  psrv.sync_status     ,
  psrv.updated_by_id   ,
  psrv.created_by_id
FROM ProjectService AS psrv
LEFT OUTER JOIN `Project` AS prj ON psrv.project_id = prj.id
LEFT OUTER JOIN `Service` AS srv ON psrv.service_id = srv.id
"""


def get_projectservices(filters=None):
	from qshot.api import find
	from qshot.sql.helpers import _sq_exe
	if filters:
		query = find('ProjectService', filters)
		where = query._queryset.format_query().split('WHERE ')[1]
		where = where.replace('`ProjectService`', 'psrv')\
			         .replace('`Project`', 'prj')\
			         .replace('`Service`', 'srv')
		combined_query = PROJECT_SERVICE_QUERY + ' WHERE ' + where
		data = _sq_exe(combined_query)
	else:
		data = _sq_exe(PROJECT_SERVICE_QUERY + ' WHERE psrv.retired=0')


	for x in data:
		x['entity_type'] = 'ProjectService'
		#x['project'] = {
		#	'entity_type': 'Project',
		#	'name': x['project_name'],
		#	'code': x['project_code'],
		#	'id': x['project_id'],
		#}
		#if '*' in x['code']:
		#	x['code'] = ''
	return data


SOFTWARE_ASSIGNMENT_QUERY = """
SELECT
  swa.id,
  swa.code,
  swa.status,

  swa.user_id,
  swa._username,
  usr.shortname AS "user.shortname",
  usr.fm AS "user.fm",

  #swa._softwarename,
  swa.software_id,
  sw.code AS 'service.code',
  swa.*

FROM SoftwareAssignment AS swa
LEFT OUTER JOIN `User` AS usr ON swa.user_id = usr.id
LEFT OUTER JOIN Software AS sw ON swa.software_id = sw.id
"""

def get_software_assignments(filters=None):
	from qshot.api import find
	from qshot.sql.helpers import _sq_exe
	if filters:
		query = find('SoftwareAssignment', filters)
		where = query._queryset.format_query().split('WHERE ')[1]
		where = where.replace('`SoftwareAssignment`', 'swa')\
			         .replace('`User`', 'usr')\
			         .replace('`Software`', 'sw')
		combined_query = SOFTWARE_ASSIGNMENT_QUERY + ' WHERE ' + where
		data = _sq_exe(combined_query)
	else:
		data = _sq_exe(SOFTWARE_ASSIGNMENT_QUERY + ' WHERE swa.retired=0')


	for x in data:
		x['entity_type'] = 'ProjectService'
		#x['project'] = {
		#	'entity_type': 'Project',
		#	'name': x['project_name'],
		#	'code': x['project_code'],
		#	'id': x['project_id'],
		#}
		#if '*' in x['code']:
		#	x['code'] = ''
	return data