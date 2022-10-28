import datetime as dt
from qshot import api
from qshot.apps.qclock.api import filemaker as fm
from qshot.sql.model import Project, User, Department, BaseRole, Role
from qshot.apps.qproject.sync import core, role
from qshot.sql import events
events.NO_EVENTS2 = True


class SyncDepartments(core.MegaSyncer):
	qs_table = Department
	fm_query = 'SELECT * FROM qa_departments'
	mapping = [('modified', 'updated_at')]

class SyncBaseRole(core.MegaSyncer):
	qs_table = BaseRole
	fm_query = """
    SELECT  qa_roles.Name AS `category`, qa_locations.Name AS location, qa_positionsstudio.*
       FROM qa_positionsstudio
           LEFT JOIN `qa_roles` ON  qa_roles.id = qa_positionsstudio.role_id
           LEFT JOIN `qa_locations` ON  qa_locations.id = qa_positionsstudio.location_id"""
	mapping = [(col, col) for col in ('label_no label_en location category description'
                                      ' responsibility bonus order id').split(' ')]
	mapping.append(('costday', 'cost_day'))

	def __init__(self):
		self.departments = {x['code']: x for x in Department.find(precommit=False)}

	def do_more_stuff(self, fm_row, record):
		# By default, the role name is derrived from parent BaseRole, but this may be overridden.
		values = {
		    'department': self.departments.get(fm_row['department_id'])
		}
		for k, v in values.items():
			self.set_value(record, k, v)


def sync_all():
	result = {}
	departments = SyncDepartments()
	departments.do_it_baby()
	result['Department'] = departments

	baseroles = SyncBaseRole()
	baseroles.do_it_baby()
	result['BaseRole'] = baseroles

	roles = role.SyncRole()
	roles.do_it_baby()
	result['Role'] = roles

	return result

if __name__=='__main__':
	result = sync_all()