# -*- coding: utf-8 -*-
from __future__ import print_function
import sys
reload(sys)
sys.setdefaultencoding('UTF8')
sys.path.append("C:\\code\\qshotdev\\qshot\\")
sys.path.append("C:\\qvisten_pipeline\\qshot_deploy\\packages\\qdebug\\")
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


Jo spørsmål

-	Hvordan large creds?
-	Slettede FM entries?
-	assigne og kreve commit (for å unngå halv-ferdige objekt)

CRAP:
user = User(firstname = firstname,
				lastname = lastname,
				name = name,
				code = code)
	user.add_to_session()
	user.commit()
"""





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

class SQLCredentials:
	ip = "10.40.10.1"
	user = "qa_filemaker_jo"
	pw = "j0k3RKhy10eEvpfinTE4rqsL"
	db = "qa_filemaker"


def normalize_value(value):
	if value == None:
		if isinstance(value, str):
			return ""

def fm_sql_connect():
	cred = SQLCredentials
	return sql.connect(cred.ip, cred.user, cred.pw, cred.db, use_unicode=True, charset="utf8")

class FMEntry:
	def __init__(self, syncer, fmdata):
		self.syncer = syncer
		self.fmdata = fmdata

		qmodel = self.syncer.qmodel
		idx = self.syncer.index_table["id"]
		res = qmodel.find(qmodel.fm==fmdata[idx])
		assert len(res) < 2, "Multiple entries with the same FileMaker ID"

		self.exists = len(res) == 1

		if len(res) == 1:
			self.qentry = res[0]
			#print(repr(res[0]).decode("utf8"))
		else:
			#print("Couldn't find", repr(fmdata))
			self.qentry = None

	def diff(self):
		if not self.exists:
			print("Not in QShot: ", repr(self.fmdata))
		else:
			print("In Qshot:     ", repr(self.fmdata))
		if self.exists:
			# Column by column
			has_diff = False
			for fmkey, qkey in self.syncer.qfm_map:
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
					print("{:30}  {:50} {:50}".format(qkey, fmvalue, qvalue))
					has_diff = True
			print()


class FMSyncBase:
	"""Abstract sync helper for FM to SQL sync"""
	qfm_map = None
	table = None
	qmodel = None
	index_table = {}

	def __init__(self):
		assert self.qfm_map is not None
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
		return [x[1] for x in self.qfm_map]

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
		for n, value in enumerate(results):
			if value == None:
				results[n] = ''
		return results

	def get_qshot_data(self, results):
		l = []
		for fmdata in results:
			entry = FMEntry(self, fmdata)
			l.append(entry)
		return l


	def self_test(self):
		"Test to verify the system works as intended"
		# Check if QKeys is correct
		for name in self.q_keys():
			attr = getattr(self.qmodel, name, None)
			if not attr:
				print("{}.{} not  found".format(self.qmodel.__class__.__name__, name))
		# Just test if select returns any values (and if keys are correct)		
		results = self.get_all()		
		# Test datawrapper
		l = self.get_qshot_data(results)
		for entry in l:
			entry.diff()


class ComputersSyncSpec(FMSyncBase):
	qfm_map = QFM_COMPUTER_MAP
	table = "qa_workstations"
	qmodel = qmodel.Computer


def main():
	sync = ComputersSyncSpec()
	sync.self_test()

if __name__ == '__main__':
	main()