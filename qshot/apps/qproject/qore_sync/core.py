import datetime as dt
from qshot import api
from qshot.apps.fmsync import filemaker as fm
from qshot.sql.model import EntityBase, Project, User, Department, Role, Position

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
		self.fmrows = self._fetch_fmrows() # type: list[dict]
		self.now = dt.datetime.now()
		self.dry_run = dry_run
		self.changes = []
		self.changed_records = []

	def main(self, update_existing=True, commit=True):
		for i, fmrow in enumerate(self.fmrows):
			if self._skip(fmrow):
				continue

			qs_record = self._get_or_create_qs_record(fmrow, update_existing)
			if not qs_record:
				continue

			changes = self.get_changes(fmrow, qs_record)
			if changes:
				self.changes.extend(changes)
			if not self.dry_run:
				self.set_more_stuff(fmrow, qs_record)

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
			# Create a new record of type
			qs_record = self.qs_table(code=self.get_code(fmrow))
			qs_record.add_to_session()
			self.qsrecords[fmrow['id']] = qs_record
		return qs_record

	def get_code(self, fmrow):
		return fmrow.get('name') or 'tempcode'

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


	def set_project(
		self,
		fmrow, # type: dict
		qs_record, # type: EntityBase
		set_value=False,
		qs_cachename_column = 'projectname',
		):
		#records               = self.projects
		#record                = records.get(fmrow['project_id'])
		#qs_entity_column      = 'project'
		#qs_cachename_column   = 'projectname'
		#qs_placeholder_column = 'project_placeholder'
		fm_project_id = fmrow.get('project_id', fmrow.get('projects_id'))
		try:
			sync_error_message    = u"No project '{project_label}' ({project_id})".format(**fmrow)
			placeholder_name      = u'{project_label} ({project_id})'.format(**fmrow)
		except:
			try:
				sync_error_message    = u"No project with id ({project_id})".format(**fmrow)
				placeholder_name      = u'Lost project (fm {project_id})'.format(**fmrow)
			except:
				sync_error_message    = 'No fm project with id %s' % fm_project_id
				placeholder_name      = 'No fm project with id %s' % fm_project_id

		return self._do_set_relation(
			qs_record,
			records               = self.projects,
			record                = self.projects.get(fm_project_id),
			qs_entity_column      = 'project',
			qs_cachename_column   = qs_cachename_column,
			qs_placeholder_column = 'project_placeholder',
			sync_error_message    = sync_error_message,
			placeholder_name      = placeholder_name,
			set_value             = set_value
		)

	def _do_set_relation(
		self,
		qs_record, # type: EntityBase
		records, # type: list[Project]
		record, # type: Project
		qs_entity_column, # type: str # eg service
		qs_cachename_column, # type: str # eg servicename
		qs_placeholder_column, # type: str # eg PISS
		sync_error_message, # type: str # eg No service with Filemaker id (123)
		placeholder_name, # type: str # 17
		set_value # type: bool
		):
		if record:
			data = {
                qs_entity_column: record,
			    qs_cachename_column: record.code,
            }
		else:
			print(sync_error_message)
			data = {
                qs_entity_column:      self._get_placeholder(records),
                qs_cachename_column:   placeholder_name,
			    qs_placeholder_column: True,
                'sync_status':         sync_error_message
            }

		changes = []
		for column, value in data.items():
			if not hasattr(qs_record, column):
				continue
			old_value = qs_record[column]
			if value != old_value:
				changes.append({
					'column': column,
					'new_value': value,
					'old_value': old_value,
					'record': qs_record
				})
				if set_value:
					qs_record[column] = value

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
		elif 'placeholder' in records.keys() and records['placeholder'].id==-666:
			return records['placeholder']
		else:
			table = list(records.values())[0].__class__
			record = table(code='placeholder', id=-666, fm=-666)
			record.add_to_session()
			records[-666] = record
			return record

	def set_more_stuff(self, fmrow, qs_record):
		pass

def _unused_columns(rows, pop=True):
	# Helper function that returns columns where value is None, '' or 0 in all rows.
	# There's so much unused crap in Qore that figuring out what MUST be synced gets hard
	waste = []
	columns = list(rows[0].keys())
	for col in columns:
		if all([row[col] in ('', None, 0) for row in rows]):
			waste.append(col)
			if pop:
				[row.pop(col) for row in rows]
	return waste
