##from qclock.api.filemaker import execute_fm_query

def validate_activities():
    qa_activities          = execute_fm_query('SELECT * FROM qa_activities')
    qa_activitiesstudio    = execute_fm_query('SELECT * FROM qa_activitiesstudio',
                                              admin_user=True)
    qa_activities_category = execute_fm_query('SELECT * FROM qa_activitiescategory',
                                              admin_user=True)
    qa_projects            = execute_fm_query('SELECT * FROM qa_projects')

    qa_activitiesstudio    = {x['id']: x for x in qa_activitiesstudio}
    qa_activities_category = {x['id']: x for x in qa_activities_category}
    qa_projects            = {x['id']: x for x in qa_projects}

    errors = []
    valid_activities = []
    no_studioactivity = []
    no_project = []
    wrong_studioactivity = []
    wrong_project = []
    for ac in qa_activities:
        if ac['imported_hours'] is not None:
            ac['imported_hours'] = float(ac['imported_hours'])

        has_wrongness = False
        if ac['project_id'] is None:
            errors.append('project_id is NULL on activity %i/%s' % (ac['id'], ac['label']))
            has_wrongness = True
            no_project.append(ac)
        elif ac['project_id'] not in qa_projects:
            errors.append('Unknown `project_id` %i on activity %i/%s'
                          % (ac['project_id'], ac['id'], ac['label']))
            has_wrongness = True
            wrong_project.append(ac)
        else:
            ac['project'] = qa_projects.pop(ac['project_id'])

        if ac['activitiesstudio_id'] is None:
            errors.append('activitiesstudio_id is NULL on activity %i/%s' % (ac['id'], ac['label']))
            has_wrongness = True
            no_studioactivity.append(ac)
        elif ac['activitiesstudio_id'] not in qa_activitiesstudio:
            errors.append('Unknown `activitiesstudio_id` %i on activity %i/%s'
                          % (ac['activitiesstudio_id'], ac['id'], ac['label']))
            has_wrongness = True
            wrong_studioactivity.append(ac)
        else:
            ac['activities_studio'] = qa_activitiesstudio.pop(ac['activitiesstudio_id'])

        if not has_wrongness:
            valid_activities.append(ac)

    print('%i errors' % len(errors))
    print('Found %i activities' % len(qa_activities))
    print('Found %i valid activities' % len(valid_activities))


def get_projects_activities():
    projects_w_activities = []
    projects_wo_activities = []

    projects = execute_fm_query('SELECT * FROM qa_projects')
    activities = execute_fm_query('SELECT * FROM qa_activities')
    activities_by_project = {}
    for ac in activities:
        activities_by_project.setdefault(ac['project_id'], [])
        activities_by_project[ac['project_id']].append(ac)
    for prj in projects:
        if activities_by_project.get(prj['id']):
            projects_w_activities.append(prj)
            prj['activities'] = activities_by_project[prj['id']]
        else:
            projects_wo_activities.append(prj)
    #for prj in projects:
    import pandas as pd
    df = pd.DataFrame
    return projects



def get_activities_with_projects(self):
	# Join with project table so that we get the project names.

	# Use JOIN, not LEFT JOIN, in order to weed out some orphans without
	# corresponding project that have been left behind and forgotten by
	# everyone in the qa_activities table

	projects = self.fm_query('SELECT prj.name AS projectname, ac.*'
							 ' FROM `qa_activities` AS ac'
							 ' JOIN `qa_projects` AS prj'
							 ' ON ac.project_id = prj.id'
							 ' ORDER BY prj.name')
	activities = self.fm_query('SELECT * FROM qa_activities')
	return projects