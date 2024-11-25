from projectal import Project, Task, Staff, Stage, api
from . import simple_model
import qshot.programs.projectal.bootstrap


def rest_match(what, filter, keys=None, start=0, limit=-1):
     if not keys:
          keys = ['uuId']
     if 'uuId' not in keys:
          keys.append('uuId')
     WHAT = what.upper()
     columns = [[f'{WHAT}.{k}'] for k in keys]
     for filth in filter:
          if not filth[0].startswith(WHAT):
               filth[0] = f'{WHAT}.{filth[0]}'


     result = api.post(
        '/api/query/match',
        {'start': start, 'limit': limit, 'select': columns, 'filter': filter}
     )
     result2 = [dict(zip(keys, row)) for row in result]
     return result2


def extract_projectdata(projectlist:list[Project], print_=True) -> list[dict]:
    """ Make a less noisy list/dict of project data with all empty fields removed """
    projectdata = []
    for prj in projectlist:
        prj.entity_name
        prjdata = {}
        for k, v in prj.items():
            if v:
                prjdata[k] = v
        projectdata.append(prjdata)
    projectdict = {prj['name']: prj for prj in projectdata}

    if print_:
        import datetime as dt
        for p in sorted(projectdict):
            pp = projectdict[p]
            text = (
                "{name:.<30} id: {id} - uuid: {uuId} - {descr}"
                .format(
                    id=pp.get('identifier', '    '),
                    descr = pp.get('description'),
                    **pp
                )
            )
            #for k in ('scheduleStart', 'scheduleFinish', 'startTime', 'closeTime'):
            #    if pp.get(k):
            #        text += '\n' + (' ' * 31) + '%s: %s' % (k, dt.datetime.fromtimestamp(pp[k] / 1000))
            print(text)
    return projectdata
if __name__=='__main__':
     a = rest_match('Task', [['identifier', 'eq', 'tsk/358843']])
     b = rest_match('Task', [['identifier', 'eq', 'tsk/376069']])
     a
'''
def get_projects():
    # Get list of project ids
    # Figuring out list() and get() here took a while
    project_ids: list[str] = Project.list()

    # Use the `get()` method to expand into full Project objects
    projectlist: list[Project] = Project.get(project_ids)

    projectdata = extract_projectdata(projectlist)
    return projectlist, projectdata


def create_staff():
    # sample staff data
    {'uuId': 'bd8d7c9f-47ac-4e95-8865-4246dbec4bf8',
     'name': 'David Beer',
     'email': 'david.beer@qvisten.no',
     'firstName': 'David',
     'lastName': 'Beer',
     'avatarRef': 'e6a10db4-427e-4f5b-a8cd-3790652f6657',
     'bannerRef': '00000000-0000-0000-0000-000000000000',
     'staffType': 'Full Time',
     'position': 'Animator',
     'payFrequency': 'Monthly',
     'payAmount': 0.0,
     'payCurrency': 'NOK',
     'startDate': '1970-01-01',
     'endDate': '2050-12-31',
     'genericStaff': False,
     'resourceQuota': 1,
     'resourceLink': {},
     'phones': [],
     'websites': [],
     'socials': [],
     'identifier': '913',
     '_unknown': {'color': '#fff45d'}}

    billy = Staff.create({
        'email': 'billy.bang.boing@qvisten.no',
        'firstName': 'Billy',
        'lastName': 'Boing',
        'staffType': 'Full Time',
        'position': 'Animator',
        'payFrequency': 'Monthly',
        'payAmount': 41.78,
        'payCurrency': 'SEK',
        'startDate': '2024-10-05',
        'endDate': '2024-10-05',
        'identifier': 1120
    })
    return billy





# Set pj on users/staff
"""
##
##staff = PoStaff.get_all()#(Staff.list())
##staff_by_identifer = {s.identifier: s for s in staff}
##
##matches =
##for user in users:
##    match: PoStaff = staff_by_identifer.get(str(user.id))
##    if match:
##        user.title = match.uuId
##        print(user, match)
##user.commit()
"""


def get_that_filthy_task():
    return Task.query(
        #'eceef97e-1184-43df-bd1d-2091ff59604b',\
        filter=[["TASK.uuId", "eq", 'eceef97e-1184-43df-bd1d-2091ff59604b']],
        links=['staff', 'stage'],#, 'predecessor_task', 'stage']
    )
'''