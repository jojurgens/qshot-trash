#!/usr/bin/env python
# -*- coding: utf-8 -*-

# The original sync script was a bit... complicated.
# And incomplete. So here's a new one. Sorry


from __future__ import print_function, absolute_import
import os, sys, imp
from qshot.apps.fmsync.filemaker import execute_fm_query
from qshot.qsix import unicode
from qshot.qsix import reload

#from pprint import pprint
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

META = {
	"qvisten", "project", "ferie"
}
IGNORE = ['drama', 'reklame', 'etterarbeid', 'totalt']

MANUAL_MAP = {
    "ving_cg_aassets": "ving_cg_asset",
    "aukrust_accelleratoren": "accellerator"
}

MAPPING = {
	#('name', 'name'),
	('state', 'status'),
	#('fps', 'fps'),
	#('year', 'year'),
	#('line_producer_name', 'crew_production_manager')
}

DRY_RUN = True

def match(connection=None, test=True):
	qs_synced_entities, qs_orphan_entities = _fetch_qs_entities()
	fm_rows = _fetch_fm_data()

	# Look for fm projects with no qs equivalent
	fm_orphans, fm_matches = [], []
	for fm_row in fm_rows.values():
		if fm_row['id'] in qs_synced_entities:
			fm_matches.append([fm_row,
							   qs_synced_entities[fm_row['id']]])
		elif fm_row['code'] not in IGNORE:
			fm_orphans.append(fm_row)

	if fm_orphans:
		print('Qore Orphans:')
		for fm_row in fm_orphans:
			print(u'{id}: {name}/{code}'.format(**fm_row))

	changes = []
	for fm_row, qs_ent in fm_matches:
		entity_changes = []
		for fmcol, qscol in MAPPING:
			fm_value = fm_row[fmcol]
			qs_value = qs_ent[qscol]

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

		if fm_row['res_width'] and fm_row['res_height']:
			res = '{res_width}x{res_height}'.format(**fm_row)
			if qs_ent.resolution and res != qs_ent.resolution:
				##if VERBOSITY>1:
				print('resolution mismatch - %s fm/qs: %s/%s' % (qs_ent.code, res, qs_ent.resolution))
			elif res != qs_ent.resolution:
				##if VERBOSITY>1:
				print('set resolution on %s - fm/qs: %s/%s' % (qs_ent.code, res, qs_ent.fps))
				##project_entry['resolution'] = res

		if entity_changes:
			changes.append([(qs_ent['code'], fm_row['id']), entity_changes])

	if changes:
		for (code, fm), columns in changes:
			print(u'\n%s (%i)' % (code, fm))
			for (fmcol, fmval), (qscol, qsval) in columns:
				print(u"   %s: old: '%s' - new: '%s'" % (fmcol, qsval, fmval))
	# raw_input do you wanna do shit
	print('-'*80)
	if changes and not DRY_RUN:
		for (code, fm), columns in changes:
			qs_entity = qs_synced_entities[fm]
			for (fmcol, fmval), (qscol, qsval) in columns:
				print(code, fmval)
				qs_entity.setattr(qscol, fmval)
				qs_entity.commit()


def _fetch_qs_entities():
	qs_entities_all = api.find('Project')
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
	# Fetch all FileMaker projects
	"""
	# huh... cant get this join to work
	SELECT p.*, services.services_id, services.projects_id, services.note,
		   empl.nickname AS `lineproducername`
	FROM qa_projects AS p,
		 qa_projects_join_services AS services
	LEFT JOIN `qa_employees_safe` AS empl ON empl.id = p.lineproducer
	WHERE services.projects_id=p.id
	  AND services.services_id=17
	  AND services.status != 'disabled'
	"""
	querystr = ("SELECT p.*,"
				   " services.services_id, services.projects_id, services.note"
				   "  FROM qa_projects AS p, qa_projects_join_services AS services"
				   "  WHERE services.projects_id=p.id"
				   "    AND services.services_id=17"
				   "    AND services.status != 'disabled'")
	fm_rows = execute_fm_query(querystr)

	# Couldnt get join query to work here cause im stupid,
	# and this isnt the time to be smart
	employees_result = execute_fm_query('SELECT id, nickname FROM qa_employees_safe')
	employees = {e['id']: e for e in employees_result}

	# Enough with all that fancy mapping and relational queries. All we need
	# is the correct name for the line producer, so just hard code it
	for prj in fm_rows:
		if prj['lineproducer']:
			prj['line_producer_name'] =  employees[prj['lineproducer']]['nickname']
		else:
			prj['line_producer_name'] = ''

	return {prj['id']: prj for prj in fm_rows}

##			if len(qproj) == 0 and prj['mailgroup']:
##				source = "mailgroup"
##				mailgroup = prj['mailgroup'].split('@')[0]
##				qproj = qmodel.Project.find(qmodel.Project.code==mailgroup)
##			if len(qproj) == 0:
##				source = "2020-hack"
##				new_code = "2020_"+(code or '')
##				qproj = qmodel.Project.find(qmodel.Project.code==new_code)
##			assert len(qproj) <= 1
##
##			if len(qproj) == 0:
##				source = "meta" if code in META else "failed"
##				create.append(prj)
##				info = "{:6} {:6} {:20} {:10}".format("Create", prj['id'], prj['code'], source)
##			else:
##				qproj = qproj[0]
##
##				project_entry = {'qs_project': qproj}
##				for qs_column, value in [('fm', prj['id']),
##											('fps', prj['fps']),
##											]:
##					if qproj[qs_column] != value:
##						project_entry[qs_column] = value
##
##				if prj['res_width'] and prj['res_height']:
##					res = '{res_width}x{res_height}'.format(**prj)
##					if res != qproj.resolution:
##						project_entry['resolution'] = res
##
## 				if len(project_entry) > 1:
##					updates.append(project_entry)
##					update_columns = [k for k in project_entry if k!='qs_project']
##					info = "{:6} {:6} {:20} {:10} {:20} {}".format('Update', prj['id'], prj['code'],
##						                                            source, qproj.code, qproj.name)
##					info = '{} ({})'.format(info, ', '.join(update_columns))
##					report['update'].append(info)
##
##				else:
##					info = "{:6} {:6} {:20} {:10} {:20} {}".format('None', prj['id'], prj['code'],
##						                                            source, qproj.code, qproj.name)
##
##
##				#qproj = qproj[0]
##				#qcode = qproj.code
##				#qname = qproj.name
##				#if not test:
##				#	# ACTUALLY WRITE TO QSHOT
##				#	pass
##			#if qproj:
##			#print("{:6} {:20} {:10} {:20} {}".format(prj['id'], prj['code'], source, qcode, qname))
##			print(info)
##	#qmodel.Project.commit()
##	#connection.close()
##
if __name__ == '__main__':
	match()
