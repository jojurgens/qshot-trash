SqlAlchemy Querying
**************************

.. contents::
    :local:

Here are a few quick examples to give a basic idea of how querying works:

    >>> from qshot.sql.model import Project, Asset, Sequence, Shot
    >>> projects = Project.find(Project.code=='knutsen')
    >>> knutsen = projects[0]
    >>> knutsen
    Project(name='Knutsen & Ludvigsen', code='knutsen', id=408)
    ...
    >>> seqs = knutsen.sequences
    >>> # or
    >>> seqs = Sequence.find(Sequence.project==knutsen)

Did you notice that we use '==' instead of '='? This is because writing ``Sequence.project==knutsen`` is NOT the same as passing a keyword argument - as in ``project=knutsen``. It creates a single ``BinaryExpression`` which is passed as a positional argument. Gettit?

You can use standard keyword arguments with the ``find_by`` method. The following will give the same results - all shots with a frame length of 100: ::

  Shot.find(Shot.cut_duration==100)
  Shot.find_by(cut_duration=100)

However, using ``find`` allows you to do a lot of advanced operations that are impossible to write with standard keyword arguments: ::

  Shot.find(Shot.cut_duration < 100) # Shots that are *less than* 100 frames
  Shot.find(Shot.cut_duration > 100) # More than 100 frames
  Shot.find(Shot.cut_duration != 100)# More than 100 frames
  Shot.find(Shot.cut_duration.in_(100,200,300))# Shots that are 100, 200 or 300 frames
  Shot.find(Shot.cut_duration.notin_(100,200,300))# Shots that are NOT 100, 200 or 300 frames


And/or
-----------------------

::

   from qshot.sql.model_sqlite import Task, and_, or_
   Task.find(Task.projectname=='knutsen',
             and_(and_(Task.step=='render',
                       Task.status.notin_(['fin','omt'])),
                  and_(Task.step=='comp', Task.status == 'ip')))


Common Filter Operators
-----------------------

Here's a rundown of some of the most common operators used by the find and filter methods

**equals**
::

    User.find(User.name == 'ed')
    find_user(name='ed')

**not equals** ::

    User.find(User.name != 'ed')
    find_user(['name', 'is not', 'Ed'])
    find_user('name!=Ed')

**LIKE** ::

    User.find(User.name.like('%ed%'))
    find_user(['name', 'like', '*ed*'])

**IN** ::

    User.find(User.name.in_(['ed', 'wendy', 'jack']))
    find_user(['name', 'in', ['ed', 'wendy', 'jack']])

    # works with query objects too:
    User.find(User.name.in_(
            User.query(User.name).filter(User.name.like('%ed%'))
    ))

**NOT IN** ::

    User.find(~User.name.in_(['ed', 'wendy', 'jack']))
    find_user(['name', 'not in', ['ed', 'wendy', 'jack']])

**IS NULL** ::

    User.find(User.name == None)
    find_user(name='None') # or 'none', 'NULL', 'null'

**IS NOT NULL** ::

    User.find(User.name != None)
    find_user(['name', 'is not', None])  # or 'None', 'none', 'NULL', 'null'

**IS NULL or =""** ::

    User.find(or_(User.name == None, User.name==''))
    find_user(name='None') # or 'none', 'NULL', 'null'

**IS NOT NULL and !=""** ::

    User.find(User.name != None, User.name != '')
    find_user(['name', 'is not', None])  # or 'None', 'none', 'NULL', 'null'

**AND** ::

    from qshot.sql.model import and_
    User.find(and_(User.name == 'ed', User.fullname == 'Ed Jones'))
    find_user(name='ed', fullname='ed jones')
    find_user(['name', 'is', 'ed'], ['fullname', 'is not', 'Ed Jones'])

    # or send multiple expressions to .filter()
    User.find(User.name == 'ed', User.fullname == 'Ed Jones')

    # or chain multiple filter()/filter_by() calls
    User.query().filter(User.name == 'ed').filter(User.fullname == 'Ed Jones')

**OR** ::

    from qshot.sql.model import or_
    User.find(or_(User.name == 'ed', User.name == 'wendy'))
    find_user(['or', [['name', 'is', 'ed'], ['name', 'is', 'wendy']])
    fuck_user(['or', ['name=ed', 'name=wendy'])
    fuck_user(['or', 'name=ed, name=wendy'])
    # later, gater

**match** ::

    Project.find(Project.name.match('bunny'))


Relational queries
-----------------------------------

These are painful. Gonna write more later. ::

   # model:
    Shot.query(Shot).filter(Shot.projectname=='knutsen',
                            Task.shot_id==Shot.id,
                            Task.step=='comp',
                            Task.status=='ip')

   # sql
   SELECT `Shot`.id, `Shot`.code, ...
    FROM `Shot`, `Task`
    WHERE `Shot`.retired = 0
        AND `Shot`.projectname = 'knutsen'
        AND `Task`.shot_id = `Shot`.id
        AND `Task`.step = 'comp'
        AND `Task`.status = 'ip'


Session query methods
-----------------------------------

The Qshot SqlAlchemy session provides a couple of helper classes to make writing queries easier:

By default, the way to do a query in SqlAlchemy is to create a query object and then apply filters to it. The database isn\t hit until you call ``all()`` or ``one()`` on the query object: ::

   query = Shot.query(Shot, joinedload=['assets']).filter(Shot.projectname=='knutsen',
                                                          Shot.seqname=='q001.0')
   query = query.filter(Shot.cut_duration < 10)
   shots = query.all()

The ``find()`` method simply wraps this in a single function call, with no need to call ``all()``: ::

   shots = Shot.find(Shot.projectname=='knutsen',
                     Shot.seqname=='q001.0',
                     Shot.cut_duration < 10)

If you need more control over how the query is constructed, you should use ``query()``, while most of the time, ``find()`` should be enough.

``find()`` and ``query()`` take a couple of arguments:

* **joined_load** - Fetch related records. Described below.
* **order_by** - Adds an ``order_by`` clause to the query.
* **retired** - Include retired records in the result set

**find_one()**
 Same as ``find``, but raises an exception if the result isn't exactly one record.

**find_by()**
 Similar to ``find()``, but takes keyword arguments instead of positional arguments: ::

   shots = Shot.find_by(projectname='knutsen', seqname=='q001.0')



**find_columns()**
 Specify which database columns to return. Result is a dict, rather than a comlete record instance::

    >>> Q = Sequence
    >>> Q.find_columns(Q.code,
    >>>                Q.projectname=='big_buck_bunny')
    >>>
    [u'08_a-team', u'09_tree_trunk']
    >>>
    >>> Q.find_columns([Q.code, Q.title],
    >>>                [Q.projectname=='big_buck_bunny',
                        Q.code.like('%08%')])
    >>>
    [{'code': u'08_a-team', 'title': None}]


Lazy loading
-----------------------------------

By default, all relationships (except ``project``) are lazy loading. The attribute associated with a relationship - such as ``Project.shots``, ``Shot.tasks``, etc - contains a trigger which fires the first time the attribute is accessed. This issues a SQL call in order to load the related object or objects:

This makes loading data much faster, but has one major pitfall - since the related records are fetched when they're first acessed, you may end up sending hundreds of database calls if you do things like acessing the lazy attributes inside a loop.

For example, when looping over a bunch of shots: ::

   shots = Shot.find(Shot.project=='my_project')
   for s in shots:
       print s.assets

When you make the initial query, the assets that are linked to each shot are not loaded. So when accessing them inside the loop, SqlAlchemy issue a new database query for every single loop interation. This can make things quite slow when looping through possibly several hundred or even thousands of shots.

To specify what related columns to load, pass a list of attributes to fetch data for: ::

    shots = Shot.find(Shot.project=='my_project',
                      joinedload=['assets'])

http://docs.sqlalchemy.org/en/rel_0_9/orm/loading.html