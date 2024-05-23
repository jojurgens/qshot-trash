#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import print_function
from qshot.qsix import unicode
from qshot.qsix import reload
"""

TODO: Svein otto Vesteng

"""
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
from pprint import pprint as pp

KNOWN_MISSING = [
	"Andreas Aanerud",
	"Silje Rekk",
	"Aleksandra Stenkjaer",
	"Anne Vollstad",
	"Benjamin Bruheim",
	'Fredrik Kiosterud',
	"Hans-Kristian Lund",
	"Heidi T. Sandberg",
	"Inna Hansen",
	"Johannes Gustafsson",
	"Simen Malmo",
	"Stian Tveiten",
	"Vilde Ostby",
	'Aashild Ramborg',
	'Hilde-Marie D. Sorensen',
	'Arnt C. Scheele',
	'Simen Mustvedt',
	# , ,    
	#"Svein Otto Vesteng", ,    
	# 
]

META = [
	"admin ", "Production Test", None, "artist test", "supervisors.test",
	'Testulf Gundersen', 'Otmar Kramis'
]

MANUAL_MAP = {
	"Gregor Weiss": "Gregor Weiß"
}

NOTES = [
	"User 'admin ' has a space in it",
]
def main(test = False):
	with sql.connect("10.40.10.1", "qa_filemaker_jo", "j0k3RKhy10eEvpfinTE4rqsL", "qa_filemaker") as cur:
		cur.execute("SELECT id, shortname, emailwork, firstname, lastname, nickname, status FROM qa_employees_safe")
		l = cur.fetchall()
		#pp(l)

		print("{:4} {:30} {:15} {:30}".format("ID", "FM Name", "Method", "QShot Name"))
		for id, name, email, firstname, lastname, nickname, status in l:
			if (status == None):
				print("skip", name)
				continue
			if name:
				name = name.decode("cp1252")
			if firstname:
				firstname = firstname.decode("cp1252")
			if lastname:
				lastname = lastname.decode("cp1252")
			if nickname:
				nickname = nickname.decode("cp1252")
			fmname = name
			source = "name"
			qcode = ""
			if name in MANUAL_MAP:
				source = "manual"
				name = MANUAL_MAP[name].encode("utf8")
			res = qmodel.User.find(qmodel.User.name==name)
			if not res and name:
				source = "ae"
				res = qmodel.User.find(qmodel.User.name==name.replace('æ', "ae"))
			if not res:
				source = "email"
				res = qmodel.User.find(qmodel.User.email==email)
			if not res and firstname and lastname:
				source = "login"
				res = qmodel.User.find(qmodel.User.login==firstname.encode("utf8")+"."+lastname.encode("utf8"))
			if not res:
				source = "first_last_name"
				res = qmodel.User.find(qmodel.User.firstname==firstname)
				res = [x for x in res if x.lastname==lastname]
			if not res:
				source = "short_last_name"
				res = qmodel.User.find(qmodel.User.shortname==firstname)
				res = [x for x in res if x.lastname==lastname]
			assert len(res) <= 1
			if len(res) == 0:
				res = None
				source = "failed"
				if name in KNOWN_MISSING:
					source = "known_missing"
				if name in META:
					source = "meta/invalid"
			else:
				res = res[0]
				qcode = res.name
			if 1 or source == "failed":
				print("{:4} {:30} {:15} {:30}".format(id, unicode(fmname).encode("utf8"), source, qcode))
			if not test and res:
				# ACTUALLY WRITE TO QSHOT
				if not res.fm:
					#print("{:4} {:30} {:15} {:30}".format(id, unicode(fmname).encode("utf8"), source, qcode))
					res.fm_shortname = name
					res.fm_nickname = nickname
					res.fm = id
					res.commit()
	print("Notes:\n" + '\n'.join(NOTES))

if __name__ == '__main__':
	main()
