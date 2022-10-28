import datetime as dt
from qshot import api
from qshot.apps.qclock.api import filemaker as fm
from qshot.sql.model import Project, User, Department, BaseRole, Role

CHECK_EXISTS = True
_msg = 'Table %s has already been synced. Trunctate the table manually - or refactor this code.'


class MegaSyncer(object):
	_create_placeholder = True
	"""
	``qs_table`` The SqlAlchemy table class that we're syncing to
	``fm_query`` Sql query string, for fetching from Filemaker database
	``mapping`` Pairs of Filemaker and Qshot columns to sync between
	"""
	# Note: The term `row` refers to a database row in dict format, while `record` refers to an SqlAlchemy instance

	def _fetch_fm_rows(self):
		self.fm_rows = fm.execute_fm_query(self.fm_query, admin_user=True)
		return self.fm_rows

	def _fetch_qs_records(self):
		self.qs_records = self.qs_table.find()
		self.qs_records = {x.id: x for x in self.qs_records}
		return self.qs_records

	def do_it_baby(self, commit=True):
		fm_rows = self._fetch_fm_rows()
		qs_records = self._fetch_qs_records()
		if self._create_placeholder:
			self._get_placeholder()

		self.result = {}
		for fm_row in fm_rows:
			result_data = {
				'fm_row': fm_row,
				'changes': []
			}
			if fm_row['id'] in qs_records:
				# Record already exists
				record = qs_records[fm_row['id']]
				result_data['new'] = False
			elif self.validate(fm_row):
				# Create new record
				success, result = self.create_record(fm_row)
				if not success:
					# handle this
					continue
				else:
					record = result
				result_data['new'] = True
			else:
				continue

			result_data['qshot_record'] = record

			if self.mapping:
				map_result = self.apply_mapping(fm_row, record)
				result_data['changes'].extend(map_result)

			custom_magic = self.do_more_stuff(fm_row, record)
			if custom_magic:
				result_data['changes'].extend(custom_magic)

			self.result[record.id] = result_data

		if commit:
			self.qs_table.commit()
		return self.result

	def validate(self, fm_row):
		return True

	def create_record(self, fm_row):
		record = self.qs_table(code=fm_row['name'],
		                       id=fm_row['id'],
		                       created_by_str = 'Qore',
		                       created_at = fm_row['created'] or fm_row['modified'])
		record.add_to_session()
		return True, record

	def _get_placeholder(self):
		# We don't have matching records in QShot for everything - for example,
		# some `Position` rows in Qore (equivalent to `Role` in Qshot) are pointing
		# to `Department` or `BaseRole` rows that don't actually exist. Most likely,
		# this is because the orginal row has been deleted in FileMaker, but
		# the deletion hasn't cascaded to rows in other tables that have PK
		# relations to the deleted row
		if -666 in self.qs_records.keys():
			return self.qs_records[-666]
		else:
			record = self.qs_table(code='placeholder', id=-666)
			record.add_to_session()
			self.qs_records[-666] = record
			return record

	def apply_mapping(self, fm_row, record):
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
			change = self.set_value(record, qs_column, fm_row[fm_column], default)
			if change:
				change['fm_column'] = fm_column
				changes.append(change)
		return changes

	def do_more_stuff(self, fm_row, record):
		return []

	_memo = object()
	def set_value(self, record, column, value, default=_memo):
		if value is None and default is not self._memo:
			value = default
		old_value = getattr(record, column)
		if old_value != value:
			setattr(record, column, value)
			return {
				'record': record,
				'column': column,
				'old_value': old_value,
				'new_value': value
			}
		return None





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