#!/usr/bin/python
# -*- coding: utf-8-*-
'''
todo: encoding error, sintel description Charges towards SM and her weapon swings down – SM catches it bluntly with his bare hand.
'''
import os, sys, time
import datetime as dt
sys.path.insert(0, r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts')
import apps.harvest.harvest as harvest

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


import qshot.sql.model as m

class HarvestSync(object):
	def __init__(self, cache=False, updated_since=None):
		self.harvest = harvest.Harvest()
		self._session = {}

	#def _get_harvest_records(self, what)

	@property
	def h_projects(self):
		if not self._session.get('h_projects'):
			data = self.harvest.get_projects()
			data = dict((h['id'],h) for h in data)
			self._session['h_projects'] = data
		return self._session['h_projects']


	@property
	def h_clients(self):
		if not self._session.get('h_clients'):
			data = self.harvest.get_clients()
			data = dict((h['id'],h) for h in data)
			self._session['h_clients'] = data
		return self._session['h_clients']

	@property
	def h_users(self):
		if not self._session.get('h_users'):
			data = self.harvest.get_people()
			data = dict((h['id'],h) for h in data)
			self._session['h_users'] = data
		return self._session['h_users']

	@property
	def q_projects(self):
		if not self._session.get('q_projects'):
			data = m.Project.query().all()
			entries = {'_orphans': {}}
			for p in data:
				if p.timetracker_id in (None, -1):
					entries['_orphans'][p.name] = p
				else:
					entries[p.timetracker_id] = p
			#dict((p.timetracker_id, p) for p in data)
			self._session['q_projects'] = entries
		return self._session['q_projects']
	#dict((p['name'],p) for p in self._session['h_projects'].values())

	@property
	def q_users(self):
		if not self._session.get('q_users'):
			data = m.User.query().all()
			data = dict((p.timetracker_id, p) for p in data)
			self._session['q_users'] = data
		return self._session['q_users']

	# --------------------------------------------------------------------------

	def sync_projects(self):

		new_from_harvest = {}
		whatever = {}
		new_projects = []

		for id, e in self.h_projects.items():
			if e['code'] in ('170','183','200','185','178', '182'):
				continue
			changed = False
			if e['notes'] in ('qshot_ignore', 'qshot:ignore'):
				continue

			if e['name'] in ('Drift', 'Oveting', 'Skattefunn', u'Fredrik Kiøsterud',
		                     u'FRAVÆR',
		                     u"(ikke bruk denne) Timene flyttes til 109a"):
				continue
			if e['name']==u"Solan & Ludvig - Jul i Flåklypa":
				e['name'] = 'solan'
			if e['name']==u"Herfra til Flåklypa":
				e['name'] = 'solan2'

			db_entity = self.q_projects.get(id)

			if not db_entity:
				print 'Qshot MISSING:',e['code'], e['id'], e['name']

			if not db_entity:
				from qshot.lib.helpers import str_safe
				db_entity = m.Project(
				    code = str_safe(e['name']),
				    name = e['name'],
				    timetracker_id = e['id'],
				    project_id = int(e['code'])

				)
				m.Project.session.add(db_entity)
				new_projects.append(db_entity)
				changed = True

##				if e['id'] in self.q_projects:
##					db_entity.timetracker_id = e['id']
##
##					try:
##						if e['code'] in ('109a', '109b'):
##							db_entity.project_id = 109
##						else:
##							db_entity.project_id = int(e['code'])
##					except Exception as err:
##						prinxt err

			if e['active'] and db_entity.status != 'Active':
				db_entity.status = 'Active'
				changed = True
			elif not e['active'] and db_entity.status=='Active':
				db_entity.status = 'Done'
				changed = True

			if not db_entity.year:
				if 'latest_record_at' in e:
					db_entity.year = e['latest_record_at'][:4]
					changed = True
				elif 'hint_latest_record_at' in e:
					db_entity.year = e['hint_latest_record_at'][:4]
					changed = True
	##			elif db_entity.status=='Active':
	##				prinxt 'DONE', db_entity
	##				db_entity.status = 'Done'


			client = self.h_clients.get(e['client_id'])
			if client:
				if client['name']!=db_entity.client:
					db_entity.client = client['name']
					changed = True

			if changed:
				changed
			elif m.Project.session.dirty:
				m.Project

##			else:
##				#if e['id'] in self.q_projects:
##				new_from_harvest[e['name']] = e
##				#else:
##				#	whatever[e['name']] = e
##
##			if new_from_harvest:
##				for prj in new_from_harvest:
##
##				raise Exception('new stuff')

		self.commit()

	def sync_users(self):
		whatever = {}
		for id, e in self.h_users.items():

			db_entity = self.q_users.get(id)

			if db_entity:
				if e['email'] in self.q_users:
					db_entity.timetracker_id = e['id']
					db_entity.firstname = e['first_name']
					db_entity.lastname  = e['last_name']
					db_entity.email     = e['email']
					db_entity.working   = e['is_active']

			else:
				whatever[e['email']] = e

##			if new_from_harvest:
##				raise Exception('new stuff')

		self.commit()

	def commit(self):
		m.Project.session.commit()

if __name__=='__main__':
	harvie = HarvestSync(cache=True)
	#harvie.sync_projects()
	harvie.sync_users()


