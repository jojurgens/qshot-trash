Api (Incomplete)
**************************

.. contents::
    :local:

A lot of this is completely imaginary - writing these doc are part of the design process




Api
==================

Creating records
-----------------------

This is more or less how it's done
::
    import qshot.api.all as api
    project = api.create('Project', 'my_happy_project')
    project.update(type='commercial', technique='3d')

    sequence = api.create('Sequence', 'seq1', project=project)

    shots = api.create('Shot', 'seq1_shot1', , sequence=sequence)
    # or
    shots = api.create_many('Shot', [{'code: 'seq1_shot1', 'title': 'length': 291, sequence=sequence},
                                     {'code: 'seq1_shot1', 'title': 'length': 291},sequence=sequence}]))

Searching
-----------------------

The design of this hasn't been settled at all

Basic use:
.....................

::

    >>> import qshot.api.all as api
    >>> project = api.find('Project', code='my_happy_project')
    >>> project
    <QueryResult>
    ...
    >>> project.data[0]
    {'entity_type': 'Project', 'code': 'my_happy_project', 'id': 387 ... }
    ...
    >>> # or maybe...
    >>> project.data[0]
    Entity('Project', code='my_happy_project', id=387)

    >>> project.records[0]
    <qshot.sql.model.Project>

    sequence = api.find('Sequence', project=project, code='seq1')
    shots = api.find('Shot', sequence=sequence)

Fetching relatives:
.....................

    >>> shots = project.get('shots')
    >>> shots
    <QueryResult>
    ...
    >>> shots.data
    [{'code': 'seq1_shot1', 'entity_type': 'Shot', 'id': 237 ...},
     {'code': 'seq1_shot2', 'entity_type': 'Shot', 'id': 238 ...},
     {'code': 'seq1_shot3', 'entity_type': 'Shot', 'id': 239 ...}]
    ...
    >>> # or maybe...
    EntityList('Shot')
    >>> EntityList.data
    [{'code': 'seq1_shot1', 'entity_type': 'Shot', 'id': 237 ...},
     {'code': 'seq1_shot2', 'entity_type': 'Shot', 'id': 238 ...},
     {'code': 'seq1_shot3', 'entity_type': 'Shot', 'id': 239 ...}]
    >>> # or maybe...
    >>> EntityList.data
    [ShotEntity{'seq1_shot1', 237),
     ShotEntity{'seq1_shot2', 238),
     ShotEntity{'seq1_shot3', 239)]


Filter syntax
.....................

Qshot's api uses a query language that allows us to express very advaned queries. This is used by Qshot's guis, and can also be used by web apis


Basic filters:
.....................

::

  api.find('Shot', [['length', 'larger_than', 100],
                    [length', 'smaller_than', 100],
                    ['sequence', 'is', ['seq4', 'seq5'],
                    ['project': 'is', 'my_happy_project']])

Advanced conditions
.....................

Just to show off, here's an example of an advanced condition filter. These can be quite difficult to write by hand, but provide a lot of control over queries. They are generated automatically when filtering in Qshot

Find all shots that...

* Belong to solan2
* Are in sequence q002.0
* Do NOT have Ludvig in them
* Use the Reodor House ext set
* Shoot task is approved
* Comp task is NOT Approved, Omit, Wishlist or Final ::

    {'conditions':
     [{'operator': 'and',
       'conditions': [['sm_puppet', 'not_contains', u'Solan'],
                      ['location', 'is', u'Reodor House ext.'],
                      ['sequence_id', 'is', 2347],
                      ['project_id', 'is', 408]],
       },
      {'path': 'Shot.tasks',
       'operator': 'and',
       'conditions': [{'conditions': [['status', 'is', ['apr', 'fin']],
                                      ['step', 'is', 'shoot'],
                                      ['project_id', 'is', 408],
                                      ['link_type', 'is', 'Shot']],
                       'operator': 'and'},
                      {'conditions': [['status', 'is_not', ['apr', 'wish', 'fin', 'omt']],
                                      ['step', 'is', 'comp'],
                                      ['project_id', 'is', 408],
                                      ['link_type', 'is', 'Shot']],
                       'operator': 'and'}]}
      ],
     'operator': 'all'}



Creating records
============================================

This is more or less how it's done
::
    >>> import qshot.api.all as api
    >>> project = api.create('Project', 'my_happy_project')
    project
    <Entity('Project', 'my_happy_project', id=1)
    >>> # or
    project
    qshot.sql.model.Project(,,)
    project.update(type='commercial', technique='3d')
    project.data


    api.create('Sequence', 'seq1', project=project)
    Entity('Sequence', 382, 'seq1')

    shots = api.create('Shot', 'seq1_shot1', , sequence=sequence)
    # or
    shots = api.create_many('Shot', [{'code: 'seq1_shot1', 'title': 'length': 291, sequence=sequence},
                                     {'code: 'seq1_shot1', 'title': 'length': 291},sequence=sequence}]))

Searching
=======================================

The design of this hasn't been settled at all

Basic use:
-----------------------------------------------

::

    >>> import qshot.api.all as api
    >>> project = api.find('Project', code='my_happy_project')
    >>> project
    <QueryResult>
    ...
    >>> project.data[0]
    {'entity_type': 'Project', 'code': 'my_happy_project', 'id': 387 ... }
    ...
    >>> project.data[0]
    Entity('Project', 'my_happy_project', 387)

    >>> project.entities[0]
    Entity('Project', 'my_happy_project', 387)

    >>> project.records[0]
    <qshot.sql.model.Project>

    sequence = api.find('Sequence', project=project, code='seq1')
    shots = api.find('Shot', sequence=sequence)

Fetching relatives:
-----------------------------------------------

    >>> shots = project.get('shots')
    >>> shots
    <QueryResult>
    ...
    >>> shots.data # (dicts with raw data from database)
    [{'code': 'seq1_shot1', 'entity_type': 'Shot', 'id': 237 ...},
     {'code': 'seq1_shot2', 'entity_type': 'Shot', 'id': 238 ...},
     {'code': 'seq1_shot3', 'entity_type': 'Shot', 'id': 239 ...}]
    ...
    >>> shots.entities
    [ShotEntity{'seq1_shot1', 237),
     ShotEntity{'seq1_shot2', 238),
     ShotEntity{'seq1_shot3', 239)]
    ...
    >>> shots.records # (SqlAlchemy objects)
    [Shot(code='seq1_shot1', id=237),
     Shot(code='seq1_shot2', id=238),
     Shot{code='seq1_shot3', id=239)]

Updating records
----------------------------------------
::

  api.update(project,
             status = 'active'
             technique = 'stopmotion')

  api.batch_update(shotlist,
                   status = 'rejected',
                   overwrite = True)


Filter syntax
==============================

Qshot's api uses a query language that allows us to express very advanced queries. This is used by Qshot's guis, and can also be used by web apis


Basic filters:
----------------------------------------

::

  api.find('Shot', [['length', 'larger_than', 100],
                    [length', 'smaller_than', 100],
                    ['sequence', 'is', ['seq4', 'seq5'],
                    ['project': 'is', 'my_happy_project']])

Advanced conditions
----------------------------------------

Just to show off, here's an example of an advanced condition filter. These can be quite difficult to write by hand, but provide a lot of control over queries. They are generated automatically when filtering in Qshot

Find all shots that...

 * Belong to solan2
 * Are in sequence q002.0
 * Do NOT have Ludvig in them
 * Use the Reodor House ext set
 * Shoot task is approved
 * Comp task is NOT Approved, Omit, Wishlist or Final ::

    {'conditions':
     [{'operator': 'and',
       'conditions': [['sm_puppet', 'not_contains', u'Solan'],
                      ['location', 'is', u'Reodor House ext.'],
                      ['sequence_id', 'is', 2347],
                      ['project_id', 'is', 408]],
       },
      {'path': 'Shot.tasks',
       'operator': 'and',
       'conditions': [{'conditions': [['status', 'is', ['apr', 'fin']],
                                      ['step', 'is', 'shoot'],
                                      ['project_id', 'is', 408],
                                      ['link_type', 'is', 'Shot']],
                       'operator': 'and'},
                      {'conditions': [['status', 'is_not', ['apr', 'wish', 'fin', 'omt']],
                                      ['step', 'is', 'comp'],
                                      ['project_id', 'is', 408],
                                      ['link_type', 'is', 'Shot']],
                       'operator': 'and'}]}
      ],
     'operator': 'all'}




More about the Api
==================

Creating records
-----------------------

This is more or less how it's done
::
    import qshot.api.all as api
    project = api.create('Project', 'my_happy_project')
    project.update(type='commercial', technique='3d')

    sequence = api.create('Sequence', 'seq1', project=project)

    shots = api.create('Shot', 'seq1_shot1', , sequence=sequence)
    # or
    shots = api.create_many('Shot', [{'code: 'seq1_shot1', 'title': 'length': 291, sequence=sequence},
                                     {'code: 'seq1_shot1', 'title': 'length': 291},sequence=sequence}]))

Searching
-----------------------

The design of this hasn't been settled at all

Basic use:
.....................

::

    >>> import qshot.api.all as api
    >>> project = api.find('Project', code='my_happy_project')
    >>> project
    <QueryResult>
    ...
    >>> project.data[0]
    {'entity_type': 'Project', 'code': 'my_happy_project', 'id': 387 ... }
    ...
    >>> # or maybe...
    >>> project.data[0]
    Entity('Project', code='my_happy_project', id=387)

    >>> project.records[0]
    <qshot.sql.model.Project>

    sequence = api.find('Sequence', project=project, code='seq1')
    shots = api.find('Shot', sequence=sequence)

Fetching relatives:
.....................

    >>> shots = project.get('shots')
    >>> shots
    <QueryResult>
    ...
    >>> shots.data
    [{'code': 'seq1_shot1', 'entity_type': 'Shot', 'id': 237 ...},
     {'code': 'seq1_shot2', 'entity_type': 'Shot', 'id': 238 ...},
     {'code': 'seq1_shot3', 'entity_type': 'Shot', 'id': 239 ...}]
    ...
    >>> # or maybe...
    EntityList('Shot')
    >>> EntityList.data
    [{'code': 'seq1_shot1', 'entity_type': 'Shot', 'id': 237 ...},
     {'code': 'seq1_shot2', 'entity_type': 'Shot', 'id': 238 ...},
     {'code': 'seq1_shot3', 'entity_type': 'Shot', 'id': 239 ...}]
    >>> # or maybe...
    >>> EntityList.data
    [ShotEntity{'seq1_shot1', 237),
     ShotEntity{'seq1_shot2', 238),
     ShotEntity{'seq1_shot3', 239)]


Filter syntax
.....................

Qshot's api uses a query language that allows us to express very advaned queries. This is used by Qshot's guis, and can also be used by web apis


Basic filters:
.....................

::

  api.find('Shot', [['length', 'larger_than', 100],
                    [length', 'smaller_than', 100],
                    ['sequence', 'is', ['seq4', 'seq5'],
                    ['project': 'is', 'my_happy_project']])

Advanced conditions
.....................

Just to show off, here's an example of an advanced condition filter. These can be quite difficult to write by hand, but provide a lot of control over queries. They are generated automatically when filtering in Qshot

Find all shots that...

* Belong to solan2
* Are in sequence q002.0
* Do NOT have Ludvig in them
* Use the Reodor House ext set
* Shoot task is approved
* Comp task is NOT Approved, Omit, Wishlist or Final ::

    {'conditions':
     [{'operator': 'and',
       'conditions': [['sm_puppet', 'not_contains', u'Solan'],
                      ['location', 'is', u'Reodor House ext.'],
                      ['sequence_id', 'is', 2347],
                      ['project_id', 'is', 408]],
       },
      {'path': 'Shot.tasks',
       'operator': 'and',
       'conditions': [{'conditions': [['status', 'is', ['apr', 'fin']],
                                      ['step', 'is', 'shoot'],
                                      ['project_id', 'is', 408],
                                      ['link_type', 'is', 'Shot']],
                       'operator': 'and'},
                      {'conditions': [['status', 'is_not', ['apr', 'wish', 'fin', 'omt']],
                                      ['step', 'is', 'comp'],
                                      ['project_id', 'is', 408],
                                      ['link_type', 'is', 'Shot']],
                       'operator': 'and'}]}
      ],
     'operator': 'all'}