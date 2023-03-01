"""
AUTO GENERATED CODE, DO NOT EDIT!
Created by `bucketload_of_piss_parser` 1.31 alpha balpha, August 31, 1937, Git SHA1 b2-f0u-9ck-518-4473-qo-99o90482re
"""
if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    import os, sys, imp; x = os.path.dirname(__file__)
    while os.path.basename(x) != 'qshot':
        x = os.path.dirname(x)
    imp.load_module('startup', *imp.find_module('startup', [x])).startup()
    del(x,imp)
import datetime as dt
from qshot.sql.model import TaskGroupDefault, TaskGroup, TaskWork, Project
import qshot.apps.qclock.api.filemaker as fm
import qshot.api.db as db
from qshot.sql import events
events.NO_EVENTS2 = True

def sync_studioactivities_taskgroupdefaults():
    activities = fm.execute_fm_query('SELECT * FROM qa_activitiesstudio',
                                    admin_user=True) # type: ignore # type: list[dict]
    acdict = {}
    for ac in activities:
        nfi = ac['number']
        acdict.setdefault(nfi, {})
        acdict[nfi][ac['label']] = ac
        acdict[nfi][ac['name']] = ac

    tgdefs = db.execute_query('SELECT * FROM taskgroupdefault')# type: list[dict]
    tgdefs = {tg['number']: tg for tg in tgdefs}

    moreboogers = []
    for number, activities in acdict.items():
        #if number not in tgdefs:
        for ac in activities.values():
            tgdef = TaskGroupDefault(
                code           = ac['name'],
                label          = ac['label'] if unicode(ac['label']).lower()!=unicode(ac['name']).lower() else '',
                category       = '%s %s' % (ac['category'], ac['category_label'].upper()),
                #category_label = '%s %s' % (ac['category'], ac['category_label'].upper()),
                number         = number,
                created_at     = ac['created'],
                version        = 1,
                fm             = ac['id'],
                created_by_str = 'Qore',
                description    = ac['description'],
                qshot_type     = ac['qs_entity_type'],
                asset_type     = ac['qs_asset_type'],
                step           = ac['qs_step']
            )
            tgdef.add_to_session()
            moreboogers.append(tgdef)
    TaskGroupDefault.commit()

def prettify(what, value):
    if value is None:
        return ''
    if what=='category':
        value = ' '.join(value.split(' ')[1:])
    return value.replace(' / ', '/').capitalize()


def sync_activities_taskgroup():
    fm_query = 'SELECT * FROM Qa_activities'
    activities = fm.execute_fm_query(fm_query, query_name='sync_acivities_taskwork')

    taskgroups = {tg.fm: tg for tg in TaskGroup.find()}
    taskgroupsdefaults = TaskGroupDefault.find()
##    for tgd in taskgroupsdefaults:
##        if tgd.category=='56 BILDE ETTERARBEID / LABORATORIUM':
##            tgd.category_label = 'Bilde etterarbeid/lab'
##        else:
##            tgd.category_label = prettify('category', tgd.category)
##        tgd.label = prettify('code', tgd.code)#.replace(' / ', '/').capitalize()
##    TaskGroupDefault.commit()
    taskgroupsdefaults = {tgd['fm']: tgd for tgd in taskgroupsdefaults}

    projects = {p.fm: p for p in Project.find(Project.fm!=None)}

    MAPPING = {
        ('id',             'fm'),
##		('id',             'id'),
##        ('Name',           'code'),
        ('label',          'label'),
        #('category_label', 'category'),
        ('Number',         'number'),
        ('ended_task',     'ended'),
        ('ending_date',    'end_date'),
        #('category_label', 'category'),
        ('Billable',  'billable'),
        #('order',  'order'),
        #('order',          'order')
        #('description', 'taskgroupdefault_description'),
        ##'Billable': 0,
        ##'Hours': None,
        ##'Name': 'DESIGN',
        ##'Number': 431220,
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
                           add_to_session=True)
        for fm_column, qs_column in MAPPING:
            fm_value, qs_value = tg[qs_column], ac[fm_column]
            if fm_value != qs_value:
                #print(u'{tg}  {qs_column} > {fm_column}: {fm_value} > {qs_value}'.format(**locals()))
                tg[qs_column] = ac[fm_column]
        do_dang_dang(projects, ac, tg, taskgroupsdefaults)
    TaskGroup.commit()

def do_dang_dang(projects, ac, tg, taskgroupsdefaults):
    tg.project = projects.get(ac['project_id'])
    if not ac['activitiesstudio_id']:
        #if ac['Number'] != tgd.number:
        tg.errors = 'Missing activitiesstudio_id on qa_activities'#: %s/%s' % (ac['Number'], tgd.number)
        return

    errors = []
    tgd = tg.taskgroupdefault = taskgroupsdefaults.get(ac['activitiesstudio_id'])
    if tgd:
##        if ac['Name'] == 'PIPELINEUTVIKLER':
##            print(u'{Number} {Name} {label}'.format(**ac))
##            ac
        if ac['Number'] != tgd.number:
            tg.errors = 'Mismatch on activitiesstudio/activities number %i/%i' (ac['Number'], tgd.number)
            return

        # CATEGORY
        tg_category = prettify('', ac['category_label'])
        if tg_category==tgd.category_label:
            tg.category = ''
        else:
            tg.category = tg_category

        # CODE
        if ac['Name']==tgd.code:
            tg.code = '-'
            tg.label = ''
        else:
            tg.code = ac['Name']
            tg.label = prettify('', tg.code)

        #tg.default_category = tgd.category_label
        #tg.default_name = tgd.label

        assert ac['Number']==tgd.number
        #tg.cached_number = tgd.number

        for ac_col, tgd_col in [
            ('qs_entity_type', 'qshot_type'),
            ('qs_step',        'step'),
            ('qs_asset_type',  'asset_type')]:
            if not ac[ac_col]:
                ac[ac_col] = ''
            if tgd[tgd_col].lower() != ac[ac_col].lower():
                errors.append('%s: %s/%s' % (tgd_col, tgd[tgd_col], ac[ac_col]))
            tg[tgd_col] = ac[ac_col]
        if errors:
            tg.errors = ', '.join(errors)


##        if not tg.category:
##            tg.category = ''
##        elif tg.category.lower() == tgd.category_label.lower().split(' ')[-1]:
##            tg.category = ''
##        if not tg.label:
##            tg.label = ''
##        elif tg.label.lower() == tg.code.lower():
##            tg.label = ''
##        if tg.code.lower()==tgd.code.lower():
##            tg.code = '-'
            #else:
            #    if ac['label'] == tgd.label:
            #        ac['label'] = ''
            #    #else:
            #    #    tg.label = tgd.label
            #if ac['name'] == tg.code:
            #    tg.code = ''
##            tg.custom_label
            #    '%s - %s / %s' % (tg.taskgroupdefault.version,
            #                      tg.taskgroupdefault.category_label or tg.taskgroupdefault.category,
            #                      tg.taskgroupdefault.label or tg.taskgroupdefault.code)
"""
SELECT
	tg.id, tg.tb,
	IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) as "category",
	IF(LENGTH(tg.code)>0, tg.code, tgdef.code) as "code",
	IF(LENGTH(tg.label)>0, tg.label, tgdef.label) as "label",
	tg.nfi_number as "number",
	tg.errors
FROM
	taskgroup AS tg
	INNER JOIN
	taskgroupdefault AS tgdef
	ON tg.taskgroupdefault_id = tgdef.id
ORDER BY tgdef.category, tgdef.label
"""

##def set_taskgroupdefault_labels():
##    tgs = TaskGroupDefault.find()

if __name__=='__main__':
    #sync_studioactivities_taskgroupdefaults()
    sync_activities_taskgroup()
##	try:
##		sync_activities_taskgroup()
##		if len(sys.argv)>1:
##			print('Done. This window will close pretty soon (press Control-C to close it now)')
##			import time
##			time.sleep(int(sys.argv[-1]))
##	except Exception as err:
##		import traceback
##		ex_type, ex, tb = sys.exc_info()
##		print(traceback.format_exc(tb))
##		if not os.getenv('WINGDB_ACTIVE'):
##			raw_input('')
##		# Raise the actual exception. This is so we can do further debug when
##		# running in Wing/PyCharm
##		six.reraise(*sys.exc_info())