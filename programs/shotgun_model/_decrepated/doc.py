'''
Finding entity types
-----------------------------------------------

The ``find()`` method is available on all Entity and EntityList classes.
It searches for entities of the same type as the type of the object or class its is called from.
'''

from qshot.programs.shotgun_model import Project, Asset, Sequence, Shot

a = Asset.find() # returns assets
q = Sequence.find() # returns sequences
s = ShotList.find() # returns shots

'''
To search for any entity, use the ``find_type`` method. Unlike ``find`` we have
to specify what entity type to search for
'''

a2 = Asset.find_type('Asset') # returns assets
q2 = Asset.find_type('Sequence') # returns sequences

'''
There is no way to search for mutiple entity types at the same time.
'''

shot = pp.get_shots().first()
shot_assets = shot.find_linked('Asset')
linked_shots = shot_assets.first().find_linked('Shot')
assert any([s is shot for s in linked_shots])

'''
Most of the time, we want to restrict or search result to, for example, all assets or shots
  Shot.find()

  shotlist = Project('big_buck_bunny').get_shots()
  shotlist.find()

  shot = shotlist.first()
  shot.find()

A lot of the time, we only want to find shots that belong to the current project.
We can do this by passing ``in_project=True`` to the find method. This automatically
adds a project filter to the Shotgun filters.

  >> shotlist = shot.find(in_project=True)
  >> shotlist.query
  sg.find('Shot', [['project','is', {'type':'Project', 'id':60}]])

Adn to restrict to members of list

  >> shotlist = shot.find(in_list=True)
  >> shotlist.query
  sg.find('Shot', [['is','in', [32,33,34,35 ... ]])

Note that here we're calling ``find`` directly from the class. If we call it
from an instance - for example a list of shots - the result is limited to
shitbang shots belonging to the same project as the one the claloing shot
belongs to ahah

  from qshot.programs.shotgun_model import Project
  pp = Project('big_buck_bunny')
  shot = pp.get_shot('08_a-team_001') # returns single shot
  shot.find() # returns all shots belonging to Big Buck Bunny project

TODO:
``filter()`` runs a Shotgun query that is restricted to members of the entity
list it is called from

  shots = Project('big_buck_bunny').get_shots()
  shots.filter([['sequence', 'is', 'whatever']])
'''



'''
Default Shotgun API: ::

  user = sg.find('HumanUser', ['name', 'is', 'Ollie Johnston'])
  shot = sg.find('Shot', ['created_by', 'is', user])

qbrain with standard Shotgun filters: ::

  user = User.find(name='Ollie Johnston')
  shots = Shot.find(created_by=user)

qbrain, querying Mongo rather than Shotgun:

  shots = Shot.find({'created_by.name':'Ollie Johnston'})

sqlbrain
  from shitfun import query, User, Shot
  user = query(User).filter(first_name=='Ollie', last_name=='Johnston')
  shots = query(Shot).filter(Shot.created_by==user).all()

or ::

  query(Shot).filter(Shot.created_by==user).all()


The sql query is clearly the most complex one. However, SqlAlchemy is infinitely
more powerful than both Shotgun and MongoDb when it coems to making relational queries.

To find any linked entities by fields other than the entity's name or id, we need
to make separate queries. For example, let's say some of our animators have gone
on vacation, and we need to find all shots assigned to any of them *and* that belongs
to sequence 1, so that we can reassign them to others::

1. Get a list of users:

  inactive_users = User.find(status='inactive')  # qbrain
  # qbrain
  inactive_users = sg.find('HumanUser', [['sg_status_list', 'is', 'inactive']])  # qbrain

2. Get shots belonging to myProject/seq1::

  # qbrain:
  shots = Project.find('myProject').seq('seq1).shots(fields=['tasks']))

  # shotgun:
  project = sg.find('Project', [['name', 'is', 'myProject']])
  seq1 = sg.find('Sequence', [['code', 'is', 'seq1'], ['project', 'is', project]])
  shots = sg.find('Shot', [['sg_sequence', 'is', seq1]], fields=['tasks'])

3. Get all tasks assigned to any of the shots we've found and to inactive users

  # qbrain
  tasks = Task.find(entity__in=shots,
		    assigned_to__in=inactive_users,
		    fields=['entity'])

  # Shotgun API
  tasks = sg.find('Task',
                  [['entity', 'in', shots],
		   ['assigned_to', 'in' inactive_users]],
		   fields=['entity'])

4. Finally parse the results in Python to figure out which shots we're looking for

  # qbrain
  result = [s for s in shots \
		     if any([task for task in s['tasks'] if task in tasks])]

This queruy is a lot easier and faster when using Sql

shots = query(Shot).filter(
        Shot.tasks in query(Task).filter(
                Task.assigned_to in query(User).filter(
                        User.status == 'inactive')))

Not only is this a more straightforward query, where you can follow the path
logically from Shot to Task to User, but also no actual data has been returned
from the database, unlike the Shotgun example above where we have to make several
requests for data (users, tasks) in order to  to get hold of a lot of data in
order to build our final query. It is only when we actually request the data, that
SqlAlchemy build the SQL Query and gets the data from the server::

  shots = shots.all()
'''
