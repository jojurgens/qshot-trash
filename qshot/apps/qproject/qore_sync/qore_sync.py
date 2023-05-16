# -*- coding: utf-8-*-


if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot.sql.model import (
	Project, User, Department, Role, Client,
	ProjectCost, Software, Service, UserService, ProjectService
)
from qshot.apps.qproject.qore_sync.core import MegaSyncer
from qshot.apps.qproject.qore_sync.position import SyncPositions

from qshot.sql import events
events.NO_EVENTS2 = True

class SyncDepartments(MegaSyncer):
	qs_table = Department
	fm_query = 'SELECT * FROM qa_departments'
	mapping = [
		# fm,        qs
		('name',     'code'),
		('id',       'id'),
		('id',       'fm'),
		('order',    'order' , -1)
	]

class SyncRoles(MegaSyncer):
	"""
	The `role` table is named `qa_positionsstudio` in Qore

	Qore also has `qa_roles`, but that table only contains 3 values that are
	mapped to `category` om QShot roles (Supervisor, Artist, Lead)

	Qore also has a qa_locations table, but that too only has 4 values, so we
	just map it to a column (M87 - Frste Etasje, M87 - Andre Etasje, Home Office)

	"""
	qs_table = Role

	fm_query = """
	    SELECT  qa_roles.Name AS `category`,
	            qa_locations.name AS location,
	            qa_positionsstudio.*
	       FROM qa_positionsstudio
	           LEFT JOIN `qa_roles` ON  qa_roles.id = qa_positionsstudio.role_id
	           LEFT JOIN `qa_locations` ON  qa_locations.id = qa_positionsstudio.location_id"""

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		('name', 'code'),
		#('modified', 'updated_at'),
		('costday', 'cost_day'),
		('label_no', 'label_no'),
		('label_en', 'label_en'),
		('location', 'location'),
		('category', 'category'),
		('description', 'description'),
		('responsibility', 'responsibility'),
		('bonus', 'bonus'),
		('order', 'order'),
		('department_id', 'department_id')
	]

class SyncClients(MegaSyncer):
	qs_table = Client
	fm_query = 'SELECT * FROM qa_clients'

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		('name', 'code'),
		('address', 'address'),
		('contact', 'contact'),
		('mail', 'mail'),
		('phone', 'phone'),
		('web', 'web'),
		('about', 'about'),
	]


class SyncSoftware(MegaSyncer):
	qs_table = Software
	fm_query = 'SELECT * FROM qa_software_pricing'

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		('name', 'code'),
		('type', 'type'),
		('costNOK', 'cost_nok'),
		('description', 'description'),
		('supportmail', 'url'),
	]


class SyncProjectCosts(MegaSyncer):
	qs_table = ProjectCost
	fm_query = 'SELECT * FROM qa_projectcost'

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		#('name', 'code'),
		('details', 'details'),
		('totalcost', 'total_cost'),
		('storageTB', 'storage_tb'),
		('costperTB', 'cost_per_tb')
	]

	def main(self, update_existing=True, commit=True):
		super(SyncProjectCosts, self).main(update_existing, commit=False)

		self.projects    = {x['fm']: x for x in Project.find(precommit=False)}

		for fmrow in self.fmrows:
			qs_record = self._get_or_create_qs_record(fmrow, update_existing=True)
			self.set_project(fmrow, qs_record, set_value=True)
			qs_record.code = u'{projectname}/{details}'.format(**qs_record.__dict__)
		ProjectCost.commit()


class SyncServices(MegaSyncer):
	qs_table = Service
	fm_query = 'SELECT * FROM qa_services'

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		('name', 'code'),
		('type', 'type'),
		('order', 'order'),
		('description', 'description'),
		('supportmail', 'mail_support'),
		('mailsubject', 'mail_subject'),
		('ccmail', 'mail_cc'),
	]

class SyncUserServices(MegaSyncer):
	qs_table = UserService
	fm_query = """
        SELECT  qa_services.name AS qa_servicename,
                qa_employees.shortname AS qa_shortname,
                qa_employees_join_services.*
           FROM qa_employees_join_services
               LEFT JOIN `qa_employees` ON  qa_employees.id = qa_employees_join_services.employees_id
               LEFT JOIN `qa_services` ON  qa_services.id = qa_employees_join_services.employees_id
	           """
	mapping = {
	    ("id",          'id'),
	    ("id",          'fm'),
	    ("employees_id", 'user_fm'),
		('username',    'user_fm_name'),
	    ("services_id", 'service_fm'),
	    ("modified",    'updated_at'),
	    ('startdate',   'start_date'),
	    ('enddate',     'end_date'),
	    ('status',      'status', ''),
	    ('supportmail', 'mail_support'),
	    #('emailwork',  'mail'), User.mail
	    ('ccmail',      'mail_cc'),
	    ('mailsubject', 'mail_subject'),
	    ('mailbody',    'mail_body'),
	    ('note',        'note'),
	    ('meta',        'meta'),
	}

	def __init__(self):
		super(SyncUserServices, self).__init__()
		self.users       = {x['fm']: x for x in User.find(precommit=False)}
		self.services    = {x['fm']: x for x in Service.find(precommit=False)}

	def _skip(self, fmrow):
		return (fmrow['services_id'], fmrow['employees_id']) == (None, None)

	def set_more_stuff(self, fmrow, qs_record):
		self.set_relation('User', fmrow, qs_record)
		self.set_relation('Service', fmrow, qs_record)

		if qs_record.user:
			qs_record._username = qs_record.user.name
		else:
			qs_record._username = 'None'

		if qs_record.service:
			qs_record._servicename = qs_record.service.code
		else:
			qs_record._servicename = 'None'

		qs_record.user_fm_name    = self.users.get(fmrow['employees_id'], {}).get('fm_shortname')
		qs_record.service_fm_name = self.services.get(fmrow['services_id'], {}).get('code')

		qs_record.code = u'{_servicename}/{_username}'.format(**qs_record.__dict__)

		#if qs_record.service is None and

	def set_relation(self, entity_type, fmrow, qs_record):
		if entity_type=='User':
			records               = self.users
			record                = records.get(fmrow['employees_id'])
			qs_entity_column      = 'user'
			qs_cachename_column   = '_username'
			qs_placeholder_column = 'user_placeholder'
			sync_error_message    = u"No qa employee '{qa_shortname}' with fm {employees_id}".format(**fmrow)
			placeholder_name      = u'{qa_shortname} ({employees_id})'.format(**fmrow)
		elif entity_type=='Service':
			records               = self.services
			record                = records.get(fmrow['services_id'])
			qs_entity_column      = 'service'
			qs_cachename_column   = '_servicename'
			qs_placeholder_column = 'PISS'
			sync_error_message    = u"No qa service with fm {services_id}".format(**fmrow)
			placeholder_name      = u'{services_id}'.format(**fmrow)

		return self._do_set_relation(qs_record, records, record,
		                             qs_entity_column, qs_cachename_column,
		                             qs_placeholder_column, sync_error_message,
		                             placeholder_name, set_value=True)


class SyncProjectServices(MegaSyncer):
	qs_table = ProjectService
	fm_query = """
        SELECT  qa_services.name AS qa_servicename,
                qa_projects.name AS qa_projectname,
                qa_projects_join_services.*
           FROM qa_projects_join_services
               LEFT JOIN `qa_projects` ON  qa_projects.id = qa_projects_join_services.projects_id
               LEFT JOIN `qa_services` ON  qa_services.id = qa_projects_join_services.services_id
	           """
	mapping = {
	    ("id",          'id'),
	    ("id",          'fm'),
	    ("projects_id", 'project_fm'),
		#('_projectname',    'user_fm_name'),
	    #("services_id", 'service_fm'),
	    ("modified",    'updated_at'),
	    #('startdate',   'start_date'),
	    #('enddate',     'end_date'),
	    ('status',      'status', ''),
	    ('supportmail', 'mail_support'),
	    #('emailwork',  'mail'), User.mail
	    ('ccmail',      'mail_cc'),
	    ('mailsubject', 'mail_subject'),
	    ('mailbody',    'mail_body'),
	    ('note',        'note'),
	    #('meta',        'meta'),
	}

	def __init__(self):
		super(SyncProjectServices, self).__init__()
		self.projects    = {x['fm']: x for x in Project.find(precommit=False)}
		self.services    = {x['fm']: x for x in Service.find(precommit=False)}

	def _skip(self, fmrow):
		return False
		return (fmrow['services_id'], fmrow['employees_id']) == (None, None)

	def set_more_stuff(self, fmrow, qs_record, qs_cachename_column=''):
		self.set_project(fmrow, qs_record)
		self.set_relation('Service', fmrow, qs_record)

		if qs_record.project:
			qs_record._projectname = qs_record.project.name
		else:
			qs_record._projectname = 'None'

		if qs_record.service:
			qs_record._servicename = qs_record.service.code
		else:
			qs_record._servicename = 'None'

		qs_record.service_fm_name = self.services.get(fmrow['services_id'], {}).get('code')

		qs_record.code = u'{_servicename}/{_projectname}'.format(**qs_record.__dict__)

		#if qs_record.service is None and

	def set_relation(self, entity_type, fmrow, qs_record):
		#if entity_type=='User':
		#	records               = self.users
		#	record                = records.get(fmrow['employees_id'])
		#	qs_entity_column      = 'user'
		#	qs_cachename_column   = '_username'
		#	qs_placeholder_column = 'user_placeholder'
		#	sync_error_message    = u"No qa employee '{qa_shortname}' with fm {employees_id}".format(**fmrow)
		#	placeholder_name      = u'{qa_shortname} ({employees_id})'.format(**fmrow)
		#elif entity_type=='Service':
		if 1:
			records               = self.services
			record                = records.get(fmrow['services_id'])
			qs_entity_column      = 'service'
			qs_cachename_column   = '_servicename'
			qs_placeholder_column = 'PISS'
			sync_error_message    = u"No qa service with fm {services_id}".format(**fmrow)
			placeholder_name      = u'{services_id}'.format(**fmrow)

		return self._do_set_relation(qs_record, records, record,
		                             qs_entity_column, qs_cachename_column,
		                             qs_placeholder_column, sync_error_message,
		                             placeholder_name, set_value=True)


"""
DROP TABLE `qshot4_dev`.`computer`;
DROP TABLE `qshot4_dev`.`position`;
DROP TABLE `qshot4_dev`.`role`;
DROP TABLE `qshot4_dev`.`client`;
DROP TABLE `qshot4_dev`.`softwareassignment`;
#DROP TABLE `qshot4_dev`.`software`;
DROP TABLE `qshot4_dev`.`softwareassignment`;
DROP TABLE `qshot4_dev`.`software`;
DROP TABLE `qshot4_dev`.`projectcost`;
DROP TABLE `qshot4_dev`.`projectservice`;
DROP TABLE `qshot4_dev`.`userservice`;
DROP TABLE `qshot4_dev`.`service`;
"""
if __name__=='__main__':
##	dept = SyncDepartments()
##	dept.main()
##
##	roles = SyncRoles()
##	roles.main()
##
##	pos = SyncPositions()
##	pos.main()
##
##	dept = SyncClients()
##	dept.main()
##
##	#soft = SyncSoftware()
##	#soft.main()
##
##	cost = SyncProjectCosts()
##	cost.main()
##
##	serv = SyncServices()
##	serv.main()
##
##	usrserv = SyncUserServices()
##	usrserv.main()

	prjserv = SyncProjectServices()
	prjserv.main()

	if len(sys.argv)>1:
		print('Done. This window will close pretty soon (press Control-C to close it now)')
		import time
		time.sleep(int(sys.argv[-1]))