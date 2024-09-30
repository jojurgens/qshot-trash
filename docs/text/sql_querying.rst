SqlAlchemy Querying
**************************

.. Warning::
 Read the page on :ref:`my-reference-label`, or you may DESTROY Qshot.

.. contents::
    :local:

Here are a few quick examples to give a basic idea of how querying works:

  >>> import _qshot_bootstrap
  >>> _qshot_bootstrap.setup_test_environment()
  >>> from qshot.sql.model import Project, Asset, Sequence, Shot
  ...
  >>> projects = Project.find(Project.code=='big_buck_bunny')
  >>> project = projects[0]
  >>> project
  Project(name='Big Buck Bunny', code='big_buck_bunny', id=98)

Note the use of '==' instead of '='. The arguments are *not* keyword arguments,
They are turned into Sql expression when the query is executed, so that
``Project.code.like_('rabb%','squirrel%'])`` for example, becomes
```Project`.code LIKE 'rabb%' OR Project`.code LIKE 'squirrel%`` in Sql.

Using ``find``, we can do a lot of advanced operations that can't be written with standard keyword arguments: ::

    Shot.find(Shot.cut_duration < 100) # Shots that are *less than* 100 frames
    Shot.find(Shot.cut_duration > 100) # More than 100 frames
    Shot.find(Shot.cut_duration != 100)# Shots that have any length except 100 frames
    Shot.find(Shot.cut_duration.in_(100,200,300))   # Shots that are 100, 200 or 300 frames
    Shot.find(Shot.cut_duration.notin_(100,200,300)) # Shots that are NOT 100, 200 or 300 frames

You can use standard keyword arguments with the ``find_by`` method. The following will give the same results: ::

    Asset.find(Asset.code=='rabbit', Asset.project==project)
    Asset.find_by(code='rabbit', project=project)

In Sql, both are turned into a query like this: ::

    SELECT * FROM Asset
    WHERE Asset.retired=FALSE
        AND Asset.code = 'rabbit'
        AND Asset.project_id = 98


Session query methods
-----------------------------------

The Qshot's SqlAlchemy session has a couple of helper classes to make writing queries easier:

By default, the way to do a query in SqlAlchemy is to create a query object and
then apply filters to it. The database isn't hit until you call ``all()``, `first()`,
``one()`` or similar on it: ::

    query = Shot.query(Shot, joinedload=['assets'])
	            .filter(Shot.projectname=='knutsen',
                        Shot.seqname=='q001.0')
    shots = query.all()

The ``find()`` method simply wraps this in a single function call, with no need to call ``all()``: ::

    shots = Shot.find(Shot.projectname=='knutsen',
                      Shot.seqname=='q001.0',
                      Shot.cut_duration < 10)

If you need more control over how the query is constructed, you should use ``query()``.
For example, you can add more filters to the query object, rather than writing everything as one call to `find()`::

    query = query.filter(Shot.cut_duration < 10)

Most of the time, though, ``find()`` should be enough for straightforward search queries.

``find()`` and ``query()`` take a couple of arguments:

* **joined_load** - Fetch related records. Described below.
* **order_by** - Adds an ``order_by`` clause to the query.
* **retired** - Include retired records in the result set
**find_one()** - Same as ``find``, but raises an exception if the result isn't exactly one record.
**find_by()** - Similar to ``find()``, but takes keyword arguments instead of positional arguments: ::

**find_columns()**
    Specify which database columns to return. The result is a dict, rather than a complete record instance::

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


Common Filter Operators
-----------------------

Here's a rundown of some of the most common operators used by the find and filter methods

**equals**
::

    User.find(User.name == 'ed')

**not equals** ::

    User.find(User.name != 'ed')

**LIKE** ::

    User.find(User.name.like('%ed%'))

**IN** ::

    User.find(User.name.in_(['ed', 'wendy', 'jack']))

    # works with query objects too:
    User.find(User.name.in_(
        User.query(User.name).filter(User.name.like('%ed%'))
    ))

**NOT IN** ::

    User.find(~User.name.in_(['ed', 'wendy', 'jack']))

**IS NULL** ::

    User.find(User.name == None)

**IS NOT NULL** ::

    User.find(User.name != None)

**IS NULL or =""** ::

    User.find(or_(User.name == None, User.name==''))

**IS NOT NULL and !=""** ::

    User.find(User.name != None, User.name != '')

**match** ::

    Project.find(Project.name.match('bunny'))


And/or/not
-----------------------

::

You can nest filters using conjunctions - ``and_``, ``or_`` and `not`: ::

    kutoppen = Project.find_one(Project.code=='kutoppen')
    q = Task.query().filter(Task.project==kutoppen,
        or_(and_(Task.step=='render', Task.status!='fin'),
            and_(Task.step=='comp', Task.status=='ip')))

The result is a query like this: ::

    SELECT `Task`.id, task.code FROM `Task`
    WHERE `Task`.retired=False
        AND `Task`.project_id = 999
        AND (`Task`.step = 'render'  AND `Task`.status != 'fin'
            OR `Task`.step = 'comp' AND `Task`.status = 'ip')


Relational queries
-----------------------------------

How to perform relational queries is a bit too complex to cover in much details
here. We will just provide a few samples here - please refer to the official
SqlAlchemy docuimentation for more.

http://docs.sqlalchemy.org/en/latest/orm/tutorial.html#querying-with-joins
http://docs.sqlalchemy.org/en/latest/orm/query.html#sqlalchemy.orm.query.Query.join
::

    >>> project = Project.find_one(Project.code=='big_buck_bunny')
    >>> seq = Sequence.find(Sequence.project==project)[0]
    >>> shot = seq.shots[0]

**Get versions, with eager loaded shots:** ::

    >>> version = Version.query(joinedload='shot').filter(V.shot==shot).first()
    >>> version
    Version(code='08_a-team_001_anim (002)', id=1)
    >>> version.shot
    Shot(code='08_a-team_001', id=1757)

The SQL generated by the query looks something like this:

.. code-block:: sql

    SELECT `Version`.id,  ... `Shot_1`.id
      FROM `Version` LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `Version`.shot_id
      WHERE `Version`.retired = False AND `Version`.shot_id = 1757

**Get specific column from Version and linked shot:** ::

    >>> Version.query(S.id, S.code.label('shotname'), V.code, V.shot_id)\
    ...        .filter(V.shot==shot).first()
    (873L, u'q002.0_s002.0', u'08_a-team_001_anim (002)', 1757L)

.. code-block:: sql

    SELECT `Shot`.id, `Shot`.code AS shotname, `Version`.code, `Version`.shot_id
    FROM `Shot`, `Version`
    WHERE `Version`.retired=FALSE
        AND `Version`.shot_id = 1757

**Find sequences where any of the linked shots have the tag '2d sequence':** ::

    Sequence.query().filter(Sequence.project==project)\
                    .join(Sequence.shots).filter(Shot.tagstr.like('%2d sequence%'),
                                                 Shot.retired==False)

.. code-block:: sql

    SELECT * FROM `Sequence`
        INNER JOIN `Shot` ON `Shot`.sequence_id = `Sequence`.id
    WHERE `Sequence`.retired = TRUE
        AND `Sequence`.project_id = 98
        AND `Shot`.tagstr LIKE '%2d sequence%'
        AND `Shot`.retired = false

Another way to achieve the same result: ::

    Sequence.query().filter(Sequence.projectname=='solan3',
                            Shot.sequence_id==Sequence.id,
                            Shot.tagstr.like('%2d sequence%'),
                            Shot.retired==False)

**Filter shots by version date**

Find all shots in project 'kutoppen' where any version belonging to that
shot is newer than a certain date. ::

    Shot.query(precommit=False)\
        .join(Shot.versions)\
        .filter(Version.newest > '2018-01-01')\
        .group_by(Shot.id)\
    	.order_by(Shot.code)

.. code-block:: sql

    SELECT `Shot`.*
    FROM   `Shot`
           INNER JOIN `Version`
                   ON `Shot`.id = `Version`.shot_id
    WHERE  ( `Shot`.retired != true
              OR `Shot`.retired IS NULL )
           AND `Version`.newest > '2018-01-01'
    GROUP  BY `Shot`.id
    ORDER  BY `Shot`.code


**Filter shots by linked assets:** ::

  Shot.query().join('assets')\
              .filter(Asset.code.in_('chinchilla', 'flyingsquirrel'),
                                     Shot.project==project))

.. code-block:: sql

    SELECT `Shot`.*
    FROM `Shot`
        INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`Shot_id`
        INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
    WHERE `Shot`.retired = FALSE
        AND `Asset`.code IN ('chinchilla', 'flyingsquirrel')
        AND `Shot`.projectname = 'big_buck_bunny'


**Filter shots by tasks**

Here's a big one: Find shots that are currently being animated, but that has
assets where the rig isn't done yet. Note the use of table aliases, which is
required when referencing the same table more than once in a query.::

  from sqlalchemy.orm import aliased
  Task2 = aliased(Task)
  Task.query().join(Task.shot)\
              .join(Shot.assets)\
              .join(Task2, Asset.tasks)\
              .filter(Task.step=='anim', Task.status=='ip',
                      Task2.step=='rig', Task2.status!='fin')

.. code-block:: sql

  SELECT `Task`.* FROM `Task`
     INNER JOIN `Shot` ON `Shot`.id = `Task`.shot_id
     INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`Shot_id`
     INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
     INNER JOIN `Task` AS `Task_1` ON `Asset`.id = `Task_1`.asset_id
  WHERE `Task`.step = 'anim'
  	  AND `Task`.status = 'ip'
  	  AND `Task_1`.step = 'rig'
  	  AND `Task_1`.status != 'fin'

or... ::

    Shot.query().join(Shot.tasks)\
                .join(Shot.assets)\
                .join(Task2, Asset.tasks)\
                .filter(Task.step=='anim', Task.status=='ip',
                        Task2.step=='rig', Task2.status!='fin')

.. code-block:: sql

    SELECT `Shot`.* FROM `Shot`
        INNER JOIN `Task` ON `Shot`.id = `Task`.shot_id
        INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`Shot_id`
        INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
        INNER JOIN `Task` AS `Task_1` ON `Asset`.id = `Task_1`.asset_id
    WHERE `Task`.step = 'anim'
        AND `Task`.status = 'ip'
        AND `Task_1`.step = 'rig'
        AND `Task_1`.status != 'fin'

############################################################

::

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