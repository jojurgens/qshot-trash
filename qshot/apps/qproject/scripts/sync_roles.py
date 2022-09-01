import datetime as dt
from qshot import api
from qshot.apps.qclock.api import filemaker as fm
from qshot.sql.model import Project, User, Department, BaseRole, Role

def sync_departments(commit=True):
    qshot_departments = Department.find()
    if qshot_departments:
        print('Departments have already been synced. Trunctate the department table - or refactor this code - to sync again')
        return qshot_departments
    fm_departments = fm.execute_fm_query('SELECT * FROM qa_departments', admin_user=True)

    for entry in fm_departments:
        dept = Department(entry['name'],
                          id = entry['id'],
                          order = entry['order'])
        dept.created_at = entry['created'] or entry['modified']
        dept.updated_at = entry['modified']
        dept.created_by_str = 'Qore'
        dept.add_to_session()
    if commit:
        Department.commit()


def sync_baseroles(commit=True):
    qshot_baseroles = BaseRole.find()
    if qshot_baseroles:
        print('BaseRoles have already been synced. Trunctate the department table - or refactor this code - to sync again')
        return qshot_baseroles
    querystr = """
    SELECT  qa_roles.Name AS `category`, qa_locations.Name AS location, qa_positionsstudio.*
       FROM qa_positionsstudio
           LEFT JOIN `qa_roles` ON  qa_roles.id = qa_positionsstudio.role_id
           LEFT JOIN `qa_locations` ON  qa_locations.id = qa_positionsstudio.location_id"""
    fm_positionsstudio = fm.execute_fm_query(querystr, admin_user=True)

    for entry in fm_positionsstudio:
        columns = 'label_no label_en location category description responsibility bonus order id department_id'.split(' ')
        args = {k: entry.pop(k) for k in columns}
        baserole = BaseRole(code = entry['name'], **args)
        baserole.created_by_str = 'Qore'
        baserole.created_at  = entry['created'] or entry['modified']
        baserole.updated_at = entry['modified']
        baserole.cost_day    = entry['costday']
        baserole.add_to_session()
    if commit:
        BaseRole.commit()

def sync_roles(departments, baseroles, commit=True):
    departments = departments or {x['code']: x for x in Department.find(precommit=False)}
    baseroles   = baseroles or {x['id']: x for x in BaseRole.find(precommit=False)}
    users       = {x['fm']: x for x in User.find(precommit=False)}
    projects    = {x['fm']: x for x in Project.find(precommit=False)}

    querystr = """
    SELECT  qa_employees.shortname AS qa_shortname,
            qa_employments.name AS qa_employment_type,
            qa_positions.*
       FROM qa_positions
           LEFT JOIN `qa_employees` ON  qa_employees.id = qa_positions.employees_id
           LEFT JOIN `qa_employments` ON  qa_employments.id = qa_positions.employment_id"""
    fm_positions = fm.execute_fm_query(querystr, admin_user=True)


    _unused_columns(fm_positions)

    for pos in fm_positions:
        # Job descriptions are already in baserole. Are there cases where we
        # want to have project specific job descriptions? I guess so, but
        # leave it out for now
        [pos.pop(col) for col in ('responsibility', 'description')]

        # employment_label is only used ones, with value 'Midlertidig Ansatt'
        # for role Editor Leave it out for now
        pos.pop('employment_label')

        # some other stuff we don't care about
        [pos.pop(col) for col in ('icon_id', 'location_id', 'employment_id')]
    now = dt.datetime.now()

    for pos in fm_positions:
        if pos['project_label'] == 'Reven Og Nissen':
            continue
        ARGS = {}

        # base role
        baserole   = baseroles.get(pos['positionsStudio_id'])
        if not baserole:
            print('Sync error: No BaseRole with id {positionsStudio_id} on {project_label}/{name}'
                  .format(**pos))
            continue
        else:
            ARGS['name'] = baserole.code
            if pos['name'] != baserole.code:
                # (('Groom Artist', 'Groom TD'), ('Rigger', 'Rig TD'), ('FX Artist', 'FX TD'),
                #  ('Produ\rcer', 'Producer'), ('Producer\r', 'Producer'), ('HR- and Studio Manager', 'HR Manager'),
                #  ('Animator - Junior', 'Animator Junior'), ('Lead 3D- and Motion Designer', '3D - and Motion Designer'))
                if pos['name'] not in ('Produ\rcer', 'Producer\r'):
                    ARGS['rolename_override'] = True
                    ARGS['name'] = pos['name']


        # Department
        if pos['department']:
            ARGS['department'] = departments[pos['department']] # or '*%s' % pos['project_label']
            if ARGS['department'].code != pos['department']:
                not_fucking_allowed_just_stop_it()
                ARGS['department_label_override'] = pos['department']
            ARGS['departmentname'] = ARGS['department'].code
        else:
            #ARGS['department_label_override'] = "Qore record missing department"2
            ARGS['departmentname'] = "Qore record missing department"


        # project
        ARGS['project'] = projects.get(pos['project_id'])
        if not ARGS['project']:
            ARGS['project'] = projects[-666]
            ARGS['projectname'] = pos['project_label']
            ARGS['projectname_override'] = True
            ARGS['sync_status'] = 'Project does not exist in Qshot'
        else:
            ARGS['projectname'] = ARGS['project']['code']


        # user
        user = ARGS['user'] = users.get(pos['employees_id'])
        if not user:
            ARGS['username'] = '*-%s' % pos['qa_shortname']
            ARGS['sync_status'] = ('Sync error: No employee with id %i'
                                   % pos['employees_id'])
        else:
            ARGS['username'] = user.shortname or user.code


        ARGS.update({
            "project_fm":     pos['project_id'], # assert
            'user_fm':        pos['employees_id'],
            'start_date':     pos['startdate'],
            'end_date':       pos['enddate'] if pos['enddate'] != dt.date(1,1,1) else None,
            'status':         pos['status'] or '',
            'sync_date':      now,
            'comment':        pos['note'],
            'baserole_id':   baserole.id,
            'workload':         pos['workload'],
            'primary_position': pos['primaryposition'],
            'employment_type':  pos['qa_employment_type'] or '',
            'order':            pos['order'] or 0,
            'category_label':   pos['role_label'],
            'location_label':   pos['location_label'],
            'category_override': ((pos['role_label'] or '')
                                  if pos['role_label'] != baserole.location else ''),
            'location_override': ((pos['location_label'] or '')
                                  if pos['location_label'] != baserole.location else ''),

        })

        role = Role(**ARGS)
        role.created_by_str = 'Qore'
        role.created_at  = pos['created'] or pos['modified']
        role.updated_at = pos['modified']
        role.add_to_session()

    if commit:
        Role.commit()


def _all_values(column, rows):
    values = []
    for row in rows:
        value = row[column]
        if value not in values:
            values.append(value)
    return values

def _unused_columns(rows, pop=True):
    # So much unsuded crap inQore that fiuguring out what MUST be synced gets hard
    waste = []
    columns = list(rows[0].keys())
    for col in columns:
        if all([row[col] in ('', None, 0) for row in rows]):
            waste.append(col)
            if pop:
                [row.pop(col) for row in rows]
    return waste

if __name__=='__main__':
    departments = sync_departments()
    baseroles = sync_baseroles()
    sync_roles(departments, baseroles)