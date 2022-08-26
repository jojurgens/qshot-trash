from qshot.sql import execute_query
from qshot.sql.model import Project, User, Role, Department, Task

DEPARTMENTS = {}
for dep in Department.find():
    DEPARTMENTS[dep.code] = dep

def do_it(project_id):
    project = Project.find(Project.id==project_id)
    if not project:
        return
    else:
        project = project[0]

    tasks = Task.find(Task.project_id==project.id,
                      Task.usernames!='',
                      joined_load=['users'])

    steps = {}
    for tsk in tasks:
        steps.setdefault(tsk.step, [])
        steps[tsk.step].append(tsk)

    #for step, users in steps.items():
    #    steps[step] = sorted(set(users), key=lambda x: x.shortname or x.code)

    roles = {}
    for step, tasks in steps.items():
        if not step:
            continue
        if step in DEPARTMENTS:
            dept = DEPARTMENTS[step]
        else:
            dept = Department(step)
            DEPARTMENTS[step] = dept

        roles[step] = {}
        for tsk in tasks:
            for usr in tsk.users:
                roles[step].setdefault(usr.id, {'user': usr, 'dates': []})
                if tsk.updated_at:
                    roles[step][usr.id]['dates'].append(tsk.updated_at)

    role_records = []
    for step, user_entries in roles.items():
        for user_entry in user_entries.values():
            if user_entry['dates']:
                dates = sorted(user_entry['dates'])
                start, end = dates[0], dates[-1]
            else:
                start, end = None, None
            args = {
                'department': DEPARTMENTS[step],
                'user': user_entry['user'],
                'project': project,
                'start_date': start,
                'end_date': end,
                'step': step
            }
            role = Role(**args)
            role_records.append(role)

    project.commit()
    return role_records

if __name__=='__main__':
    projects_with_tasks = execute_query('SELECT project_id FROM Task')
    projects_with_tasks = sorted(set([x['project_id'] for x in projects_with_tasks]))

    for project_id in projects_with_tasks:
        do_it(project_id)