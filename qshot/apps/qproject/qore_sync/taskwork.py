if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    import os, sys, imp; x = os.path.dirname(__file__)
    while os.path.basename(x) != 'qshot':
        x = os.path.dirname(x)
    imp.load_module('startup', *imp.find_module('startup', [x])).startup()
    del(x,imp)

from qshot.sql.model import TaskGroupDefault, TaskGroup, TaskWork, Project
import qshot.apps.qclock.api.filemaker as fm
import qshot.api.db as db
from qshot.sql import events
events.NO_EVENTS2 = True

def sync_studioactivities_taskgroupdefaults():
    activities = fm.execute_fm_query('SELECT * FROM qa_activitiesstudio',
                                    admin_user=True) # type: list[dict]
    acdict = {}
    for ac in activities:
        nfi = ac['number']
        acdict.setdefault(nfi, {})
        acdict[nfi][ac['label']] = ac
        acdict[nfi][ac['name']] = ac

    tgdefs = db.execute_query('SELECT * FROM taskgroupdefault')# type: list[dict]
    match_name = {}
    match_numb = {}
    miss = {}

    for tgdef in tgdefs:
        code = tgdef['code']
        acs = acdict.get(tgdef['number'])
        if acs:
            if acs.get(code):
                ac = acs[code]
                match_name.setdefault(code, [])
                match_name[code].append(ac)
                match_numb.setdefault(tgdef['number'], [])
                match_numb[tgdef['number']].append(ac)
            else:
                miss[(tgdef['number'], tgdef['code'])] = tgdef
        else:
            miss[(tgdef['number'], tgdef['code'])] = tgdef

    # second round - add qore only activities
    moreboogers = []
    tgdefs = {tg['number']: tg for tg in tgdefs}
    for number, activities in acdict.items():
        if number not in tgdefs:
            for ac in activities.values():
                args = {
                    '_fm_acstudio_label': ac['label'],
                    '_fm_acstudio_name':  ac['name'],
                    'category':           ac['category_label'],
                    'code':         ac['name'],
                    'description': 'Qore Only',
                    'number':       number,
                    'retired':      0,
                    'created_at': ac['created'],
                    'created_by_str': 'qore'
                }
                tgdef = TaskGroupDefault(**args)
                tgdef.add_to_session()
                moreboogers.append(tgdef)
    TaskGroupDefault.commit()

    taskdef_records = TaskGroupDefault.find() # type: list[TaskGroup]
    for tdr in taskdef_records:
        if match_numb.get(tdr.number):
            for ac in match_numb.get(tdr.number):
                #if len(match_numb[tdr.number])==1:
                #ac = match_numb.get(tdr.number)[0]
                if match_numb[tdr.number][0]['name']==tdr.code:
                    tdr.fm = ac['id']
                    tdr._fm_acstudio_label = ac['label']
                    tdr._fm_acstudio_name = ac['name']
                    tdr.description = ac['description']
                    tdr.created_at = ac['created']
                    tdr.created_by_str = 'Qore'
                    #print(ac['name'])
            else:
                print(tdr.number)
    TaskGroupDefault.commit()
##"""
##class Shot(object):
##    def __init__(self):
##        self.data = {
##            'code': 'foo'
##        }
##    @property
##    def code(self):
##        """Shot.code - > str"""
##        return self.__getattribute__('playlist_id') # type: int
##
##    @code.setter
##    def code(self,
##             value # type: str
##            ):
##        self.__setattr__('playlist_id', value)
##
##k = Shot()
##
##
##k.code   = 1
##"""


def sync_activities_taskgroup():
    fm_query = 'SELECT * FROM Qa_activities'
    activities = fm.execute_fm_query(fm_query, query_name='sync_acivities_taskwork')

    taskgroups = {tg.fm: tg for tg in TaskGroup.find()}
    taskgroupsdefaults = {tgd['number']: tgd for tgd in db.execute_query('SELECT * FROM TaskGroupDefault')}
    projects = {p.fm: p for p in Project.find(Project.fm!=None)}

    MAPPING = {
        ('id',             'fm'),
##		('id',             'id'),
        ('Name',           '_qore_activity_name'),
        ('label',          'code'),
        ('Number',         'nfi'),
        ('ended_task',     'ended_task'),
        ('ending_date',    'end_date'),
        ('qs_entity_type', 'qshot_type'),
        ('qs_step',        'step'),
        ('qs_asset_type',  'asset_type'),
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
            tg[qs_column] = ac[fm_column]
        tg.project = projects.get(ac['project_id'])

        number = ac['Number']
        if number:
            if number in (431017, 431017, 432311, 432319, 434212):
                number

            if number in taskgroupsdefaults:
                tg.taskgroupdefault_id = taskgroupsdefaults[number]['id']
                tg.taskgroupdefault_name = taskgroupsdefaults[number]['code']
                tg.taskgroupdefault_description = taskgroupsdefaults[number]['description']
    TaskGroup.commit()

if __name__=='__main__':
    sync_studioactivities_taskgroupdefaults()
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