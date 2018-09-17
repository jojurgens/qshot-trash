import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment()

import qshot.api as api
import qshot.api.api_constants as c
import qshot.sql.model as m

project = api.create_project(name = 'Feature Film 1',
                             code = 'feature',
                             project_type = 'Feature Film')

assets = {}
for code, asstype in (('billy', 'Char'),
                      ('bobby', 'Char'),
                      ('house', 'set'),
                      ('kitchen', 'set'),
                      ('kitchen_knife', 'prop'),
                      ('kitchen_fork', 'prop'),
                      ('chair', 'prop')):
	assets[code] = api.create_asset(code, type=asstype, project=project)

sequence = api.create_sequence('q001.0', project=project)

shots = [
    api.create_shot('q001.0_s001.0', project=project, sequence=sequence, cut_in=1, cut_out=98),
    api.create_shot('q001.0_s002.0', project=project, sequence=sequence, cut_in=99, cut_out=157),
    api.create_shot('q001.0_s003.0', project=project, sequence=sequence, cut_in=158, cut_out=200)]

tasks = {}
for step in ('design', 'model', 'rig'):
	tasks[step] = api.create_task(assets['billy'], step=step, status='wtg')

api.create_note(subject = 'A note on the design',
                content = 'Needs a lot more blue',
                step = 'design',
                project = project,
                assets = assets['billy'],
                tasks = tasks['design'])


# Use positional arguments for simple ``x equals y`` queries.
api.find('Asset', code='bobby')
api.find_one('Asset', code='bobby')
api.find('Asset', code=['bobby','billy'])

# Use **filters** for more advanced queries
api.find('Asset', [['code','is_not', 'bobby'],
                   ['type', 'is', 'Char']])

api.find('Asset', [['code', 'startswith', 'kitchen_']])

# Finally, you can use **conditions** for advanced nested queries.
api.find('Asset', {
    'operator': 'any',
    'conditions':[{
        'operator': 'all',
        'conditions': [['code','is_not', 'bobby'],
                       ['type', 'is', 'Char']]
        },{
        'operator': 'all',
        'conditions': [['code', 'startswith', 'kitchen_']]
        }
    ]})

import os
import qshot
qshot.database_config.init(sqlite=True)
from qshot import api
import qshot.sql.model as m

username = os.getenv('USER', os.getenv('USERNAME'))
usr = api.user.create(firstname='Billy',
                      lastname='Boing',
                      shortname=username)


project = m.Project(code='movie',
                    name=u'My Movie',
                    project_type='Feature Film')
project.add_to_session(commit=True)
project

project.technique = '3d'
project.fps = 24
project.commit()


# Create another project right away
project2 = m.Project(code='commercial', name=u'My Commercial',
                    project_type='Commercial', technique='3d')
project2.add_to_session(commit=True)

# assets
billy = api.asset.create(code='billy', type='Char', project=project)
bobby = api.asset.create(code='bobby', type='Char', project=project)
larry = api.asset.create(code='larry', type='Char', project=project)
house = api.asset.create('house', type='Set', project=project)
thing = api.asset.create('thing', type='Prop', project=project)

from qshot.config_tasks import get_steps
steps = get_steps('Asset', project.code)

for asset in (billy, bobby, larry, house, thing):
	for step in steps:
		api.task.create(asset, step=step, status='wtg')
billy.tasks
