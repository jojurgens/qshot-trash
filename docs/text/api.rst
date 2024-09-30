Api
**************************

.. Warning::
 Read the page on :ref:`my-reference-label`, or you may DESTROY Qshot.

.. contents::
 :local:

Creating projects
=========================

This is more or less how it's done
::
 >>> import _qshot_bootstrap
 >>> _qshot_bootstrap.setup_test_environment()
 >>> import qshot.api as api
 ...
 >>> projects = [
 ...     api.create_project(name = 'Feature Film 1',
 ...                        code = 'feature',
 ...                        project_type = 'Feature Film'),
 ...     api.create_project('Feature Film 2',
 ...                        project_type='Feature Film'),
 ...     api.create_project('My Commercial',
 ...                        project_type='Commercial'),
 ...     api.create_project('My Design project',
 ...                        project_type='Design')]
 ...
 >>> projects
 [Project(name='Feature Film 1', code='feature', id=1),
  Project(name='Feature Film 2', code='feature_film_2', id=2),
  Project(name='My Commercial', code='my_commercial', id=3),
  Project(name='My Design project', code='my_design_project', id=4)]

Once we've created the projects, we can try to search for them using ``api.find()``.
We will cover searching in greater detail later, vbut here are some quick examples: ::

 >>> api.find('Project')
 ['<ProjectEntity feature (1)>', '<ProjectEntity feature_film_2 (2)>',
  '<ProjectEntity my_commercial (3)>', '<ProjectEntity my_design_project (4)>']
 ...
 >>> api.find('Project', project_type='Feature Film')
 ['<ProjectEntity feature (1)>', '<ProjectEntity feature_film_2 (2)>']
 ...
 >>> api.find('Project', [['code', 'startswith', 'feature']])
 ['<ProjectEntity feature (1)>', '<ProjectEntity feature_film_2 (2)>']
 ...
 >>> api.find('Project', [['project_type', 'is', ['Commercial','Design']]])
 ['<ProjectEntity my_commercial (3)>', '<ProjectEntity my_design_project (4)>']


.. Note::
 While the ``create`` functions return the full SqlAlchemy records,
 ``api.find()`` returns Entity instances. We'll explain what this means later,
 but for now - if you want to get the same entities as SqlAlchemy records,
 use SqlAlchemy's filter syntax:

::

 >>> from qshot.sql.model import Project
 >>> Project.find()
 [Project(name='Feature Film 1', code='feature', id=1),
  Project(name='Feature Film 2', code='feature_film_2', id=2),
  Project(name='My Commercial', code='my_commercial', id=3),
  Project(name='My Design project', code='my_design_project', id=4)]
 ...
 >>> Project.find(Project.project_type=='Feature Film')
 [Project(name='Feature Film 1', code='feature', id=1),
  Project(name='Feature Film 2', code='feature_film_2', id=2)]
 ...
 >>> Project.find(Project.project_type.startswith('feature'))
 [Project(name='Feature Film 1', code='feature', id=1),
  Project(name='Feature Film 2', code='feature_film_2', id=2)]
 ...
 >>> Project.find(Project.project_type.in_(['Commercial','Design']))
 [Project(name='My Commercial', code='my_commercial', id=3),
  Project(name='My Design project', code='my_design_project', id=4)]


Adding assets and shots
----

 >>> assets = [
 ...   api.create_asset('billy', type='Char', project=projects[0]),
 ...   api.create_asset('bobby', type='Char', project=projects[0]),
 ...   api.create_asset('house', type='Set', project=projects[0])]
 ...
 >>> assets
 [Asset(code='billy', id=1), Asset(code='bobby', id=2), Asset(code='house', id=3)]

Each ``Project`` instance has a list of assets belonging to that
project - and

You can access the parent project on each asset through ``Asset.project``, and
get a list of all assets belonging to the project through ``Project.assets``. ::

 >>> assets[0].project
 Project(name='Feature Film 1', code='feature', id=1)
 ...
 >>> projects[0].assets
 [Asset(code='billy', id=1), Asset(code='bobby', id=2), Asset(code='house', id=3)]
 ...
 >>> projects[1].assets
 []

Finally, let's create a sequence and a couple of shots. Again, the sequence is
linked to one project an can have links to multiple shots. Each shot is linked
to one project and one sequence. ::

 >>> sequence = api.create_sequence('q001.0', project=projects[0])
 >>> sequence
 Sequence(code='q001.0', id=1)
 >>> shots = [
 ...     api.create_shot('q001.0_s001.0', project=projects[0], sequence=sequence),
 ...     api.create_shot('q001.0_s002.0', project=projects[0], sequence=sequence),
 ...     api.create_shot('q001.0_s003.0', project=projects[0], sequence=sequence)]
 ...
 >>> shots
 [Shot(code='q001.0_s001.0', id=1),
  Shot(code='q001.0_s002.0', id=2),
  Shot(code='q001.0_s003.0', id=3)]
 ...
 >>> sequence.shots
 [Shot(code='q001.0_s001.0', id=1),
  Shot(code='q001.0_s002.0', id=2),
  Shot(code='q001.0_s003.0', id=3)]
 ...
 >>> shots[0].sequence
 Sequence(code='q001.0', id=1)
 ...
 >>> projects[0].sequences
 [Sequence(code='q001.0', id=1)]
 ...
 >>> projects[0].shots
 [Shot(code='q001.0_s001.0', id=1),
  Shot(code='q001.0_s002.0', id=2),
  Shot(code='q001.0_s003.0', id=3)]

Complete example
----
::

 import _qshot_bootstrap
 _qshot_bootstrap.setup_test_environment()

 import qshot.api as api
 import qshot.api.api_constants as c
 import qshot.sql.model as m

 project = api.create_project(name = 'Feature Film 1',
                              code = 'feature',
                              project_type = 'Feature Film')

 assets = {}
 for code, asstype in (('billy', 'Char'), ('bobby', 'Char'), ('house', 'set')):
    assets[code] = api.create_asset(code, type=asstype, project=project)

 sequence = api.create_sequence('q001.0', project=project)

 shots = [
  api.create_shot('q001.0_s001.0', project=project,
                  sequence=sequence, cut_in=1, cut_out=98),
  api.create_shot('q001.0_s002.0', project=project
                  sequence=sequence, cut_in=99, cut_out=157),
  api.create_shot('q001.0_s003.0', project=project,
                  sequence=sequence, cut_in=158, cut_out=200)]

 tasks = {}
 for step in ('design', 'model', 'rig'):
    tasks[step] = api.create_task(assets['billy'], step=step, status='wtg')

 api.create_note(subject = 'A note on the design',
                 content = 'Needs a lot more blue',
                 step = 'design',
                 project = project,
                 assets = assets['billy'],
                 tasks = tasks['design'])


Searching
=========================

A bunch of examples of searches we can make after running the above ``Complete Example``.

Use positional arguments for simple ``x equals y`` queries. You can pass a list
of values to search for entities with any of those values. ::

  >>> api.find('Asset', code='bobby')
  ['<AssetEntity bobby (feature/2)>']
  >>> api.find_one('Asset', code='bobby')
  <AssetEntity bobby (feature/2)>
  >>> api.find('Asset', code=['bobby','billy'])
  ['<AssetEntity billy (feature/1)>', '<AssetEntity bobby (feature/2)>']


For more complex queries, Qshot provides a filtering syntax (very similar to Shotgun's): ::

  >>> api.find('Asset', [['code','is_not', 'bobby'],
  ...                    ['type', 'is', 'Char']])
  ['<AssetEntity billy (feature/1)>']
  ...
  >>> api.find('Asset', [['code', 'startswith', 'kitchen_']])
  ['<AssetEntity kitchen_fork (feature/6)>', '<AssetEntity kitchen_knife (feature/5)>']

Finally, condition dicts allow us to build a much more complex query with clauses
joined by AND or OR: ::

  >>> api.find('Asset', {
  ...     'operator': 'any',
  ...     'conditions':[{
  ...         'operator': 'all',
  ...         'conditions': [['code','is_not', 'bobby'],
  ...                        ['type', 'is', 'Char']]
  ...         },{
  ...         'operator': 'all',
  ...         'conditions': [['code', 'startswith', 'kitchen_']]
  ...         }
  ...     ]})
  ...
  ['<AssetEntity billy (feature/1)>',
   '<AssetEntity kitchen_fork (feature/6)>',
   '<AssetEntity kitchen_knife (feature/5)>']

Now, let's look at filtering more in detail...

Filter Syntax
..........................

::

 api.find('Shot', [['length', 'larger_than', 100],
                   [length', 'smaller_than', 100],
                   ['sequence', 'is', ['seq4', 'seq5'],
                   ['project': 'is', 'my_happy_project']])

Blablabla

Conditions can be a bit difficult to write by hand, but provide a lot of control
over queries. They are generated automatically when filtering in Qshot.

::

  # A complex condition which will find all shots that...
  #  * Belong to the project solan3
  #  * Are in sequence q002.0
  #  * Do NOT have Ludvig in them{
  #  * Use the Reodor House ext set  'operator': 'all',
  #  * Shoot task is approved  'conditions': [
  #  * Comp task is NOT Approved, Omit, Wishlist or Final

  {
     'operator': 'and',
     'conditions': [
        {
            'operator': 'and',
            'conditions': [
               ['sm_puppet', 'not_contains', u'Solan'],
               ['location', 'is', u'Reodor House ext.'],
               ['sequence_id', 'is', 2347],
               ['project_id', 'is', 408]
               ],
            },
         {
             'path': 'Shot.tasks',
             'operator': 'and',
             'conditions': [
                 {
                     'operator': 'and',
                     'conditions': [
                         ['status', 'is', ['apr', 'fin']],
                         ['step', 'is', 'shoot'],
                         ['project_id', 'is', 408],
                         ['link_type', 'is', 'Shot']
                     ]
                  },
                 {
                     'operator': 'and',
                     'conditions': [
                         ['status', 'is_not', ['apr', 'wish', 'fin', 'omt']],
                         ['step', 'is', 'comp'],
                         ['project_id', 'is', 408],
                         ['link_type', 'is', 'Shot']
                     ]
                 }
             ]
         }
     ]
  }

