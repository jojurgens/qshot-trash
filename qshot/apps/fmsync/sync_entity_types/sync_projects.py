#!/usr/bin/env python
# -*- coding: utf-8 -*-

# The original sync script was a bit... complicated.
# And incomplete. So here's a new one. Sorry


from __future__ import print_function, absolute_import

import os, sys, imp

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
from qshot.apps.fmsync.filemaker import execute_fm_query
import qshot.apps.fmsync.filemaker as fmdb
from qshot.qsix import unicode, reload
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
	#('state', 'status'),
	('brand', 'brand'),
	('campaign', 'campaign'),
	#('fps', 'fps'),
	#('year', 'year'),
	#('line_producer_name', 'crew_production_manager')
}

DRY_RUN = False
ILLEGAL_CHARS = (u'æ', u'ø', u'å', ' ', '-')

def match_projects(connection=None):

	# qs_synced_projects: dict of Qshot projects where we can find a matching
	#                     Filemaker project (keyed by Filemaker id)
	# qs_orphan_projects: list of Qshot projects with no Filemaker id defined
	qs_synced_projects, qs_orphan_projects = _fetch_qs_projects()

	# Get all Qore projects
	fm_projects = _fetch_fm_projects()

	# Look for fm projects with no qs equivalent
	fm_orphans, fm_matches = [], []
	for fprj in fm_projects.values():
		if fprj['id'] in qs_synced_projects:
			fm_matches.append([fprj,
							   qs_synced_projects[fprj['id']]])
		elif fprj['code'] not in IGNORE:
			fm_orphans.append(fprj)

	if fm_orphans:
		print('Qore Orphans:')
		for fprj in fm_orphans:
			print(u'    {id}: {name}/{code}'.format(**fprj))

	changes = []
	for fprj, qprj in fm_matches:
		prjchanges = []
		for fmcol, qscol in MAPPING:
			fm_value = fprj[fmcol]
			qs_value = qprj[qscol]

			if fmcol=='name':
				try:
					unicode(fm_value)
				except:
					continue

			if fm_value and fm_value != qs_value:
				prjchanges.append((
					[fmcol, fm_value],
					[qscol, qs_value],
				))

		if fprj['res_width'] and fprj['res_height']:
			res = '{res_width}x{res_height}'.format(**fprj)
			if qprj.resolution and res != qprj.resolution:
				#if VERBOSITY>1:
				print('resolution mismatch - %s fm/qs: %s/%s' % (qprj.code, res, qprj.resolution))
			elif res != qprj.resolution:
				#if VERBOSITY>1:
				print('set resolution on %s - fm/qs: %s/%s' % (qprj.code, res, qprj.fps))
				#project_entry['resolution'] = res
		if prjchanges:
			changes.append([(qprj['code'], fprj['id']), prjchanges])

	changes2 = []
	if changes:
		for (code, fm), columns in changes:
			print(u'\n%s (%i)' % (code, fm))
			for (fmcol, fm_value), (qscol, qs_value) in columns:
				if fm_value=='Archive':
					continue
				if fmcol=='state' and qs_value=='Done' and fm_value!='Done':
					print(u"   SKIP %s: old: '%s' - new: '%s'" % (fmcol, qs_value, fm_value))
				else:
					if any([x in fm_value.lower() for x in ILLEGAL_CHARS]):
						print(u'No føkking way!')
					else:
						print(u"   %s: old: '%s' - new: '%s'" % (fmcol, qs_value, fm_value))
						changes2.append(((code, fm), columns))
	# raw_input do you wanna do shit
	print('-'*80)
	if changes2 and not DRY_RUN:
		for (code, fm), columns in changes2:
			qs_entity = qs_synced_projects[fm]
			for (fmcol, fmval), (qscol, qsval) in columns:
				if qscol in ('code', 'path_root', 'path_unc'):
					if any([x in fmval.lower() for x in ILLEGAL_CHARS]):
						raise RuntimeError('No føkking way!')
				print('set', code, fmval)
				qs_entity.setattr(qscol, fmval)
		qs_entity.commit()
	return changes, fm_orphans


def _fetch_qs_projects():
	"""
	Get a dict of Qshot/Filemaker project matches, as well as a list of QShot
	projects without any FileMaker match. This is done by checking if the
	``fm`` value (primary key on corresponding project entry in Filemaker/Qore)
	is set. Dict of matches is keyed by Filemaker id.
	"""
	qs_projects = api.find('Project')
	qs_synced_projects = {}
	qs_orphan_projects = []
	for prj in qs_projects:
		fm_id = prj.fm
		if fm_id:
			if prj.fm in qs_synced_projects:
				raise Exception('Duplicate fm id: %i' % fm_id)
			qs_synced_projects[fm_id] = prj
		else:
			qs_orphan_projects.append(prj)
	return qs_synced_projects, qs_orphan_projects

def _fetch_fm_projects():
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
				   "    AND services.services_id=17")

	#			   "    AND services.status != 'disabled'"
	fm_projects = execute_fm_query(querystr)

	# Couldnt get join query to work here cause im stupid,
	# and this isnt the time to be smart
	employees = fmdb.execute_fm_query('SELECT id, nickname FROM qa_employees_safe')
	employees = {e['id']: e for e in employees}

	# Enough with all that fancy mapping and relational queries. All we need
	# is the correct name for the line producer, so just hard code it
	for fprj in fm_projects:
		if fprj['lineproducer']:
			fprj['line_producer_name'] = employees[fprj['lineproducer']]['nickname']
		else:
			fprj['line_producer_name'] = ''

	return {fprj['id']: fprj for fprj in fm_projects}

MAPPING2 = [
	('code', 'code'),
	('name', 'name'),
	('brand', 'brand'),
	('created', 'created_at'),
	('startdate', 'start_date'),
	('enddate', 'due_date'),
	('campaign', 'campaign'),
	('fps', 'fps'),
	('id', 'fm'),
	('year', 'year'),
	('technique', 'technique'),
	('path', 'path_root'),
	('description', 'description'),
]


def create_projects(fm_projects):
	new_projects = []
	for fmprj in fm_projects:
		data = {}
		for fmcol, qscol in MAPPING2:
			data[qscol] = fmprj[fmcol]
		data['qshot'] = False
		data['tag_str'] = 'fmsync'
		data['project_type'] = 'qore3'
		import pprint
		pprint.pprint(data)
		print('-'*80)
		prj = api.create_project(**data)
		new_projects.append(prj)
	return new_projects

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
	changes, fm_orphans = match_projects()
	create_projects(fm_orphans)

