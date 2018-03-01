Advanced SqlAlchemy
========================================

Persistence
-----------------------

SqlAlchemy object are persistent - meaning that for every database row, only *one* instance exists. For example... ::

   >>> bunny = Project.find_one(Project.code=='big_buck_bunny')
   >>> shot_a = bunny.shots[0]
   >>> shot_a
   Shot(code='08_a-team_001', id=1757)
   >>>
   >>> shot_b = Shot.find_one(Shot.id==shot_a.id)
   >>> shot_b
   Shot(code='08_a-team_001', id=1757)
   >>>
   >>> shot_a is shot_b
   True
   >>> shot_a.description = 'Opening Shot'
   >>> shot_b.description
   'Opening Shot'

Even though we use different strategies above for getting hold of the shot, the actual Python object that is returned is the same in each case.

Note that qshot.api.Entity instances - which act similarly to SlqAlchemy records, are *not* persistent - each time you fetch something from the database, you get a *new* instance that does not share any data with other instances of the same shot. That's simply too much work to implement at this point, sorry


Introspection
-----------------------

The Qshot model classes provide basic introspection through the ``get_metadata`` helper method on each table class. ::

    >>> m.Asset.get_metadata('code')
    {'name': 'code', 'type': 'String'}
    ...
    >>> m.Asset.get_metadata('description')
    {'name': 'description', 'type': 'Unicode'}
    ...
    >>> m.Asset.get_metadata('shots')
    {'name': 'shots',
     'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
     'type': 'many_to_many'}
    ...
    >>> m.Asset.get_metadata('shots', detailed=True)
    {'collection': 'list',
     'default': None,
     'many_to_many': True,
     'name': 'shots',
     'nullable': False,
     'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
     'type': 'RelationshipProperty',
     'uselist': True}


Why is SqlAlchemy so slow?
-----------------------

As explained above, Qshot performs a commit for every single query. This gurantees that you always have the latest data, but it can make things a lot slower. *A lot*. It has been designed that way to ensure that the latest data from the database is always shown in the Qshot gui.

The auto-commit functionality will eventually be removed, so you should always issue ``commit()`` when you want to be 100% certain that you have the latest data if you're writing a long-running script, such as a gui.

For example, normally this would be nice and fast: ::

  shots = Shot.find(Shot.projectname=='knutsen', joinedload=['assets'])
  for s in shots:
     s.assets

Here, the Asset records are fetched as part of the shot query. When you access them in the loop, they're already in memory, so SqlALchemy doesn't need to fetch them.

But if you perform any other query after fetching the shots... ::

  shots = Shot.find(Shot.projectname=='knutsen', joinedload=['assets'])
  sequences = Sequence.find(Shot.projectname=='knutsen')
  for s in shots:
     s.assets

When you do the sequence query, the session is committed. Once this is done, SqlALchemy will fire off new database querues for every single iteration of the loop when you access ``shot.assets``.

To avoid this, perform all subsequent queries with ``precommit=False``.

  shots = Shot.find(Shot.projectname=='knutsen', joinedload=['assets'])
  sequences = Sequence.find(Shot.projectname=='knutsen', precommit=False)
  for s in shots:
     s.assets

But, like I said, automatic commit will be removed in the future.


Threading
-----------------------

By default, Qshot uses the same session all the time - meaning it establishes a single database connection, and each record only exists as a single instance in memory. This means that you can expect Python to crash pretty much IMMEDIATELY if you try to use SqlALchemy classes in a thread. There are ways to avoid this, but let's leave that for another day