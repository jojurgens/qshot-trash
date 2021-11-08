#!/usr/bin/env python
# -*- coding: utf-8 -*-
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
import qshot.sql.model as qmodel

import MySQLdb
import MySQLdb.cursors
import fm_sync

META = {
    "qvisten", "project", "ferie"
}
IGNORE = ['project']

MANUAL_MAP = {
    "ving_cg_assets": "ving_cg_asset",
    "aukrust_accelleratoren": "accellerator"
}
DRY_RUN = False
VERBOSITY = 1

REPORT_TPL = '{:>6}   {:25} {:10} {:25}'

def match_projects(connection=None, test=True):
	updates, create = [], []
	report = {'failed': [], 'update': [], 'match': [], 'missing': []}

	with MySQLdb.connect("10.40.10.1", "qa_filemaker_jo",
	                     "j0k3RKhy10eEvpfinTE4rqsL", "qa_filemaker",
	                     cursorclass=MySQLdb.cursors.DictCursor) as cursor:
		#cursor = connection.cursor()
		cursor.execute("SELECT p.*, services.services_id, services.projects_id, services.note"
	                   "  FROM qa_projects AS p, qa_projects_join_services AS services"
	                   "  WHERE services.projects_id=p.id"
	                   "    AND services.services_id=17"
	                   "    AND services.status != 'disabled'")
		projects = cursor.fetchall()

		for prj in projects:
			if prj['code'] in IGNORE:
				continue
			#qproj = qmodel.Project.find(qmodel.Project.code==code or qmodel.Project.code==campaign)
			code = prj['code'] or ''
			source = "code"

			qproj = qmodel.Project.find(qmodel.Project.code==code)
			if len(qproj) == 0 and MANUAL_MAP.has_key(code):
				source = "manual_map"
				qproj = qmodel.Project.find(qmodel.Project.code==MANUAL_MAP[code])
			if len(qproj) == 0 and prj['campaign']:
				source = "campaign"
				qproj = qmodel.Project.find(qmodel.Project.code==prj['campaign'])
			if len(qproj) == 0 and prj['mailgroup']:
				source = "mailgroup"
				mailgroup = prj['mailgroup'].split('@')[0]
				qproj = qmodel.Project.find(qmodel.Project.code==mailgroup)
			if len(qproj) == 0:
				source = "2020-hack"
				new_code = "2020_"+(code or '')
				qproj = qmodel.Project.find(qmodel.Project.code==new_code)
			assert len(qproj) <= 1

			if len(qproj) == 0:
				source = "meta" if code in META else "failed"
				create.append(prj)
				info = REPORT_TPL.format(prj['id'], prj['code'], source, '', '', '')
				report['missing'].append(info)
			else:
				qproj = qproj[0]

				project_entry = {'qshot_project': qproj}
				for qshot_column, value in [('fm', prj['id']),
											#('fps', prj['fps']),
											]:
					if qproj[qshot_column] != value:
						#if qshot_column == 'fps' and not value:
						#	# Some project are missig fps in Filenaker bur do have it in Qshot
						#	# Don't overwrite these
						#	print('%s Qshot fps: ' % (qproj.code, qproj.fps))
						#else:
						project_entry[qshot_column] = value

				if qproj.fps and qproj.fps != prj['fps']:
					if VERBOSITY>1:
						print('fps mismatch on %s - fm/qs: %s/%s' % (qproj.code, prj['fps'], qproj.fps))
				elif prj['fps'] != qproj.fps:
					if VERBOSITY>1:
						print('update fps on %s - fm/qs: %s/%s' % (qproj.code, prj['fps'], qproj.fps))
					project_entry['fps'] = prj['fps']


				if prj['res_width'] and prj['res_height']:
					res = '{res_width}x{res_height}'.format(**prj)
					if qproj.resolution and res != qproj.resolution:
						if VERBOSITY>1:
							print('resolution mismatch - %s fm/qs: %s/%s' % (qproj.code, res, qproj.resolution))
					elif res != qproj.resolution:
						if VERBOSITY>1:
							print('update resolution on %s - fm/qs: %s/%s' % (qproj.code, res, qproj.fps))
						project_entry['resolution'] = res

				if len(project_entry) > 1:
					updates.append(project_entry)
					update_columns = [k for k in project_entry if k!='qshot_project']
					info = REPORT_TPL.format(prj['id'], prj['code'],
					                         source, qproj.code, qproj.name)
					info = '{} ({})'.format(info, ', '.join(update_columns))
					report['update'].append(info)
				else:
					info = REPORT_TPL.format(prj['id'], prj['code'],
					                         source, qproj.code, qproj.name, '')
					report['match'].append(info)
	return create, updates, report

def report(data, verbosity=2, html=False):
	text = []
	b, bb = ('<b>', '</b>') if html else ('', '')
	header = (b+REPORT_TPL+bb).format("ID", "FM Name", "Method", "QShot Name")

	if verbosity > 1 and data['match']:
		text.append('{}Found {} identical projects{}'.format(b, len(data['match']), bb))
		text.append(header)
		text.extend(data['match'])

	if data['update']:
		text.append('')
		text.append('{}Update {} projects{}'.format(b, len(data['update']), bb))
		text.append(header)
		text.extend(data['update'])

	if data['missing']:
		text.append('')
		text.append('{}Create {} projects{}'.format(b, len(data['missing']), bb))
		text.append(header)
		text.extend(data['missing'])
	return text

def update_projects(updates, dry_run=False):
	messages = []
	for entry in updates:
		project = entry.pop('qshot_project')
		for k, v in entry.items():
			messages.append('Set project({project[code]}).{k} = {v}{dry}'
							.format(dry=' DRY RUN' if dry_run else '', **locals()))
			print(messages[-1])
			if not dry_run:
				project[k] = v
			#add_activity('update', project, entry, dry_run)

	if not dry_run:
		qmodel.commit()
	return messages

def create_projects(create, dry_run):
	messages = []
	from qshot.api import create_project
	for prj in create:
		name = prj['name'].decode("cp1252").encode("utf8")
		qproject = create_project(code = prj['code'].lower(),
		                          name=name,
		                          type=prj['type'],
		                          fps=prj['fps'],
		                          technique=prj['technique'],
		                          commit=not DRY_RUN)
		messages.append('Created project {}{}'.format(qproject, ' DRY RUN' if dry_run else ''))
		print(messages[-1])
	return messages

def main():
	create, updates, reportdata = match_projects()
	printmessages = report(reportdata, 1)
	print('\n'.join(printmessages))

	messages = report(reportdata, VERBOSITY, True)

	if updates:
		messages.append('.'*100)
		print(messages[-1])
		messages.extend(
			update_projects(updates, dry_run=DRY_RUN))

	if create:
		messages.append('.'*100)
		print(messages[-1])
		messages.extend(
		    create_projects(create, dry_run=DRY_RUN))

	if updates or create:
		script = os.path.normpath(qshot.PACKAGE_ROOT + '/scripts/send_mail.py')
		html = '<pre>%s</pre>' % '<br>'.join(messages)
		command = (r'python %s jo@qvisten.no,jojurgens@gmail.com "fmsync project" "%s"'
				   % (script, html))
		os.system(command)


if __name__ == '__main__':
	main()