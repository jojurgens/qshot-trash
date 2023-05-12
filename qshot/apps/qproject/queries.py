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
		data = _sq_exe(USER_SERVICE_QUERY)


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