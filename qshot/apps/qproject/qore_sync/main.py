from qshot.sql.model import Project, User, Department, Role, Position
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


if __name__=='__main__':
	dept = SyncDepartments()
	dept.main()

	roles = SyncRoles()
	roles.main()

	pos = SyncPositions()
	pos.main()


