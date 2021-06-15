# -*- coding: utf-8 -*-
from __future__ import print_function
import os
import sys
reload(sys)
sys.setdefaultencoding('UTF8')

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp


import qshot
import qshot.sql.model as qmodel

import MySQLdb as sql
import qshot.api.user

FM_SYNC_VERSION = "0.1"
FM_SYNC_SIGNATURE = "fm_sync.py ({})".format(FM_SYNC_VERSION)

# Verbosity 1: Print when creating/updating users
#           2: Print ignored/invalid entries
#           3: Print entries with no changes
VERBOSITY = 1
TEST_DATABASE = False
DRY_RUN = False
"""

TODO:

    -   Bug on Lucas Pettersson (updated manually)

	-	Create Employee-Subclass
	-	Handle removed items
	-	Write actual diff to QShot
	-	Verify type on normalizing to '' (check model defaults?)
	-	On delete, set retired to 1
	-	Rollbar
	- 	Is the stuff in QFM_USER_MAP enough to create a new user?
		What should i use for Code?
		QFM_COMPUTER_MAP yes
"""

def prettify_primary_owner_name(name):
	'Prettify "QVISTEN\\William.Ashurst" -> "William Ashurst" '
	if name.startswith("QVISTEN\\"):
		return name.replace("QVISTEN\\", "").replace(".", " ").title()
	return name

def prettify_phone(phone):
	assert type(phone) in (int, long) or phone == ''
	return str(phone)


QFM_COMPUTER_PRETTIFY = {
	"description": prettify_primary_owner_name
}

QFM_USER_PRETTIFY = {
	"phone": prettify_phone
}

# Map (fm_key, qshot_key)
QFM_COMPUTER_MAP = (
	("name", "code"),
	("name", "name"),
	("description", "primary_owner_name"), # prettify
	("ip", "ip_address"),
	("location", "location"),
	("cpu", "processor_type"),
	("ram", "human_readable_memory"),
	("note", "fm_note"),
	("gpu", "gpu"),
	("os", "os")
	)

QFM_USER_MAP = (
	("status", None),					# used internally
	("firstname", "firstname"),
	("middlename", "middlename"),
	("lastname", "lastname"),
	("shortname", "fm_shortname"),
	("nickname", "fm_nickname"),
	#("phone", "phone"),				# phones are INT in filemaker. The prettify fixes it, but that's an FM bug
	)


class SQLCredentials:
	if TEST_DATABASE:
		from qshot.sql.database import DATABASE_SETTINGS
		ip = DATABASE_SETTINGS['mysql_hostname']
		user = DATABASE_SETTINGS['mysql_user']
		pw = DATABASE_SETTINGS['mysql_password']
		db = 'qshot4_dev'
	else:
		ip = "10.40.10.1"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = "qa_filemaker"


def fm_sql_connect():
	cred = SQLCredentials
	return sql.connect(cred.ip, cred.user, cred.pw, cred.db, use_unicode=True, charset="utf8")

class Diff:
	def __init__(self, syncer):
		self.changes = []

	def add_change(self, key, new_value, old_value):
		assert new_value is not None
		assert new_value != old_value
		self.changes.append((key, new_value, old_value))

	def empty(self):
		return len(self.changes) == 0

	def to_dict(self):
		return { key: new_value for key, new_value, old_value in self.changes }

class FMEntry:
	"""Common code for processing instances in a database.
	Type-specific stuff should go into the self.syncer-class"""
	def __init__(self, syncer, fmdata):
		self.syncer = syncer
		self.fmdata = fmdata
		self.fm_id = self.get_fm("id")
		# Fetch from QShot
		QModel = self.syncer.QModel
		res = QModel.find(QModel.fm==self.fm_id, precommit=False) # Precommit to avoid writes without .commit
		# We only expect a single result
		# Turn the result into None or actual results
		assert len(res) < 2, "Multiple entries with the same FileMaker ID"
		self.exists = len(res) == 1
		if len(res) == 1:
			self.qentry = res[0]
		else:
			self.qentry = None
		# Check status of entry
		self.invalid = False
		self.deactivate = False
		if syncer.has_status:
			status = self.get_fm("status")
			if status in ["", None]:
				self.invalid = True
			elif status == "Deactivated":
				self.deactivate = True
			self.status = status

	def get_fm(self, fmkey):
		idx = self.syncer.index_table[fmkey]
		return self.fmdata[idx]

	def diff(self):
		create = False
		messages = []
		if not self.exists:
			messages.append("Not in QShot: %s" % repr(self.fmdata))
			if self.invalid:
				messages.append("  Entry will be ignored")

			create = True
		else:
			messages.append("In Qshot:      %s" % repr(self.fmdata))
			if self.deactivate and self.qentry.active:
				messages.append("  Entry will be deactivated")
			if self.qentry.retired and not self.invalid:
				#qshot.report_message("Record FMID={} in {} is valid, but it is retired in qshot database.".format(self.fm_id, self.syncer.table), "warn")
				print('\n'.join(messages))
				messages.append("Record FMID={} in {} is valid, but it is retired in qshot database.".format(self.fm_id, self.syncer.table))
				return
			if self.invalid:
				#qshot.report_message("Record FMID={} in {} is invalid, but it is in in qshot database.".format(self.fm_id, self.syncer.table), "warn")
				print('\n'.join(messages))
				messages.append("Record FMID={} in {} is invalid, but it is in in qshot database.".format(self.fm_id, self.syncer.table))
				return

		if self.invalid:
			if VERBOSITY > 1:
				messages.append("  Invalid entry in FM")
				print('\n'.join(messages))
			return

		diff = self.diff_values()
		if diff and diff.to_dict().get("active") == 0:
			if VERBOSITY > 1:
				print("Ignore: %s (not activated in FileMaker)" % repr(self.fmdata))
			return

		if create:
			messages.append("  Entry will be created")
			print('\n'.join(messages))
			self.diff_values(echo=True) # just call method again to make it print
			self.qentry = self.syncer.create_new_record(self, diff)
			self.exists = True
			return
		assert self.exists

		if diff:
			print('\n'.join(messages))
			self.diff_values(echo=True) # just call method again to make it print
			self.syncer.update_record(self, diff)
		elif len(messages)>1 or VERBOSITY > 2:
			print('\n'.join(messages))


	def diff_values(self, echo=False):
		#assert self.exists
		diff = Diff(self.syncer)
		self.syncer.model_specific_diff(self, diff)
		for fmkey, qkey in self.syncer.qfm_map:
			if not qkey:
				continue
			# Temp shithack:
			if qkey=='primary_owner_name' and 'right' in self.qentry.tagstr:
				return None
			# First get FileMaker value
			idx = self.syncer.index_table[fmkey]
			fmvalue = self.fmdata[idx]
			# Then get QShot value
			if self.qentry:
				qvalue = getattr(self.qentry, qkey, None)
			else:
				qvalue = None
			# Check if it has changed
			if unicode(fmvalue) == unicode(qvalue):
				pass				# No change
			else:
				diff.add_change(key = qkey, new_value = fmvalue, old_value = qvalue)
		if diff.empty():
			return None
		if echo:
			for qkey, fmvalue, qvalue in diff.changes:
					print("  {:30}  FM: {:50} QS: {:50}".format(qkey, repr(fmvalue), qvalue))
		return diff

class FMSyncBase:
	"""Abstract sync helper for FM to SQL sync"""
	qfm_map = None
	qfm_prettify = None
	table = None
	qmodel = None
	index_table = {}
	has_status = False

	def __init__(self):
		assert self.qfm_map is not None
		assert self.qfm_prettify is not None
		assert self.table is not None
		assert self.QModel is not None
		for idx, key in enumerate(self.unique_fm_keys()):
			self.index_table[key] = idx

	def unique_fm_keys(self):
		"Return all keys we used in FM"
		keys = ["id"]
		for fm, q in self.qfm_map:
			if fm in keys:
				continue
			keys.append(fm)
		return keys

	def q_keys(self):
		"Return all keys we use in QShot"
		return [x[1] for x in self.qfm_map if x[1]]

	def _get_all_sql_stmt(self):
		"Get SQL statements to get all entries"
		keys = self.unique_fm_keys()
		stmt = "SELECT {} FROM {}".format(', '.join(keys), self.table)
		return stmt

	def get_all(self):
		"""Fetch everything in the FM table and wrap it.
		Returns the results and no further processing should be done to the values"""
		results = None
		with fm_sql_connect() as cur:
			cur.execute(self._get_all_sql_stmt())
			results = cur.fetchall()
		assert len(results) > 0, "Standard fetch returned no results"
		# Normalize
		l = []
		for row in results:
			row = list(row)
			# Coonvert None to ''
			for n, value in enumerate(row):
				if value == None:
					row[n] = ''
			l.append(row)
		results = l
		# Prettify
		for fm_key, func in self.qfm_prettify.items():
			if not fm_key in self.unique_fm_keys():
				continue
			fm_key_idx = self.unique_fm_keys().index(fm_key)
			for row in results:
				row[fm_key_idx] = func(row[fm_key_idx])
		return results

	def get_qshot_data(self, results):
		"""Get all qshot data for all results"""
		l = []
		for fmdata in results:
			entry = FMEntry(self, fmdata)
			l.append(entry)
		return l


	def self_test(self):
		"Test to verify the system works as intended"
		error = False
		# Check if QKeys is correct
		assert hasattr(self.QModel, "fm"), "Model must implement fm_id member"
		for name in self.q_keys():
			attr = getattr(self.QModel, name, None)
			if not attr:
				print("{}.{} not  found".format(self.QModel.__class__.__name__, name))
				error = True
			if error:
				raise NotImplemented, "Field(s) not found in qshot model"
		# Just test if select returns any values (and if keys are correct)
		results = self.get_all()
		# Test datawrapper
		l = self.get_qshot_data(results)
		for entry in l:
			entry.diff()
		if error:
			qshot.report_message('FM Sync self-test error on {}'.format(self.__class__.__name__), 'err')
			print("Errors found, quitting...")
			sys.exit(1)

	def update_record(self, fmentry, diff):
		diff_dict = diff.to_dict()
		record = fmentry.qentry
		if not DRY_RUN:
			if hasattr(record, "updated_by_str"):
				record.updated_by_str = FM_SYNC_SIGNATURE
			for k, v in diff_dict.items():
				setattr(record, k, v)
			record.add_to_session()
			record.commit()
		return record

	def create_new_record(self, fmentry, diff):
		diff_dict = diff.to_dict()
		new_record = self.QModel(fm=fmentry.fm_id)
		if not DRY_RUN:
			if hasattr(new_record, "created_by_str"):
				new_record.created_by_str = FM_SYNC_SIGNATURE
			for k, v in diff_dict.items():
				setattr(new_record, k, v)
			new_record.add_to_session()
			new_record.commit()
		return new_record

class ComputersSyncSpec(FMSyncBase):
	qfm_map = QFM_COMPUTER_MAP
	qfm_prettify = QFM_COMPUTER_PRETTIFY
	table = "qa_workstations"
	QModel = qmodel.Computer
	has_status = False

	def model_specific_diff(self, fmentry, diff):
		pass


DEBUG = True

class EmployeeSyncSpec(FMSyncBase):
	qfm_map = QFM_USER_MAP
	qfm_prettify = QFM_USER_PRETTIFY
	table = "qa_employees_safe"
	QModel = qmodel.User
	has_status = True

	def model_specific_diff(self, fmentry, diff):
		if fmentry.exists:
			old_value = fmentry.qentry.active
		else:
			old_value = None
		if fmentry.status == "Active":
			new_value = 1
		else:
			new_value = 0
		if old_value != new_value:
			diff.add_change(key = "active", new_value = new_value, old_value = None)

	def create_new_record(self, fmentry, diff):
		diff_dict = diff.to_dict()
		if diff_dict["active"] == 0:
			print("  User is not activated, skipping...")
			return
		if not DRY_RUN:
			new_record = qshot.api.user.create_user(
				firstname = fmentry.get_fm("firstname"),
				lastname = fmentry.get_fm("lastname"),
				fm = fmentry.fm_id
				)
			if hasattr(new_record, "created_by_str"):
				new_record.created_by_str = FM_SYNC_SIGNATURE
			for k, v in diff_dict.items():
				setattr(new_record, k, v)
			new_record.add_to_session()
			new_record.commit()
			return new_record


def global_self_test():
	assert prettify_primary_owner_name("QVISTEN\\diger.ost") == "Diger Ost"

def sync_emails():
	with fm_sql_connect() as cur:
		cur.execute('SELECT employees_id, username, emailwork FROM `qa_employees_join_services`'
					' WHERE services_id=20 AND emailwork IS NOT NULL')
		emails = cur.fetchall()
		emails = {x[0]: {'username': x[1], 'emailwork': x[2]} for x in emails}

	qs_users = qmodel.User.find(qmodel.User.fm is not None)

	changes = []
	for usr in qs_users:
		fmuser = emails.get(usr.fm)
		if fmuser:
			#if fmuser['emailwork'].split('@')[0] != usr.login:
			#	print(fmuser['emailwork'].split('@')[0], usr.login)
			if fmuser['emailwork'] != usr.email:
				print("{usr[shortname]:<20}{usr[email]:30} > {fmuser[emailwork]:<20}"
					  .format(**locals()))
				changes.append([usr, fmuser['emailwork'].replace(' ', '')])
	if changes and not DRY_RUN:
		for record, mail in changes:
			record.email = mail
		qmodel.User.commit()




def main(users=True, computers=True):
	sync_emails()
	global_self_test()
	if computers:
		sync1 = ComputersSyncSpec()
		sync1.self_test()
	if users:
		sync2 = EmployeeSyncSpec()
		sync2.self_test()
	#qshot.report_message("Test", "warn")

if __name__ == '__main__':
	print(__file__)
	main()