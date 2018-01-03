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
