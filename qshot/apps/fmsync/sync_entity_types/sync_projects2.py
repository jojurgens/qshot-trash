#!/usr/bin/env python
# -*- coding: utf-8 -*-

# The original sync script was a bit... complicated.
# And incomplete. So here's a new one. Sorry


from __future__ import print_function, absolute_import
import os, sys, imp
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
import qshot.apps.fmsync.filemaker as fmdb

import MySQLdb
import MySQLdb.cursors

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

DRY_RUN = False

"""
aukrustdoku (151)
   fps: old: '25' - new: '24'

likefintsomfor (435)
   fps: old: '25' - new: '24'

togfolio (440)
   fps: old: '24' - new: '25'

2020_partnertrailer (119)
   fps: old: '25' - new: 'None'
"""

def match_projects(connection=None, test=True):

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

			if fm_value != qs_value:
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

	if changes:
		for (code, fm), columns in changes:
			print(u'\n%s (%i)' % (code, fm))
			for (fmcol, fmval), (qscol, qsval) in columns:
				print(u"   %s: old: '%s' - new: '%s'" % (fmcol, qsval, fmval))
	# raw_input do you wanna do shit
	print('-'*80)
	if changes and not DRY_RUN:
		for (code, fm), columns in changes:
			qs_entity = qs_synced_projects[fm]
			for (fmcol, fmval), (qscol, qsval) in columns:
				print(code, fmval)
				qs_entity.setattr(qscol, fmval)
				qs_entity.commit()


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
	if 1:
		##with MySQLdb.connect("10.40.10.1", "qa_filemaker_jo",
	    ##                 "j0k3RKhy10eEvpfinTE4rqsL", "qa_filemaker",
	    ##                 cursorclass=MySQLdb.cursors.DictCursor) as cursor:
		# Fetch all FileMaker projects
		querystr = ("SELECT p.*,"
					   " services.services_id, services.projects_id, services.note"
	                   "  FROM qa_projects AS p, qa_projects_join_services AS services"
	                   "  WHERE services.projects_id=p.id"
	                   "    AND services.services_id=17"
	                   "    AND services.status != 'disabled'")
		fm_projects = fmdb.execute_fm_query(querystr) # [p['code'] for p in fm_projects]

		# huh... cant get this join to work:
		"""
        # SELECT p.*, services.services_id, services.projects_id, services.note,
        #        empl.nickname AS `lineproducername`
        # FROM qa_projects AS p,
        #      qa_projects_join_services AS services
        # LEFT JOIN `qa_employees_safe` AS empl ON empl.id = p.lineproducer
        # WHERE services.projects_id=p.id
        #   AND services.services_id=17
        #   AND services.status != 'disabled'
		"""
		# No time to figure it out, so just do a separate query to get
		# the name of the lineproducer for each project
		employees = fmdb.execute_fm_query('SELECT id, nickname FROM qa_employees_safe')
		employees = {e['id']: e for e in employees}

		for prj in fm_projects:
			if prj['lineproducer']:
				employees[prj['lineproducer']]['nickname']
			else:
				prj['line_producer_name'] = ''

	return {prj['id']: prj for prj in fm_projects}

"""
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
##"""

if __name__ == '__main__':
	match_projects()
