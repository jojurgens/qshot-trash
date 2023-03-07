"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666-å alpha beta gamma
August 31, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""

# -*- coding: utf-8-*-

if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    import os, sys, imp; x = os.path.dirname(__file__)
    while os.path.basename(x) != 'qshot':
        x = os.path.dirname(x)
    imp.load_module('startup', *imp.find_module('startup', [x])).startup()
    del(x,imp)
import datetime as dt
from qshot.sql.model import TaskGroupDefault, TaskGroup, TaskWork, Task, Project
from qshot.sql.helpers import print_query, format_query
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
        if number not in tgdefs:
            for ac in activities.values():
                data = dict(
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
                print(data)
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
        #('Number',         'number'),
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
        print('ac')
        if ac['id'] in taskgroups:
            tg = taskgroups[ac['id']]
        else:
            tg = TaskGroup(code = ac['Name'],
                           project = projects.get(ac['project_id']),
                           add_to_session=True)
        for fm_column, qs_column in MAPPING:
            fm_value, qs_value = tg[qs_column], ac[fm_column]
            if fm_value != qs_value:
                #print(u"{tg}  {qs_column} > {fm_column}: '{fm_value}' > '{qs_value}'".format(**locals()))
                tg[qs_column] = ac[fm_column]
        do_dang_dang(projects, ac, tg, taskgroupsdefaults)
    TaskGroup.commit()

def do_dang_dang(projects, ac, tg, taskgroupsdefaults):
    # Remove values from TaskGroup if they match the TaskGroupDefault value
    tg.project = projects.get(ac['project_id'])
    if not ac['activitiesstudio_id']:#if ac['Number'] != tgd.number:
        tg.errors = 'Missing activitiesstudio_id on qa_activities'#: %s/%s' % (ac['Number'], tgd.number)
        return

    errors = []
    tgd = tg.taskgroupdefault = taskgroupsdefaults.get(ac['activitiesstudio_id'])
    if tgd:
##        if ac['Name'] == 'PIPELINEUTVIKLER':
##            print(u'{Number} {Name} {label}'.format(**ac))
##            ac
        if ac['Number'] != tgd.number:
            tg.errors = 'Mismatch on activitiesstudio/activities number %i/%i' % (ac['Number'], tgd.number)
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
            # Activity Name overridden in Qore - set TaskGroup code to same, rather than NFI name
            #print('ac:  {ac[Name]}\ntgd: {tgd[code]}\ntg:  {tg[code]}'.format(**locals()))
            tg.code = ac['Name'] #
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
            if (tgd[tgd_col] or '').lower() != ac[ac_col].lower():
                #(tgd_col, tgd[tgd_col], ac[ac_col])
                #errors.append("{tgd_col}: '{tgd_value}'/'{ac[ac_col]}'"
                #              .format(tgd_value=tgd[tgd_col], **locals()))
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

##def clean_this_shit_a_bit_more():
##    groups = TaskGroupDefault.find() # type: list[TaskGroupDefault]
##    megaCock = {}
##    for tg in groups:
##        megaCock.setdefault(tg.number, {})
##        key = u'{category}/{category_label}/{code}/{label}'.format(**tg.DATA)
##        megaCock[tg.number].setdefault(key, [])
##        megaCock[tg.number][key].append(tg)
##    wrongynesses = []
##    for number, entries in megaCock.items():
##        for key, taskgroups in entries.items():
##            if len(taskgroups)==2:
##                taskgroups = sorted(taskgroups, key=lambda tg: tg.version)
##                assert taskgroups[0].version == -1
##                assert taskgroups[1].version == 1
####                if not (taskgroups[0].version == 1 and  taskgroups[1].version == 2):
####                    print('SELECT * from TaskGroupDefault where id in (%i, %i)'
####                      % (taskgroups[0].id, taskgroups[1].id))
####                    wrongynesses.extend([taskgroups[0].id, taskgroups[1].id])
####                else:
##                taskgroups[1].version = -1
##                taskgroups.retired = 1
##            else:
##                print([tg.version for tg in taskgroups])
##    print('SELECT * from TaskGroupDefault where id in %s'\
##          % str(tuple(wrongynesses)))
##    TaskGroupDefault.commit()

def set_taskwork_groups():
    from sqlalchemy.orm import joinedload
    taskgrpups = TaskGroup.find(TaskGroup.qshot_type!='')
    groupdict = {}
    for tg in taskgrpups:
        key = '{projectname} {qshot_type} {asset_type} {step}'.format(**tg.DATA).replace('  ', ' ').lower()
        if key in groupdict:
            key
        groupdict[key] = tg

    #     .filter(TaskWork.projectname=='tinseltown')\
    taskworks_query = TaskWork.query()\
                              .filter(TaskWork.link_type=='')\
                              .options(joinedload(TaskWork.task)\
                              .joinedload(Task.asset))
    print_query(taskworks_query)
    taskworks = taskworks_query.all()
    no_task = []
    no_taskgroup = []

    for i, tw in enumerate(taskworks):
        task = tw.task
        if not task:
            #print('    MISSING TaskGroup: ' + key)
            no_task.append(key)

        if task:
            ##step = tw.step
            if task.asset_id:
                enttype = 'Asset'
                if not task.asset:
                    continue
                asstype = task.asset.type
                if asstype.lower() not in ('char', 'prop', 'set'):
                    asstype = 'prop'
            elif task.sequence_id:
                enttype = 'Sequence'
                asstype = ''
            else:
                no_task.append(tw)
                continue
            key = ('{projectname} {qshot_type} {asset_type} {step}'\
                   .format(projectname=tw.projectname,
                           qshot_type=enttype,
                           asset_type=asstype,
                           step=tw.step)).replace('  ', ' ').lower()
            taskgrop = groupdict.get(key)
            if taskgrop:
                tw.task.taskgroup = taskgrop
                tw.taskgroup = taskgrop
                tw.link_type = taskgrop.qshot_type
                tw.asset_type = asstype
            else:
                if key not in no_taskgroup:
                    print('MISSING TaskGroup: ' + key)
                    no_taskgroup.append(key)

                taskgrop
            if i>0 and i % 1000 == 0:
                TaskWork.commit()
    TaskWork.commit()
           # print(taskgrop)
##        print(tw, taskgrop)
##    taskworks
##    for tw in taskworks:
##       key = '{projectname} {qshot_type} {asset_type} {step}'.format(**tg.DATA)

"""
SELECT
IF
	( LENGTH( taskgroup.category )> 0, taskgroup.category, taskgroupdefault.category_label ) AS "taskgroup_category",
IF
	( LENGTH( taskgroup.label )> 0, taskgroup.label, taskgroupdefault.label ) AS "taskgroup_label",
	taskgroupdefault.number AS nfi_number,
	project.`code` AS projectname,
	project.tb AS project_tb,
	`user`.shortname AS username,
	`user`.tb AS user_tb,
	taskwork.link_type,
	taskwork.asset_type,
	taskwork.step,
	taskwork.hours,
	taskwork.`comment`
FROM
	taskwork
	LEFT JOIN task ON taskwork.task_id = task.id
	LEFT JOIN taskgroup ON taskwork.taskgroup_id = taskgroup.id
	LEFT JOIN taskgroupdefault ON taskgroup.taskgroupdefault_id = taskgroupdefault.id
	LEFT JOIN `user` ON taskwork.user_id = `user`.id
	LEFT JOIN project ON taskwork.project_id = project.id
WHERE
	taskwork.`name` NOT LIKE '% jo %'
	AND taskwork.retired = 0
	AND ( taskwork.hours IS NOT NULL AND taskwork.hours > 0 )
ORDER BY
	taskwork.`name`

"""

"""
MISSING TaskGroup: solan_tran asset prop design
MISSING TaskGroup: kutoppen3 asset set design
MISSING TaskGroup: kutoppen3 asset prop design
MISSING TaskGroup: bukkene asset prop shapes
MISSING TaskGroup: nordlys_pilot asset char assfx
MISSING TaskGroup: heltsuper asset set cloth
MISSING TaskGroup: kutoppen2 sequence anim
MISSING TaskGroup: heltsuper sequence block
MISSING TaskGroup: rekorden sequence render
MISSING TaskGroup: elkompis sequence anim
MISSING TaskGroup: likefintsomfor sequence anim
MISSING TaskGroup: kutoppen3 asset char design
MISSING TaskGroup: kardemommeby asset prop shapes
MISSING TaskGroup: bukkene asset char design
MISSING TaskGroup: dragonride asset char model
MISSING TaskGroup: krake asset char design
MISSING TaskGroup: maskot asset char design
MISSING TaskGroup: ving_cg_asset asset char shapes
MISSING TaskGroup: bukkene asset prop design

no_task
[TaskWork(code='z_pipe_test_vfx', id=9734),
 TaskWork(code='z_pipe_test_vfx', id=9175),
 TaskWork(code='z_pipe_test_vfx', id=9191),
 TaskWork(code='z_pipe_test_vfx', id=9192),
 TaskWork(code='z_pipe_test_vfx', id=9725),
 TaskWork(code='womanGenericB', id=390),
 TaskWork(code='womanGenericB', id=419),
 TaskWork(code='womanGenericB', id=463),
 TaskWork(code='womanGenericB', id=465),
 TaskWork(code='womanGenericA', id=356),
 TaskWork(code='womanGenericA', id=2410),
 TaskWork(code='womanGenericA', id=2411),
 TaskWork(code='womanGenericA', id=2412),
 TaskWork(code='womanGenericA', id=373),
 TaskWork(code='womanGenericA', id=428),
 TaskWork(code='womanGenericA', id=462),
 TaskWork(code='womanGenericA', id=464),
 TaskWork(code='webcamHedvig', id=4801),
 TaskWork(code='webcamHedvig', id=4805),
 TaskWork(code='signGoat', id=19190),
 TaskWork(code='q109.0', id=6870),
 TaskWork(code='q062.0', id=1591),
 TaskWork(code='q062.0', id=1406),
 TaskWork(code='q062.0', id=1407),
 TaskWork(code='q062.0', id=1408),
 TaskWork(code='q062.0', id=1410),
 TaskWork(code='q061.0', id=1426),
 TaskWork(code='q061.0', id=1434),
 TaskWork(code='q061.0', id=1435),
 TaskWork(code='q061.0', id=1436),
 TaskWork(code='q061.0', id=1437),
 'kutoppen3 sequence anim',
 TaskWork(code='polkagrisInCone_2', id=8081),
 TaskWork(code='polkagrisInCone_2', id=10732),
 TaskWork(code='pinetreeC', id=3726),
 TaskWork(code='pinetreeC', id=3728),
 TaskWork(code='pinetreeB', id=10855),
 TaskWork(code='pinetreeB', id=13444),
 TaskWork(code='phoneAgatha', id=10297),
 TaskWork(code='outhouseExt', id=15344),
 TaskWork(code='onion', id=8079),
 TaskWork(code='onion', id=10730),
 TaskWork(code='notepadSheetGrandma', id=6470),
 TaskWork(code='nestRaven', id=2970),
 'heltsuper asset char rig',
 TaskWork(code='floorCloth', id=7988),
 TaskWork(code='floorCloth', id=10729),
 TaskWork(code='ejaculationLaunchPadExt', id=18165),
 TaskWork(code='ejaculationLaunchPadExt', id=18169),
 TaskWork(code='craterStone', id=6553),
 TaskWork(code='cityOverviewExt', id=1351),
 TaskWork(code='carrot', id=10883),
 TaskWork(code='carrot', id=8078),
 TaskWork(code='carrot', id=2967),
 TaskWork(code='candyPileMarket', id=8077),
 TaskWork(code='candyPileMarket', id=10651),
 TaskWork(code='binoculars', id=2969),
 TaskWork(code='beachToys', id=20339)]

"""
"""
SELECT
IF
	( LENGTH( taskgroup.category )> 0, taskgroup.category, taskgroupdefault.category_label ) AS "category",
IF
	( LENGTH( taskgroup.label )> 0, taskgroup.label, taskgroupdefault.label ) AS "label",
	taskgroup.projectname,
	taskwork.`name` AS tw_name,
	task.`code` AS task_code,
	taskwork.link_type,
	taskwork.asset_type,
	task.step,
	taskwork.task_id,
	taskwork.user_id,
	`user`.shortname,
	taskwork.hours,
	taskwork.retired,
	task.retired AS task_retired
FROM
	taskwork
	LEFT JOIN task ON taskwork.task_id = task.id
	LEFT JOIN taskgroup ON taskwork.taskgroup_id = taskgroup.id
	LEFT JOIN taskgroupdefault ON taskgroup.taskgroupdefault_id = taskgroupdefault.id
	LEFT JOIN `user` ON taskwork.user_id = `user`.id
	WHERE
	taskwork.`NAME` NOT LIKE '%- jo %'
	AND taskwork.retired = 0 #taskwork.link_type = ''

ORDER BY
	taskwork.NAME

"""

if __name__=='__main__':
    #sync_studioactivities_taskgroupdefaults()
    #sync_activities_taskgroup()
    set_taskwork_groups()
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