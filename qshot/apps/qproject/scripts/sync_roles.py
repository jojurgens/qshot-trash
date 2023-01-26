import datetime as dt
from qshot import api
from qshot.apps.qclock.api import filemaker as fm
from qshot.sql.model import Project, User, Department, Role, Position

DEPARTMENT_MAPPING = [
    # fm,        qs
    ('name',     'code'),
    ('id',       'id'),
    ('id',       'fm'),
    ('order',    'order'),
    ('modified', 'updated_at')
]

ROLE_MAPPING = [
    ('id', 'id'),
    #('id', 'fm'),
    ('name', 'code'),
    ('modified', 'updated_at'),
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


def sync_departments(commit=True, update_existing=True):
    qs_departments = {x['id']: x for x in Department.find()}
    now = dt.datetime.now()
    #if qshot_departments:
    #    print('Departments have already been synced. Trunctate the department table - or refactor this code - to sync again')
    #    return qshot_departments
    fm_departments = fm.execute_fm_query('SELECT * FROM qa_departments',
                                         admin_user=True)

    for fmrow in fm_departments:
        if fmrow['id'] in qs_departments:
            if not update_existing:
                continue
            else:
                dept = qs_departments[fmrow['id']]
        else:
            dept = Department()
            dept.add_to_session()

        for fmcol, qscol in DEPARTMENT_MAPPING:
            dept[qscol] = fmrow[fmcol]

        dept.created_at = fmrow['created'] or fmrow['modified']
        dept.sync_date     = now
        dept.created_by_str = 'Qore'
        dept.add_to_session()

    if commit:
        Department.commit()


def sync_roles(commit=True, update_existing=True):
    """
    The `role` table is named `qa_positionsstudio` in Qore

    Qore also has `qa_roles`, but that table only contains 3 values that are
    mapped to `category` om QShot roles (Supervisor, Artist, Lead)

    Qore also has a qa_locations table, but that too only has 4 values, so we
    just map it to a column (M87 - Frste Etasje, M87 - Andre Etasje, Home Office)

    """
    # Get any existing Qshot BaseRoles
    qs_roles = {x['id']: x for x in Role.find()}

    ### also fetch Qshot records that we will link the roles to
    ##qs_departments = {x['fm']: x for x in Department.find()}

    # Get Qore qa_positionsstudio data
    querystr = """
    SELECT  qa_roles.Name AS `category`,
            qa_locations.name AS location,
            qa_positionsstudio.*
       FROM qa_positionsstudio
           LEFT JOIN `qa_roles` ON  qa_roles.id = qa_positionsstudio.role_id
           LEFT JOIN `qa_locations` ON  qa_locations.id = qa_positionsstudio.location_id"""

    fm_positionsstudio = fm.execute_fm_query(querystr, admin_user=True)

    for fmrow in fm_positionsstudio:
        if fmrow['id'] in qs_roles:
            if not update_existing:
                continue
            else:
                role = qs_roles[fmrow['id']]
        else:
            role = Role(code=fmrow['name'])
            role.add_to_session()

        for fmcol, qscol in ROLE_MAPPING:
            role[qscol] = fmrow[fmcol]
        role.created_by_str = 'Qore'
        role.created_at  = fmrow['created'] or fmrow['modified']
        role.updated_at = fmrow['modified']

    if commit:
        Role.commit()

OH_FOR_FUCKS_SAKE = {}
SAME_VALUE = {}
def _check_against_baserrole(role, basecolumn, position, rolecolumn):
    if role[basecolumn] != position[rolecolumn] and position[rolecolumn]:
        OH_FOR_FUCKS_SAKE.setdefault(rolecolumn, {})
        OH_FOR_FUCKS_SAKE[rolecolumn].setdefault(position['name'], [])
        OH_FOR_FUCKS_SAKE[rolecolumn][position['name']].extend((role[basecolumn], position[rolecolumn]))
    elif role[basecolumn] != position[rolecolumn] and position[rolecolumn]:
        SAME_VALUE.setdefault(rolecolumn, {})
        SAME_VALUE[column].setdefault(position['name'], [])
        SAME_VALUE[column][position['name']].extend((role[basecolumn], position[rolecolumn]))


class SyncRoles(object):

    def __init__(self, dry_run=True):
        self.departments = {x['id']: x for x in Department.find(precommit=False)}
        self.roles       = {x['id']: x for x in Role.find(precommit=False)}
        self.positions   = {x['id']: x for x in Position.find(precommit=False)}
        self.users       = {x['fm']: x for x in User.find(precommit=False)}
        self.projects    = {x['fm']: x for x in Project.find(precommit=False)}

        querystr = """
        SELECT  qa_employees.shortname AS qa_shortname,
                qa_positions.*
           FROM qa_positions
               LEFT JOIN `qa_employees` ON  qa_employees.id = qa_positions.employees_id"""
        self.fm_positions = fm.execute_fm_query(querystr, admin_user=True)
        self.now = dt.datetime.now()
        self.errors = {
            'project': [],
            'users': [],
            'roles': [],
        }

    def main(self):
        for fmpos in self.fm_positions:
            if fmpos['project_label'] == 'Reven Og Nissen':
                continue

            base = self.roles.get(fmpos['positionsStudio_id'])
            if not base:
                print(u'No Role with id {positionsStudio_id}'
                      ' on {project_label}/{name}'
                      .format(**fmpos))
                self.errors['roles'].append(fmpos)
                continue

            fmpos = fmpos.copy()
            self.remove_crap(base, fmpos)

            data = {'sync_status': []}
            data.update(
                self.rest_of_the_thing(base, fmpos, data)
                )
            data['sync_status'] = '; '.join(data['sync_status'])

            if not dry_run:
                if data['id'] in self.positions:
                    position = self.positions[data['id']]
                else:
                    position = Position(**data)
                    position.add_to_session()
                    self.positions[data['id']] = position
                for k, v in data.items():
                    position[k] = v
                Position.commit()


    def remove_crap(self, base, fmpos):
        # Qore has a shitload of columns that exist on Role AND on Position,
        # where the value on Position is just a duplicate of the value on Role.
        # This just leads to an ugly, confi8sing mess, and should be avoided
        _check_against_baserrole(base, 'responsibility', fmpos, 'responsibility')
        _check_against_baserrole(base, 'description',    fmpos, 'description')
        _check_against_baserrole(base, 'location',       fmpos, 'location_label')

        # pop a few things we won't use from fmpos, to make sure we haven't forgotten
        # to sync any columns. fmpos should be completely empty at the end each loop iteration
        for k in ('label_no',
                  'code',
                  'bid_days',
                  'label_en',
                  'name_status',
                  'positionsStudio_id',
                  'positionsTemplates_id',
                  'description',
                  'icon_id',
                  'location_id',
                  'location_label',
                  'employment_id',
                  'employment_label', # employment_label is only used ones, with value 'Midlertidig Ansatt' for role Editor
                  ):
            fmpos.pop(k)
        # ---------------------------------------------------------------------

    def rest_of_the_thing(self, base, fmpos, ARGS):
        # Job descriptions are already set on Role, but there are a lot of
        # cases where the value is different on Position.
        if base['responsibility'] != fmpos['responsibility']:
            ARGS['responsibility_override'] = fmpos['responsibility']
        fmpos.pop('responsibility')

        # Most positions have the same name as role, but there are some diferences
        # eg Rigger/Rig TD, FX Artist/FX TD, Groom Artist/Groom TD, Rigger/Rig TD
        name_override = self.get_name(base, fmpos)
        if name_override:
            ARGS['name'] = name_override
        fmpos.pop('name')

        # project -------------------------------------------------------------
        projectdata = self.get_project(base, fmpos)
        ARGS['project'] = projectdata['project']
        ARGS['project_fm'] = fmpos['project_id']
        if projectdata.get('projectname_override'):
            self.errors['projects'].append(fmpos)
            print((fmpos['project_id'], projectdata['projectname_override']))
            ARGS['projectname_override'] = projectdata['projectname_override']
            ARGS['sync_status'].append(projectdata['sync_status'])
        fmpos.pop('project_label')

        # user ----------------------------------------------------------------
        user = self.users.get(fmpos['employees_id'])
        if not user:
            msg = (u"No employee '{qa_shortname}' with id {employees_id}"
                   .format(**fmpos))
            self.errors['users'].append(fmpos)
            ARGS['sync_status'].append(u"Sync error: " + msg)
            print(msg)
        else:
            ARGS['user'] = user
        ARGS['user_fm'] = fmpos['employees_id']
        fmpos.pop('qa_shortname')

        # department ----------------------------------------------------------
        if base.department is None or base.department.code != fmpos['department']:
            ARGS['department_override'] = fmpos['department']
        else:
            fmpos['department']
        fmpos.pop('department')

        # category
        if base.category != fmpos['role_label']:
            ARGS['category_override'] = fmpos['role_label']
        fmpos.pop('role_label')


##        else:
##            ARGS['username'] = user.shortname or user.code
##
##
        ARGS.update({
            "id":               fmpos.pop('id'),
            "created_at":       fmpos.pop('created') or fmpos['modified'],
            "updated_at":       fmpos.pop('modified'),
            "project_fm":       fmpos.pop('project_id'),
            'user_fm':          fmpos.pop('employees_id'),
            'start_date':       fmpos.pop('startdate'),
            'end_date':         fmpos['enddate'] if fmpos['enddate'] != dt.date(1,1,1) else None,
            'status':           fmpos.pop('status') or '',
            'sync_date':        self.now,
            'comment':          fmpos.pop('note'),
            'role':         base,
            'workload':         fmpos.pop('workload'),
            'primary_position': fmpos.pop('primaryposition'),
            #'employment_type':  fmpos.pop('qa_employment_type') or '',
            'order':            fmpos.pop('order') or 0,
            #'category_label':   fmpos.pop('role_label'),
            #'location_label':   fmpos.pop('location_label'),
            #'category_override': ((fmpos['role_label'] or '')
            #                      if fmpos['role_label'] != base.location else ''),
            #'location_override': ((fmpos['location_label'] or '')
            #                      if fmpos['location_label'] != base.location else ''),

        })
##        role_columns = Position.columns()
##        for k, v in ARGS.items():
##            if k not in role_columns:
##                print(k)
        return ARGS
##
##        ARGS
##
##        position = Position(**ARGS)
##        position.created_by_str = 'Qore'
##        position.created_at  = fmpos['created'] or fmpos['modified']
##        position.updated_at = fmpos['modified']
##        position.add_to_session()

    def get_name(self, base, fmpos):
        name = base.code
        fm_name = fmpos['name'].strip().replace('\r', '')

        if fm_name != base.code.strip():
            print('--%s/%s' % (fm_name, base.code.strip()))
            return fm_name


    def get_project(self, base, fmpos):
        project = self.projects.get(fmpos['project_id'])

        if project:
            return {
                'project': project
                }
        else:
            return {
                'project': self.projects[-666],
                'projectname_override': fmpos['project_label'],
                'sync_status': 'Project does not exist in Qshot'
            }

##            # (('Groom Artist', 'Groom TD'), ('Rigger', 'Rig TD'), ('FX Artist', 'FX TD'),
##            #  ('Produ\rcer', 'Producer'), ('Producer\r', 'Producer'), ('HR- and Studio Manager', 'HR Manager'),
##            #  ('Animator - Junior', 'Animator Junior'), ('Lead 3D- and Motion Designer', '3D - and Motion Designer'))
##            if fmpos['name'] not in ('Produ\rcer', 'Producer\r'):
##                ARGS['rolename_override'] = True
##                ARGS['name'] = fmpos['name']

##    if commit:
##        Position.commit()


def _all_values(column, rows):
    values = []
    for row in rows:
        value = row[column]
        if value not in values:
            values.append(value)
    return values

def _unused_columns(rows, pop=True):
    # So much unsused crap in Qore that figuring out what MUST be synced gets hard
    waste = []
    columns = list(rows[0].keys())
    for col in columns:
        if all([row[col] in ('', None, 0) for row in rows]):
            waste.append(col)
            if pop:
                [row.pop(col) for row in rows]
    return waste

if __name__=='__main__':
    sync_departments()
    sync_roles()
    SyncRoles().main()


"""
STUPID OLD QSHOT SYS.PATH HACK
STUPID OLD QSHOT SYS.PATH HACK
Using test database -  mysql://qshot_root:<password>10.1.0.42:3306/qshot4_dev
C:\Python27\lib\site-packages\sqlalchemy\sql\schema.py:1354: SAWarning: Unicode column 'None' has non-unicode default value '' specified.
  % (self.key, self.default)
--Groom Artist/Groom TD
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
--Rigger/Rig TD
Sync error: No Role with id 180 on Rekorden/CG Supervisor
No employee 'None' with id 544
No employee 'None' with id 679
(135, u'Qvisten')
(135, u'Qvisten')
--Rigger/Rig TD
--Rigger/Rig TD
--Rigger/Rig TD
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(135, u'Qvisten')
(135, u'Qvisten')
(198, u'Mara')
(198, u'Mara')
(198, u'Mara')
(172, u'Jul p\xe5 Kutoppen')
(135, u'Qvisten')
(135, u'Qvisten')
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(135, u'Qvisten')
--FX Artist/FX TD
(135, u'Qvisten')
--FX Artist/FX TD
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(185, u'Knutsen & Ludvigsen 2')
--FX Artist/FX TD
(185, u'Knutsen & Ludvigsen 2')
(185, u'Knutsen & Ludvigsen 2')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
--FX Artist/FX TD
(165, u'Kaptein Sabeltann -  Magiske diamant')
(135, u'Qvisten')
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(135, u'Qvisten')
--FX Artist/FX TD
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(185, u'Knutsen & Ludvigsen 2')
(185, u'Knutsen & Ludvigsen 2')
--FX Artist/FX TD
(185, u'Knutsen & Ludvigsen 2')
(135, u'Qvisten')
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
--FX Artist/FX TD
(172, u'Jul p\xe5 Kutoppen')
--Groom Artist/Groom TD
(135, u'Qvisten')
--Groom Artist/Groom TD
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
--Groom Artist/Groom TD
(185, u'Knutsen & Ludvigsen 2')
(185, u'Knutsen & Ludvigsen 2')
--FX Artist/FX TD
(185, u'Knutsen & Ludvigsen 2')
(165, u'Kaptein Sabeltann -  Magiske diamant')
--Groom Artist/Groom TD
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
--FX Artist/FX TD
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(185, u'Knutsen & Ludvigsen 2')
--Groom Artist/Groom TD
(185, u'Knutsen & Ludvigsen 2')
(185, u'Knutsen & Ludvigsen 2')
(185, u'Knutsen & Ludvigsen 2')
(185, u'Knutsen & Ludvigsen 2')
--Groom Artist/Groom TD
(135, u'Qvisten')
(172, u'Jul p\xe5 Kutoppen')
(172, u'Jul p\xe5 Kutoppen')
(185, u'Knutsen & Ludvigsen 2')
(185, u'Knutsen & Ludvigsen 2')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(135, u'Qvisten')
(165, u'Kaptein Sabeltann -  Magiske diamant')
(185, u'Knutsen & Ludvigsen 2')
--Rigger/Rig TD
(185, u'Knutsen & Ludvigsen 2')
--Rigger/Rig TD
(172, u'Jul p\xe5 Kutoppen')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
(198, u'Mara')
(198, u'Mara')
(198, u'Mara')
(198, u'Mara')
(198, u'Mara')
(198, u'Mara')
(198, u'Mara')
(135, u'Qvisten')
(135, u'Qvisten')
(195, u'Noroff')
(195, u'Noroff')
(195, u'Noroff')
(195, u'Noroff')
(195, u'Noroff')
(135, u'Qvisten')
(135, u'Qvisten')
--Rigger/Rig TD
--Rigger/Rig TD
--Rigger/Rig TD
--Rigger/Rig TD
(135, u'Qvisten')
(135, u'Qvisten')
(135, u'Qvisten')
--HR- and Studio Manager/HR Manager
(135, u'Qvisten')
(219, u'Lystgassrom')
(219, u'Lystgassrom')
(219, u'Lystgassrom')
(231, u'Lystig Gj\xf8k')
(231, u'Lystig Gj\xf8k')
(231, u'Lystig Gj\xf8k')
(231, u'Lystig Gj\xf8k')
(135, u'Qvisten')
(231, u'Lystig Gj\xf8k')
(231, u'Lystig Gj\xf8k')
(190, u'admin - Ferie')
(135, u'Qvisten Positions')
(172, u'Jul p\xe5 Kutoppen')
--Animator - Junior/Animator Junior
(135, u'Qvisten Positions')
(383, u'Pitch Reklame')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(460, u'Test Prosjekt')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(449, u'Helt Super - Lansering')
(449, u'Helt Super - Lansering')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
--Lead 3D- and Motion Designer/3D - and Motion Designer
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(231, u'Lystig Gj\xf8k')
(231, u'Lystig Gj\xf8k')
(278, u'Familien Berg')
No employee 'Geir Testbruker' with id 771
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(509, u'Knutsen og Ludvigsen 2 - DKS')
(509, u'Knutsen og Ludvigsen 2 - DKS')
(460, u'Test Prosjekt')
No employee 'None' with id 722
No employee 'None' with id 725
(135, u'Qvisten Positions')
--HR- and Studio Manager/HR Manager
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(539, u'KuToppen - Spill 1')
(539, u'KuToppen - Spill 1')
(539, u'KuToppen - Spill 1')
(539, u'KuToppen - Spill 1')
(514, u'TEstings 2')
No employee 'None' with id 741
(515, u'Emil')
(515, u'Emil')
(515, u'Emil')
(515, u'Emil')
(515, u'Emil')
(135, u'Qvisten Positions')
(557, u'Santa Claus')
(359, u'L\xf8nn midlertidige ansatte')
(560, u'Shortform Positions')
(563, u'One Call - billigere mobiler')
(563, u'One Call - billigere mobiler')
No employee 'animera' with id 766
(350, u'L\xf8nn fast ansatte Linje-Produsenter')
Sync error: No Role with id None on None/New position
(560, u'Shortform Positions')
No employee 'Johannes Gustafsson' with id 782
(383, u'Pitch Reklame')
No employee 'Sheldon Cooper' with id 785
(601, u'Super Silly')
(347, u'L\xf8nn fast ansatte Kommersiell satsing')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
(627, u'Pippi illlustrations')
(627, u'Pippi illlustrations')
(627, u'Pippi Ghost')
(350, u'L\xf8nn fast ansatte Linje-Produsenter')
(135, u'Qvisten Positions')
No employee 'Emilie B. Hansen' with id 823
(135, u'Qvisten Positions')
No employee 'Ellen Alveberg' with id 824
(344, u'L\xf8nn fast ansatte HQ')
No employee 'Ellen Alveberg' with id 824
Sync error: No Role with id None on None/New position
(663, u'Sykehusbarn 2022')
(627, u'Pippi Ghost')
(627, u'Pippi Ghost')
(560, u'Shortform Positions')
(135, u'Qvisten Positions')
(135, u'Qvisten Positions')
No employee 'Cecilie  Tidemann' with id 833
(311, u'Kapt. Sabeltann - Kongen p\xe5 Havet')
(707, u'Tangrystan - Vitaminbj\xf8rner')
Sync error: No Role with id None on KuToppen 3 - Lansering/None
No employee ' Ingrid L. Stormoen' with id 844
(377, u'Pipeline / IT-Drift')
No employee 'Joseph Vincent L.  Reyes' with id 845
Sync error: No Role with id None on Pipeline / IT-Drift/None
Sync error: No Role with id None on None/New position
"""