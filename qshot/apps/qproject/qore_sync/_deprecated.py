import datetime as dt
from qshot import api
from qshot.apps.qclock.api import filemaker as fm
from qshot.sql.model import Project, User, Department, Role, Position

DRY_RUN = False

class MegaSyncer(object):
	_create_placeholder = True
	"""
	``qs_table`` The SqlAlchemy table class that we're syncing to
	``fm_query`` Sql query string, for fetching from Filemaker database
	``mapping`` Pairs of Qore and Qshot columns to sync between
	"""
	# Note: The term `row` refers to a database row in dict format, while
	#       `record` refers to an SqlAlchemy instance
	qs_table = None
	fm_query = None
	mapping = None

	def __init__(self, dry_run=DRY_RUN):
		self.qsrecords = self._fetch_qsrecords()#{x['id']: x for x in Department.find()}
		self.fmrows = self._fetch_fmrows()
		self.now = dt.datetime.now()
		self.dry_run = dry_run
		self.changes = []
		self.changed_records = []

	def main(self, update_existing=True, commit=True):
		for fmrow in self.fmrows:
			if self._skip(fmrow):
				continue

			qs_record = self._get_or_create_qs_record(fmrow, update_existing)
			if not qs_record:
				continue

			changes = self.get_changes(fmrow, qs_record)
			self.changes.extend(changes)

		if not self.dry_run:
			self._apply_changes()
			self.qs_table.commit()

	def _get_or_create_qs_record(self, fmrow, update_existing):
		if fmrow['id'] in self.qsrecords:
			if not update_existing:
				return
			else:
				qs_record = self.qsrecords[fmrow['id']]
		else:
			qs_record = self.qs_table(code=self.get_code())
			qs_record.add_to_session()
		return qs_record

	def get_code(self):
		return None

	def _fetch_fmrows(self):
		self.fmrows = fm.execute_fm_query(self.fm_query, admin_user=True)
		return self.fmrows

	def _fetch_qsrecords(self):
		self.qsrecords = self.qs_table.find()
		self.qsrecords = {x.id: x for x in self.qsrecords}
		return self.qsrecords

	def _skip(self, fmrow):
		return False

	def get_changes(self, fmrow, qs_record):
		changes = []
		for mapping_entry in self.mapping:
			if len(mapping_entry)==2:
				fm_column, qs_column = mapping_entry
				default = None
			else:
				fm_column, qs_column, default = mapping_entry

			# `mapping` provides pairs of Filemaker and Qshot columns to sync between
			# for example [('primaryposition', 'primary_position'), ('qa_employment_type', 'employment_type)]
			# Get the value for current filemaker row, and set it on the Qshot record
			change = self.diff(qs_record, qs_column, fmrow ,fm_column, default)
			if change:
				changes.append(change)
		return changes

	_memo = object()
	def diff(self, qs_record, qs_column, fmrow, fm_column, default=_memo):
		value = fmrow[fm_column]
		if value is None and default is not self._memo:
			value = default
		old_value = getattr(qs_record, qs_column)
		if old_value != value \
		   and not (old_value in (None, '', 0) and value in (None, '', 0)):
			#setattr(record, column, value)
			return {
				'record': qs_record,
				'column': qs_column,
				'old_value': old_value,
				'new_value': value,
				#'fm_column': fm_column
			}
		return None

	def _apply_changes(self):
		for change in self.changes:
			qs_record = change['record']
			qs_column = change['column']
			value = change['new_value']

			# do it!
			qs_record[qs_column] = value

			#qs_record.created_at = fmrow['created'] or fmrow['modified']
			qs_record.sync_date = self.now
			qs_record.created_by_str = 'Qore'
			self.changed_records.append(qs_record)

		for qs_record in self.changed_records:
			fmrow = [x for x in self.fmrows if x['id']==qs_record.fm]
			qs_record.created_at = fmrow[0]['created'] or fmrow[0]['modified']
			qs_record.updated_at = fmrow[0]['modified']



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
	    #("project_fm",       'project_id'),
	    #('user_fm',          'employees_id'),
	    ('start_date',       'startdate'),
	    #'end_date',         fmrow['enddate'] if fmrow['enddate'] != dt.date(1),1),1) else None),
	    ('status',          'status', ''),
	    #'sync_date':        self.now),
	    ('comment',          'note'),
	    #'role':         role),
	    ('workload',         'workload'),
	    ('primary_position', 'primaryposition'),
	    #'employment_type':  fmrow.pop('qa_employment_type') or ''),
	    ('order',            'order',  0),
	    #'category_label':   fmrow.pop('role_label'),
	    #'location_label':   fmrow.pop('location_label'),
	    #'category_override': ((fmrow['role_label'] or '')
	    #                      if fmrow['role_label'] != role.location else ''),
	    #'location_override': ((fmrow['location_label'] or '')
	    #                      if fmrow['location_label'] != role.location else ''),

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

##			self.set_relation('Project', fmrow, qs_record)
##			self.set_relation('User', fmrow, qs_record)
##			self.set_relation('Role', fmrow, qs_record)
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
				qs_record._rolename = fmrow['name']
				if qs_record.role.code:
					if fmrow['name'] != qs_record.role.code:
						#qs_record._rolename = fmrow['name']
						qs_record.name_override = True
				else:
					qs_record.name_override = True

				qs_record.code = '{_projectname}/{_rolename}/{_username}'.format(**qs_record.__dict__)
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
			qs_cachename_column   = '_projectname'
			qs_placeholder_column = '_project_placeholder'
			sync_error_message    = u"No project '{project_label}' ({project_id})".format(**fmrow)
			placeholder_name      = '{project_label} ({project_id})'.format(**fmrow)
		elif entity_type=='User':
			records               = self.users
			record                = records.get(fmrow['employees_id'])
			qs_entity_column      = 'user'
			qs_cachename_column   = '_username'
			qs_placeholder_column = '_user_placeholder'
			sync_error_message    = u"No employee '{qa_shortname}' with id {employees_id}".format(**fmrow)
			placeholder_name      = '{qa_shortname} ({employees_id})'.format(**fmrow)
		elif entity_type=='Role':
			records               = self.roles
			record                = records.get(fmrow['positionsStudio_id'])
			qs_entity_column      = 'role'
			qs_cachename_column   = '_rolename'
			qs_placeholder_column = '_role_placeholder'
			sync_error_message    = u"No role with FileMaker id {positionsStudio_id}".format(**fmrow)
			placeholder_name      = '{positionsStudio_id}'.format(**fmrow)
		elif entity_type=='Role':
			records               = self.roles
			record                = records.get(fmrow['positionsStudio_id'])
			qs_entity_column      = 'role'
			qs_cachename_column   = '_rolename'
			qs_placeholder_column = '_role_placeholder'
			sync_error_message    = u"No role with FileMaker id {positionsStudio_id}".format(**fmrow)
			placeholder_name      = '{positionsStudio_id}'.format(**fmrow)
		elif entity_type=='Department':
			if not fmrow['department']:
				return
			records               = self.departments
			record                = records.get(fmrow['department'])
			if not record:
				record
			qs_entity_column      = 'department'
			qs_cachename_column   = '_departmentname'
			qs_placeholder_column = '_department_placeholder'
			sync_error_message    = u"No role with FileMaker id {positionsStudio_id}".format(**fmrow)
			placeholder_name      = '{positionsStudio_id}'.format(**fmrow)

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

def _all_values(column, rows):
	values = []
	for row in rows:
		value = row[column]
		if value not in values:
			values.append(value)
	return values

def _unused_columns(rows, pop=True):
	# So much unsused crap in Qore that figuring out what MUST be synced gets hard
	waste = []
	columns = list(rows[0].keys())
	for col in columns:
		if all([row[col] in ('', None, 0) for row in rows]):
			waste.append(col)
			if pop:
				[row.pop(col) for row in rows]
	return waste

if __name__=='__main__':
	departments = SyncDepartments()
	departments.main()

	roles = SyncRoles()
	roles.main()

	positions = SyncPositions()
	positions.main()
