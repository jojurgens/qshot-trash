if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot.sql.model import (
	Project, User, Department, Role, Position, Client, Computer,
	ProjectCost, Software, Service, TaskGroup
)
from qshot.apps.qproject.qore_sync.core import MegaSyncer
from qshot.apps.qproject.qore_sync.position import SyncPositions

class SyncDepartments(MegaSyncer):
	qs_table = Department
	fm_query = 'SELECT * FROM qa_departments'
	mapping = [
		# fm,        qs
		('name',     'code'),
		('id',       'id'),
		('id',       'fm'),
		('order',    'order' , -1)
	]

class SyncRoles(MegaSyncer):
	"""
	The `role` table is named `qa_positionsstudio` in Qore

	Qore also has `qa_roles`, but that table only contains 3 values that are
	mapped to `category` om QShot roles (Supervisor, Artist, Lead)

	Qore also has a qa_locations table, but that too only has 4 values, so we
	just map it to a column (M87 - Frste Etasje, M87 - Andre Etasje, Home Office)

	"""
	qs_table = Role

	fm_query = """
            SELECT  qa_roles.Name AS `category`,
                    qa_locations.name AS location,
                    qa_positionsstudio.*
               FROM qa_positionsstudio
                   LEFT JOIN `qa_roles` ON  qa_roles.id = qa_positionsstudio.role_id
                   LEFT JOIN `qa_locations` ON  qa_locations.id = qa_positionsstudio.location_id"""

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		('name', 'code'),
		#('modified', 'updated_at'),
		('costday', 'cost_day'),
		('label_no', 'label_no'),
		('label_en', 'label_en'),
		('location', 'location'),
		('category', 'category'),
		('description', 'description'),
		('responsibility', 'responsibility'),
		('bonus', 'bonus'),
		('order', 'order'),
		('department_id', 'department_id')
	]

class SyncClients(MegaSyncer):
	qs_table = Client
	fm_query = 'SELECT * FROM qa_clients'

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		('name', 'code'),
		('address', 'address'),
		('contact', 'contact'),
		('mail', 'mail'),
		('phone', 'phone'),
		('web', 'web'),
		('about', 'about'),
	]


class SyncSoftware(MegaSyncer):
	qs_table = Software
	fm_query = 'SELECT * FROM qa_software_pricing'

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		('name', 'code'),
		('type', 'type'),
		('costNOK', 'cost_nok'),
		('description', 'description'),
		('supportmail', 'url'),
	]


class SyncProjectCosts(MegaSyncer):
	qs_table = ProjectCost
	fm_query = 'SELECT * FROM qa_projectcost'


	mapping = [
		('id', 'id'),
		('id', 'fm'),
		#('name', 'code'),
		('details', 'details'),
		('totalcost', 'total_cost'),
		('storageTB', 'storage_tb'),
		('costperTB', 'cost_per_tb')
	]

	def main(self, update_existing=True, commit=True):
		super(SyncProjectCosts, self).main(update_existing, commit=False)

		self.projects    = {x['fm']: x for x in Project.find(precommit=False)}

		for fmrow in self.fmrows:
			qs_record = self._get_or_create_qs_record(fmrow, update_existing=True)
			self.set_project(fmrow, qs_record, set_value=True)
			qs_record.code = u'{projectname}/{details}'.format(**qs_record.__dict__)
		ProjectCost.commit()


class SyncServices(MegaSyncer):
	qs_table = Service
	fm_query = 'SELECT * FROM qa_services'

	mapping = [
		('id', 'id'),
		('id', 'fm'),
		('name', 'code'),
		('type', 'type'),
		('order', 'order'),
		('description', 'description'),
		('supportmail', 'mail_support'),
		('mailsubject', 'mail_subject'),
		('ccmail', 'mail_cc'),
	]

def sync_acivities_taskwork():
	from qshot.apps.qclock_old.qore_readers import get_activities

	activities = get_activities()
	taskgroups = {t.fm: t for t in TaskGroup.find()}
	projects = {p.fm: p for p in Project.find(Project.fm!=None)}

	MAPPING = {
		('id',             'fm'),
		('id',             'id'),
		('Name',           '_qore_activity_name'),
		('label',          'code'),
		('Number',         'nfi'),
		('ended_task',     'ended_task'),
		('ending_date',    'end_date'),
		('qs_entity_type', 'entity_type'),
		('qs_step',        'step'),
		('qs_asset_type',  'asset_type'),
		##'Billable': 0,
		##'Hours': None,
		##'Name': 'DESIGN',
		##'Number': 431220,
		##'activitiesstudio_id': 1958,
		##'category_label': 'animasjon',
		##'created': datetime.datetime(2021, 5, 1, 0, 38, 31),
		##'description': None,
		##'hours_cost': None,
		##'hours_price': None,
		##'hours_total_fixed': None,
		##'id': 101,
		#'imported_hours': Decimal('19.00'),
		#'label': 'DESIGN',
		#'payment_type': 'Salary',
		#'project_id': 208,
		#'qs_asset_type': None,
		#'qs_entity_type': 'asset',
		#'qs_step': 'design',
		#'starting_date': None,
		#'step_obj': design
	}
	for ac in activities:
		if ac['id'] in taskgroups:
			tg = taskgroups[ac['id']]
		else:
			tg = TaskGroup(code = ac['Name'],
						   project = projects.get(ac['project_id']),
						   add_to_session=None)
		for fm, qs in MAPPING:
			tg[qs] = ac[fm]
		#tg.project = projects.get(ac['project_id'])
	TaskGroup.commit()

if __name__=='__main__':
	dept = SyncDepartments()
	dept.main()

	roles = SyncRoles()
	roles.main()

	pos = SyncPositions()
	pos.main()

	dept = SyncClients()
	dept.main()

	soft = SyncSoftware()
	soft.main()

	cost = SyncProjectCosts()
	cost.main()

	serv = SyncServices()
	serv.main()

	sync_acivities_taskwork()

	if len(sys.argv)>1:
		print('Done. This window will close pretty soon (press Control-C to close it now)')
		import time
		time.sleep(int(sys.argv[-1]))