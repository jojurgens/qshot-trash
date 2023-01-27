import datetime as dt

from qshot.apps.qproject.qore_sync.core import MegaSyncer, DRY_RUN
from qshot.sql.model import Project, User, Department, Role, Position


class SyncPositions(MegaSyncer):
	qs_table = Position
	fm_query = """
        SELECT  qa_employees.shortname AS qa_shortname,
                qa_positions.*
           FROM qa_positions
               LEFT JOIN `qa_employees` ON  qa_employees.id = qa_positions.employees_id"""
	mapping = {
	    ("fm",               'id'),
	    ("id",               'id'),
	    ("updated_at",       'modified'),
	    ('start_date',       'startdate'),
	    ('status',          'status', ''),
	    ('comment',          'note'),
	    ('workload',         'workload'),
	    ('primary_position', 'primaryposition'),
	    ('location_override', 'location_label'),
	    ('responsibility_override', 'responsibility',  0)
	}

	mapping = [(x[1], x[0]) for x in mapping] # goddamnit

	def __init__(self, dry_run=DRY_RUN):
		super(SyncPositions, self).__init__(dry_run)
		self.departments = {x['code']: x for x in Department.find(precommit=False)}
		self.roles       = {x['id']: x for x in Role.find(precommit=False)}
		self.users       = {x['fm']: x for x in User.find(precommit=False)}
		self.projects    = {x['fm']: x for x in Project.find(precommit=False)}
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

			self.set_relation('Project', fmrow, qs_record)
			self.set_relation('User', fmrow, qs_record)
			self.set_relation('Role', fmrow, qs_record)
			self.set_relation('Department', fmrow, qs_record)

		if not self.dry_run:
			self._apply_changes()


			for fmrow in self.fmrows:
				if self._skip(fmrow):
					continue
				qs_record = self._get_or_create_qs_record(fmrow, update_existing)

				# Quickfixes, I'm tired of this
				qs_record.end_date = (fmrow['enddate']
					                  if fmrow['enddate'] != dt.date(1,1,1) else None)

				"""
				SELECT pos.id, pos.name AS pos_name, stud.name AS stud_name
				FROM `qa_positions` AS pos
				LEFT OUTER JOIN qa_positionsstudio  AS stud ON pos.positionsStudio_id   = stud.id
				WHERE pos.name != stud.name

				"""
				qs_record.rolename = fmrow['name']
				if qs_record.role and qs_record.role.code:
					if fmrow['name'] != qs_record.role.code:
						#qs_record.rolename = fmrow['name']
						qs_record.name_override = True
				else:
					qs_record.name_override = True

				qs_record.code = u'{projectname}/{rolename}/{username}'.format(**qs_record.__dict__)
			self.qs_table.commit()

	def _skip(self, fmrow):
		if fmrow['project_label'] == 'Reven Og Nissen':
			return True

	def get_code(self):
		return 'absj'

	def rest_of_the_thing(self, role, fmrow, ARGS):
		# Job descriptions are already set on Role, but there are a lot of
		# cases where the value is different on Position.
		if role['responsibility'] != fmrow['responsibility']:
			ARGS['responsibility_override'] = fmrow['responsibility']
		fmrow.pop('responsibility')

		# Most positions have the same name as role, but there are some diferences
		# eg Rigger/Rig TD, FX Artist/FX TD, Groom Artist/Groom TD, Rigger/Rig TD
		name_override = self.get_name(role, fmrow)
		if name_override:
			ARGS['name'] = name_override
		fmrow.pop('name')

		# category
		if role.category != fmrow['role_label']:
			ARGS['category_override'] = fmrow['role_label']
		fmrow.pop('role_label')
		#ARGS.update({
        #    'end_date':         fmrow['enddate'] if fmrow['enddate'] != dt.date(1,1,1) else None,
		#return ARGS

	def get_name(self, role, fmrow):
		name = role.code
		fm_name = fmrow['name'].strip().replace('\r', '')

		if fm_name != role.code.strip():
			print('--%s/%s' % (fm_name, role.code.strip()))
			return fm_name

	def set_relation(self, entity_type, fmrow, qs_record):
		if entity_type=='Project':
			records               = self.projects
			record                = records.get(fmrow['project_id'])
			qs_entity_column      = 'project'
			qs_cachename_column   = 'projectname'
			qs_placeholder_column = 'project_placeholder'
			sync_error_message    = u"No project '{project_label}' ({project_id})".format(**fmrow)
			placeholder_name      = u'{project_label} ({project_id})'.format(**fmrow)
		elif entity_type=='User':
			records               = self.users
			record                = records.get(fmrow['employees_id'])
			qs_entity_column      = 'user'
			qs_cachename_column   = 'username'
			qs_placeholder_column = 'user_placeholder'
			sync_error_message    = u"No employee '{qa_shortname}' with id {employees_id}".format(**fmrow)
			placeholder_name      = u'{qa_shortname} ({employees_id})'.format(**fmrow)
		elif entity_type=='Role':
			records               = self.roles
			record                = records.get(fmrow['positionsStudio_id'])
			qs_entity_column      = 'role'
			qs_cachename_column   = 'rolename'
			qs_placeholder_column = 'role_placeholder'
			sync_error_message    = u"No role with FileMaker id {positionsStudio_id}".format(**fmrow)
			placeholder_name      = u'{positionsStudio_id}'.format(**fmrow)
		elif entity_type=='Role':
			records               = self.roles
			record                = records.get(fmrow['positionsStudio_id'])
			qs_entity_column      = 'role'
			qs_cachename_column   = 'rolename'
			qs_placeholder_column = 'role_placeholder'
			sync_error_message    = u"No role with FileMaker id {positionsStudio_id}".format(**fmrow)
			placeholder_name      = u'{positionsStudio_id}'.format(**fmrow)
		elif entity_type=='Department':
			if not fmrow['department']:
				return
			records               = self.departments
			record                = records.get(fmrow['department'])
			if not record:
				record
			qs_entity_column      = 'department'
			qs_cachename_column   = 'departmentname'
			qs_placeholder_column = 'department_placeholder'
			sync_error_message    = u"No department named {department}".format(**fmrow)
			placeholder_name      = '{department}'.format(**fmrow)

		return self._do_set_relation(qs_record, records, record,
		                             qs_entity_column, qs_cachename_column,
		                             qs_placeholder_column, sync_error_message,
		                             placeholder_name)

	def _do_set_relation(self,
	                     qs_record,
	                     records,
	                     record,
	                     qs_entity_column,
	                     qs_cachename_column,
	                     qs_placeholder_column,
	                     sync_error_message,
	                     placeholder_name):
		if record:
			fuck = {
                qs_entity_column: record,
			    qs_cachename_column: record.code,
            }
		else:
			print(sync_error_message)
			fuck = {
                qs_entity_column: self._get_placeholder(records),
                qs_cachename_column: placeholder_name,
			    qs_placeholder_column: True,
                'sync_status': sync_error_message
            }


		changes = []
		for column, value in fuck.items():
			old_value = qs_record[column]
			if value != old_value:
				changes.append({
					'column': column,
					'new_value': value,
					'old_value': old_value,
					'record': qs_record
				})

		if changes:
			self.changes.extend(changes)
		return changes

	def _get_placeholder(self, records):
		# We don't have matching records in QShot for everything - for example,
		# some `Position` rows in Qore (equivalent to `Role` in Qshot) are pointing
		# to `Department` or `BaseRole` rows that don't actually exist. Most likely,
		# this is because the orginal row has been deleted in FileMaker, but
		# the deletion hasn't cascaded to rows in other tables that have PK
		# relations to the deleted row
		if -666 in records.keys():
			return records[-666]
		else:
			table = list(records.values())[0].__class__
			record = table(code='placeholder', id=-666, fm=-666)
			record.add_to_session()
			records[-666] = record
			return record

if __name__=='__main__':
	syncer = SyncPositions()
	syncer.main()