#!/usr/bin/env python
# -*- coding: utf-8 -*-

# The original sync script was a bit... complicated.
# And incomplete. So here's a new one. Sorry


from __future__ import print_function, absolute_import
import os, sys, imp
from qshot.qsix import unicode
from qshot.qsix import reload
from qshot.qsix import raw_input

#from pprint import pprint
if sys.version_info.major==2:
	reload(sys)
	sys.setdefaultencoding('UTF8')

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

import qshot
from qshot import api
import qshot.sql.model as qmodel
from qshot.apps.fmsync.filemaker import execute_fm_query

import MySQLdb
import MySQLdb.cursors

META = {
	"qvisten", "project", "ferie"
}
IGNORE = [
	'admin', 'admin ', 'Demo', 'Testulf Gundersen', 'supervisors.test',
	'artist test', 'line.test', 'Timesats Testbruker', 'Gunnleik Rufsen', None,
	'Test Person 1', 'Test Midl. ansatt', 'Sam M. Hijazi', 'Fredrik Testings',
	'Jalle Janne']

MANUAL_MAP = {
    "ving_cg_aassets": "ving_cg_asset",
    "aukrust_accelleratoren": "accellerator"
}

MAPPING = (
	#("status", None),					# used internally
	("firstname", "firstname"),
	("middlename", "middlename"),
	("lastname", "lastname"),
	("shortname", "fm_shortname"),
	("nickname", "fm_nickname"),
	#("phone", "phone"),				# phones are INT in filemaker. The prettify fixes it, but that's an FM bug
	)

DRY_RUN = False


def _fetch_qs_entities():
	qs_entities_all = api.find('User')
	qs_synced_entities = {}
	qs_orphan_entities = []
	for prj in qs_entities_all:
		fm_id = prj.fm
		if fm_id:
			if prj.fm in qs_synced_entities:
				raise Exception('Duplicate fm id: %i' % fm_id)
			qs_synced_entities[fm_id] = prj
		else:
			qs_orphan_entities.append(prj)
	return qs_synced_entities, qs_orphan_entities

def _fetch_fm_data():
	# Fetch all FileMaker users
	"""
	# huh... cant get this join to work
	SELECT p.*, services.services_id, services.users_id, services.note,
		   empl.shortname AS `lineproducername`
	FROM qa_users AS p,
		 qa_users_join_services AS services
	LEFT JOIN `qa_employees_safe` AS empl ON empl.id = p.lineproducer
	WHERE services.users_id=p.id
	  AND services.services_id=17
	  AND services.status != 'disabled'
	"""
	querystr = ("SELECT * FROM qa_employees_safe")
	fm_rows = execute_fm_query(querystr)

	return {usr['id']: usr for usr in fm_rows}

def sync_qore_qshot_users(connection=None, test=True, interactive=False):
	qs_synced_entities, qs_orphan_entities = _fetch_qs_entities()
	fm_rows = _fetch_fm_data()

	# Look for fm users with no qs equivalent
	fm_orphans, fm_matches = [], []
	for fm_row in fm_rows.values():
		if fm_row['id'] in qs_synced_entities:
			fm_matches.append([fm_row,
							   qs_synced_entities[fm_row['id']]])
		elif fm_row['shortname'] not in IGNORE:
			fm_orphans.append(fm_row)

	changes = []
	for fm_row, qs_ent in fm_matches:
		entity_changes = []
		for fmcol, qscol in MAPPING:
			#fm_value = (fm_row[fmcol] or '').strip().replace('  ', ' ')
			fm_value = fm_row[fmcol]
			qs_value = qs_ent[qscol]

			if fm_value in ('', None) and qs_value in ('', None):
				continue

			if fmcol=='name':
				try:
					unicode(fm_value)
				except:
					continue

			if fm_value != qs_value:
				entity_changes.append((
					[fmcol, fm_value],
					[qscol, qs_value],
				))
		if entity_changes:
			changes.append([(qs_ent['code'], fm_row['id']), entity_changes])

	if changes:
		print('Updating existing users...')
		for (code, fm), columns in changes:
			print(u'\n%s (%i)' % (code, fm))
			for (fmcol, fm_value), (qscol, qs_value) in columns:
				print(u"   %s: old: '%s' - new: '%s'" % (qscol, qs_value, fm_value))

	print('-'*80)
	if changes and not DRY_RUN:
		if interactive:
			raw_input('Press Enter to apply the changes listed above, or close this window')
		for (code, fm), columns in changes:
			qs_entity = qs_synced_entities[fm]
			for (fmcol, fm_value), (qscol, qs_value) in columns:
				print("Update %s: %s = '%s'" % (code, qscol, fm_value))
				qs_entity.setattr(qscol, fm_value)
				qs_entity.commit()

	if fm_orphans:
		print('-'*80)
		print('The following users could not be found in Qshot:\n\t')
		for fm_row in fm_orphans:
			print(u'\t{id}: {shortname}'.format(**fm_row))
		print("""
If they do exist (remember to check for inactive and long gone users as well),
just add the FileMaker id listed above for each user. Otherwise, create the
users and then run this script again to update them with data from Filemaker""")

##			if not DRY_RUN:
##				new = qmodel.User(fm = fm_row['id'],
##								  shortname  = (fm_row['nickname'] or '').replace('  ', ' '),
##								  firstname  = (fm_row['firstname'] or '').replace('  ', ' '),
##								  middlename = (fm_row['middlename'] or '').replace('  ', ' '),
##								  lastname   = (fm_row['lastname'] or '').replace('  ', ' '),
##								  nickname   = (fm_row['fm_nickname'] or '').replace('  ', ' '))
##				new.add_to_session(commit=True)

run = sync_qore_qshot_users

if __name__ == '__main__':
	while 1:
		print('\n')
		sync_qore_qshot_users(interactive=True)
		raw_input('\nPress Enter to run again, or close this window')
