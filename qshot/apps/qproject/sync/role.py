"""
QORE                 QSHOT
====                 =====
qa_positions_studio  BaseRole
qa_positions         Role
====                 =====
"""
import datetime as dt
import qshot
import qshot.sql.model as m
from qshot.apps.qproject.sync import core

class SyncRole(core.MegaSyncer):
	qs_table = m.Role
	_create_placeholder = False

	fm_query = """
    SELECT  qa_employees.shortname AS qa_shortname,
            qa_employments.name AS qa_employment_type,
            qa_positions.*
       FROM qa_positions
           LEFT JOIN `qa_employees` ON  qa_employees.id = qa_positions.employees_id
           LEFT JOIN `qa_employments` ON  qa_employments.id = qa_positions.employment_id"""

	mapping = [
        ('project_id',         'project_fm'),
        ('employees_id',       'user_fm'),
        ('startdate',               'start_date'),
        ('note',               'comment'),
        ('status',             'status',             ''),
        ('workload',           'workload'),
        ('primaryposition',    'primary_position'),
        ('qa_employment_type', 'employment_type',    ''),
        ('order',              'order',               0),
        #('category_label',     'role_label'),
        #('location_label',     'location_label',      0)
	]

	def __init__(self):
		self.departments = {x['code']: x for x in m.Department.find(precommit=False)}
		self.baseroles  =  {x['id']:   x for x in m.BaseRole.find(precommit=False)}
		self.users =       {x['fm']:   x for x in m.User.find(precommit=False)}
		self.projects =    {x['fm']:   x for x in m.Project.find(precommit=False)}

	def validate(self, fm_row):
		if fm_row['project_label'] == 'Reven Og Nissen':
			return False
		return True

	def create_record(self, fm_row):
		args = {}
		errors = []

		for method in (self._set_baserole, self._set_department,
		               self._set_project, self._set_user):
			success, data, message = method(fm_row)
			if not success:
				print('FAEN I HELVETE', fm_row)
				return False, None
			if message:
				errors.append(message)
			args.update(data)

		args.update({
			'id':               fm_row['id'],
			'created_by_str':  'Qore',
			'project_fm':       fm_row['project_id'],
			'created_at':       fm_row['created'] or fm_row['modified'],
			'sync_status':      '; '.join(errors) if errors else '',
		})
		record = m.Role(**args)
		record.add_to_session()
		return True, record

	def do_more_stuff(self, fm_row, record):
		# By default, the role name is derrived from parent BaseRole, but this may be overridden.
		baserole = self.baseroles.get(fm_row['positionsStudio_id'])

		values = {
            'end_date':       fm_row['enddate'] if fm_row['enddate'] != dt.date(1, 1, 1) else None,
            'sync_date':      dt.datetime.now(),
            #'category_label':   fm_row['role_label'],
            #'location_label':   fm_row['location_label'],
            #'category_override': ((fm_row['role_label'] or '')
            #                      if fm_row['role_label'] != baserole.location else ''),
            #'location_override': ((fm_row['location_label'] or '')
            #                      if fm_row['location_label'] != baserole.location else ''),

        }
		for k, v in values.items():
			self.set_value(record, k, v)

	def _set_project(self, fm_row):
		data = {'project': self.projects.get(fm_row['project_id'])}
		if not data['project']:
			data['project'] = self.projects[-666]
			data['projectname'] = fm_row['project_label']
			data['projectname_override'] = True
			data['project_fm'] = fm_row['project_id']
			return True, data, 'No matching project in Qshot'
		return True, data, ''

	def _set_user(self, fm_row):
		data = {'user': self.users.get(fm_row['employees_id'])}
		if not data['user']:
			# Temp hack - add Qore shortname as username in QShot,
			# just so that we can see the entries in Qshot.
			data['username'] = '*-%s-*' % fm_row['qa_shortname'] # temp hack
			data['user_fm'] = fm_row['employees_id']
			return True, data, 'No matching user in Qshot'
		return True, data, ''

	def _set_baserole(self, fm_row):
		data = {'baserole': self.baseroles.get(fm_row['positionsStudio_id'])}
		if not data['baserole']:
			# Qore row is pointing to a parent row that doesnt actually exist.
			# Most likely, it has been deleted and deltions aren't cascaded
			# properly in ShitMaker
			data['baserole'] = self.baseroles[-666]
			data['baserole_placeholder'] = True
			data['name'] = '*-%s-*' % fm_row['name']
			return True, data, 'No BaseRole with id %s' % fm_row['positionsStudio_id']
		else:
			baserole = data['baserole']
			data['name'] = fm_row['name']
			data['baserolename'] = data['baserole'].code
			if fm_row['name'] != data['baserole'].code:
				# Role has different name
				# (('Groom Artist', 'Groom TD'), ('Rigger', 'Rig TD'), ('FX Artist', 'FX TD'),
				#  ('Produ\rcer', 'Producer'), ('Producer\r', 'Producer'), ('HR- and Studio Manager', 'HR Manager'),
				#  ('Animator - Junior', 'Animator Junior'), ('Lead 3D- and Motion Designer', '3D - and Motion Designer'))
				if fm_row['name'] not in ('Produ\rcer', 'Producer\r'):
					#values['rolename_override'] = True
					data['name'] = fm_row['name']
					data['name_override'] = True
			else:
				data['name'] = fm_row['name']

		return True, data, ''

	def _set_department(self, fm_row):
		# ToDo: Qore `qa_positions` (qshot equivalent: `Role`) only stores the
		# name of a department as string, while there is no actual
		# `department_id` column linking to the corresponding department record.
		# This link only exists on `qa_positions_studio` (qshot equivalent:
		# `BaseRole`), so the department name on the position is there just to
		# be helpful. Though OF COURSE there are multiple cases where the
		# department name on qa_positions no longer match the name on the
		# original qa_positions_studio row. And OF COURSE the department string on

		# It would probably be best to not set department at all on Role records
		# - just access them through `Role.baserole.department`, but this will make
		# a lot of very common queries overly complicated, and makes it insanely
		# hard to support associate proxies - so maybe just ensure data
		# integrity throgh SqlAlchemy validators instead. Phew
		data = {'department': self.departments.get(fm_row['department'])}
		if not data['department']:
			# Temp hack, allow adding roles with no matching Qshot department, just
			# so that we can see the entries in Qshot. This MUST be dealt with HARD
			# before release!!!
			data['department'] = self.departments['placeholder']
			data['departmentname'] = '*-%s-*' % fm_row['department'] # temp
			if qshot._PY3:
				# Department placeholder produces some bizarro bug in SqlAlchemy 1.4,
				#	but it works fine in 1.3. Life's too short to figure out why
				return False, data, 'No department with code %s' % fm_row['department']
			else:
				return True, data, 'No department with code %s' % fm_row['department']
		return True, data, ''