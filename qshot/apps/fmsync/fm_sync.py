# -*- coding: utf-8 -*-
from __future__ import print_function
import os
import sys
reload(sys)
sys.setdefaultencoding('UTF8')
"""
sys.path.append("C:\\code\\qshot-dev\\qshot\\")
sys.path.append("C:\\qvisten_pipeline\\qshot_deploy\\packages\\qdebug\\")
"""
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


""" 

TODO:


	-	Create Employee-Subclass
	-	Create NEW QShot entry
	-	Handle removed items
	-	Write actual diff to QShot
	-	Verify type on normalizing to '' (check model defaults?)
	-	On delete, set retired to 1
	-	Rollbar
	- 	Is the stuff in eg QFM_COMPUTER_MAP and QFM_USER_MAP enough to create a new user?


MEMOCODE:
user = User(firstname = firstname,
				lastname = lastname,
				name = name,
				code = code)
user.add_to_session()
user.commit()


try:
    blablabla()
except:
    qshot.report?exception()	
"""

def prettify_primary_owner_name(name):
	'Prettify "QVISTEN\\William.Ashurst" -> "William Ashurst" '
	if name.startswith("QVISTEN\\"):
		return name.replace("QVISTEN\\", "").replace(".", " ").title()
	return name


QFM_COMPUTER_PRETTIFY = {
	"description": prettify_primary_owner_name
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
	("middlename", "middlename"),
	("shortname", "fm_shortname"),
	("nickname", "fm_nickname"),
	)


class SQLCredentials:
	ip = "10.40.10.1"
	user = "qa_filemaker_jo"
	pw = "j0k3RKhy10eEvpfinTE4rqsL"
	db = "qa_filemaker"


def fm_sql_connect():
	cred = SQLCredentials
	return sql.connect(cred.ip, cred.user, cred.pw, cred.db, use_unicode=True, charset="utf8")

class FMEntry:
	def __init__(self, syncer, fmdata):
		self.syncer = syncer
		self.fmdata = fmdata
		self.fm_id = self.get_fm("id")
		# Fetch from QShot
		qmodel = self.syncer.qmodel
		res = qmodel.find(qmodel.fm==self.fm_id)
		assert len(res) < 2, "Multiple entries with the same FileMaker ID"

		self.exists = len(res) == 1

		if len(res) == 1:
			self.qentry = res[0]
			#print(repr(res[0]).decode("utf8"))
		else:
			#print("Couldn't find", repr(fmdata))
			self.qentry = None

		self.invalid = False
		self.deactivate = False
		if syncer.has_status:
			status = self.get_fm("status")
			if status in ["", None]:
				self.invalid = True
			elif status == "Deactivated":
				self.deactivate = True

	def get_fm(self, fmkey):
		idx = self.syncer.index_table[fmkey]
		return self.fmdata[idx]

	def diff(self):
		if not self.exists:
			print("Not in QShot: ", repr(self.fmdata))
			if not self.invalid:
				print("  Entry will be created")
		else:
			print("In Qshot:     ", repr(self.fmdata))
			if self.deactivate and self.qentry.active:
				print("  Entry will be deactivated")
			if self.qentry.retired and not self.invalid:
				qshot.report_message("Record FMID={} in {} is valid, but it is retired in qshot database.".format(self.fm_id, self.syncer.table), "warn")
			if self.invalid:
				qshot.report_message("Record FMID={} in {} is invalid, but it is in in qshot database.".format(self.fm_id, self.syncer.table), "warn")
				#print("")
		if self.invalid:
			print("  Invalid entry")

		if self.exists:
			# Column by column
			has_diff = False
			for fmkey, qkey in self.syncer.qfm_map:
				if not qkey:
					continue
				# First get FileMaker value
				idx = self.syncer.index_table[fmkey]
				fmvalue = self.fmdata[idx]
				# Then get QShot value
				qvalue = getattr(self.qentry, qkey, None)
				#print(repr(qvalue))
				if unicode(fmvalue) == unicode(qvalue):
					#print("{:30}  ==============================================================================".format(qkey))
					pass
				else:
					print("  {:30}  FM: {:50} QS: {:50}".format(qkey, fmvalue, qvalue))
					has_diff = True
		print()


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
		assert self.qmodel is not None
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
		"Fetch everything in the FM table and wrap it"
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
			fm_key_idx = self.unique_fm_keys().index(fm_key)
			for row in results:
				row[fm_key_idx] = func(row[fm_key_idx])
		return results

	def get_qshot_data(self, results):
		l = []
		for fmdata in results:
			entry = FMEntry(self, fmdata)
			l.append(entry)
		return l


	def self_test(self):
		"Test to verify the system works as intended"
		error = False
		# Check if QKeys is correct
		for name in self.q_keys():
			attr = getattr(self.qmodel, name, None)
			if not attr:
				print("{}.{} not  found".format(self.qmodel.__class__.__name__, name))
				error = True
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


class ComputersSyncSpec(FMSyncBase):
	qfm_map = QFM_COMPUTER_MAP
	qfm_prettify = QFM_COMPUTER_PRETTIFY
	table = "qa_workstations"
	qmodel = qmodel.Computer

class EmployeeSyncSpec(FMSyncBase):
	qfm_map = QFM_USER_MAP
	qfm_prettify = {}  # No prettify
	table = "qa_employees_safe"
	qmodel = qmodel.User
	has_status = True

def global_self_test():
	assert prettify_primary_owner_name("QVISTEN\\diger.ost") == "Diger Ost"


def main():
	global_self_test()
	sync = ComputersSyncSpec()
	#qshot.report_message("Test", "warn")
	#sync = EmployeeSyncSpec()
	sync.self_test()

if __name__ == '__main__':
	main()