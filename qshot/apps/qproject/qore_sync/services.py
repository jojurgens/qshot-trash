import datetime as dt

from qshot.apps.qproject.qore_sync.core import MegaSyncer, DRY_RUN
from qshot.sql.model import Project, User, Department, Role, UserService, ProjectService, Service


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


	def __init__(self, dry_run=DRY_RUN
	):
		super(SyncUserServices, self).__init__(dry_run)
		self.users       = {x['fm']: x for x in User.find(precommit=False)}
		self.services    = {x['fm']: x for x in Service.find(precommit=False)}
		self.qsrecords = self.qsrecords
		self.fmrows = self.fmrows

	def main(self, update_existing=True, commit=True):
		for fmrow in self.fmrows:
			if self._skip(fmrow):
				continue

			qs_record = self._get_or_create_qs_record(fmrow, update_existing)
			if not qs_record:
				continue

			fmrow = fmrow.copy()

			changes = self.get_changes(fmrow, qs_record)
			if changes:
				self.changes.extend(changes)

			self.set_relation('User', fmrow, qs_record)
			self.set_relation('Service', fmrow, qs_record)

		if not self.dry_run:
			self._apply_changes()


			for fmrow in self.fmrows:
				if self._skip(fmrow):
					continue
				qs_record = self._get_or_create_qs_record(fmrow, update_existing)

				# Quickfixes, I'm tired of this
				qs_record.end_date = (fmrow['enddate']
					                  if fmrow['enddate'] != dt.date(1,1,1) else None)

				qs_record.code = u'{servicename}/{username}'.format(**qs_record.__dict__)

			if commit:
				self.qs_table.commit()

	def _skip(self, fmrow):
		return fmrow['services_id'] is None or fmrow['employees_id'] is None

	def set_relation(self, entity_type, fmrow, qs_record):
		if entity_type=='User':
			records               = self.users
			record                = records.get(fmrow['employees_id'])
			qs_entity_column      = 'user'
			qs_cachename_column   = 'username'
			qs_placeholder_column = 'user_placeholder'
			sync_error_message    = u"No employee '{qa_shortname}' with id {employees_id}".format(**fmrow)
			placeholder_name      = u'{qa_shortname} ({employees_id})'.format(**fmrow)
		elif entity_type=='Service':
			records               = self.services
			record                = records.get(fmrow['services_id'])
			qs_entity_column      = 'service'
			qs_cachename_column   = 'servicename'
			qs_placeholder_column = 'PISS'
			sync_error_message    = u"No service with FileMaker id {services_id}".format(**fmrow)
			placeholder_name      = u'{services_id}'.format(**fmrow)

		return self._do_set_relation(qs_record, records, record,
		                             qs_entity_column, qs_cachename_column,
		                             qs_placeholder_column, sync_error_message,
		                             placeholder_name, set_value=False)


class SyncProjectServices(MegaSyncer):
	qs_table = ProjectService
	fm_query = """
        SELECT * FROM qa_projects_join_services"""
	mapping = {
	    ("id",          'id'),
	    ("id",          'fm'),
	    ("modified",    'updated_at'),
	    #('startdate',   'start_date'),
	    #('enddate',     'end_date'),
	    ('status',      'status', ''),
	    ('groupname',    'groupname', ''),
	    ('supportmail', 'mail_support'),
	    #('emailwork',  'mail'), User.mail
	    #('ccmail',      'mail_cc'),
	    ('mailsubject', 'mail_subject'),
	    ('mailbody',    'mail_body'),
	    ('note',        'note'),
	}


	def __init__(self, dry_run=DRY_RUN):
		super(SyncProjectServices, self).__init__(dry_run)
		self.projects    = {x['fm']: x for x in Project.find(precommit=False)}
		self.services    = {x['fm']: x for x in Service.find(precommit=False)}
		#self.qsrecords = self.qsrecords
		#self.fmrows = self.fmrows

	def main(self, update_existing=True, commit=True):
		for fmrow in self.fmrows:
			if self._skip(fmrow):
				continue

			qs_record = self._get_or_create_qs_record(fmrow, update_existing)
			if not qs_record:
				continue

			fmrow = fmrow.copy()

			changes = self.get_changes(fmrow, qs_record)
			if changes:
				self.changes.extend(changes)

			self.set_relation('Project', fmrow, qs_record)
			self.set_relation('Service', fmrow, qs_record)

		if not self.dry_run:
			self._apply_changes()


			for fmrow in self.fmrows:
				if self._skip(fmrow):
					continue
				qs_record = self._get_or_create_qs_record(fmrow, update_existing)

##				# Quickfixes, I'm tired of this
##				qs_record.end_date = (fmrow['enddate']
##					                  if fmrow['enddate'] != dt.date(1,1,1) else None)

##				qs_record.code = u'{servicename}/{username}'.format(**qs_record.__dict__)

			if commit:
				self.qs_table.commit()

	def _skip(self, fmrow):
		return fmrow['services_id'] is None or fmrow['projects_id'] is None

	def set_relation(self,
					 entity_type,  # type: str # eg service
					 fmrow,  # type: dict
					 qs_record # type: ProjectService
					 ):
		if entity_type=='Project':
			records               = self.projects
			record                = records.get(fmrow['projects_id'])
			qs_entity_column      = 'project'
			qs_cachename_column   = 'projectname'
			qs_placeholder_column = 'project_placeholder'
			sync_error_message    = u"No project with id ({projects_id})".format(**fmrow)
			placeholder_name      = u'{projects_id}'.format(**fmrow)
		elif entity_type=='Service':
			records               = self.services
			record                = records.get(fmrow['services_id'])
			qs_entity_column      = 'service'
			qs_cachename_column   = 'servicename'
			qs_placeholder_column = 'PISS'
			sync_error_message    = u"No service with FileMaker id {services_id}".format(**fmrow)
			placeholder_name      = u'{services_id}'.format(**fmrow)

		return self._do_set_relation(qs_record, records, record,
		                             qs_entity_column, qs_cachename_column,
		                             qs_placeholder_column, sync_error_message,
		                             placeholder_name, set_value=False)


if __name__=='__main__':
	syncer1 = SyncUserServices()
	syncer1.main()
	syncer2 = SyncProjectServices()
	syncer2.main()
	syncer2 = SyncProjectCost()
	syncer2.main()
