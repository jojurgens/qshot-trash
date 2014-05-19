Database Model
**************************

This article mainly covers working directly with qShot's model, which is created with SqlAlchemy. It assumes that you have a basic understanding of how databases work, and only gives a very basic introduction to most of the SqlAlchemy functionality that is available in qShot. If you're not familiar with SqlALchemy, you're probably better off using qShot's api most of the time, instead of working directly with the model).

.. contents::
    :local:
    
QuickStart
================================================================================


1. The model
------------------------------------------------

qShot's database is made up of a number of tables that represent diferent entity types, such as projects, sequences, shots and assets. The model provides a Python representation of these tables, where each class is the equivalent to a table, and the properties on the class correspond with the table's columns. 

Take, for example, the following (abbreviated) class... ::

    class Project(EntityBase):
        __tablename__ = 'Project'

        code = Column(String(16))
        project_type = Column(String(16))
        status = Column(String(16))

This defines a table class that also exists in the database as a table. It has a number of properties that holds data that is relevant to a project. Once we have this class, we can then create new database records by creating instances of it and saving them to the database. We don't have to write any sql code; that is all taken care of behind the scenes.

The following statement: ::
   
   prj = Project(code='test_project', status='done', description='Our nice movie')
   prj.commit()

is equivalent to executing this SQL statement: ::

  INSERT INTO `qshot3`.`project` (`code`, `status`, `description`) 
  VALUES ('test_project', 'done', 'Our nice movie'); 

The same goes for updating existing records, and searching for them.


2. Creating records
------------------------------------------------

Let's begin by creating a new project.

   >>> from qshot.sql.model import Project, Shot, Asset
   >>> prj = Project('test')
   >>> prj
   Project(code='test', id=None)

The project record hasn't been added to the session yet, which means that it will seize to exist once your script stops running. To save it to the database, you need to add it to the session and commit it. 

   >>> prj.add_to_session()
   >>> prj.commit()
   >>> prj
   [Project(code='test', id=1)

Let's add a few shots and assets to the project: 
::

   >>> # Create a few shots
   >>> shots = [Shot('s1'), Shot('s2')] 
   >>> shots
   [Shot(code='s1', id=None), Shot(code='s2', id=None)]
   >>> 
   >>> # Add some assets
   >>> assets = [Asset('a1'), Asset('a2'), Asset('a3')] 
   >>> 
   >>> # Link the shots and assets to the project, and then link the first
   >>> # two assets to the first shot
   >>> prj.shots = shots
   >>> prj.assets = assets
   >>> shots[0].assets = [assets[0], assets[1]]
 
Again, you need to add the records to the session and commit to the database. We can call commit on any of our records; commit always applies to all new and updated records that are members of the session ::

   >>> for x in shots + assets:
           x.add_to__session()
    Shot.commit()

3. Finding records 
-------------------------------------------------------------

If you want to, you can access the database using raw SQL: ::

   >>> from qshot.sql.helpers import execute
   >>> execute("SELECT code, id FROM Project WHERE code='test'")
   [{u'code': u'test', u'id': 1}]

Although normally, you would want to do this using either qShot's API, or the model. Here's the above query with qShot's model:
::

   >>> Project.find(Project.code=='test')
   [Project(code='test', id=1)]

And again, using the api
::

   >>> from qshot.api.project import find
   >>> find(code=test)
   [Project(code='test', id=1)]

4. Relationships 
-------------------------------------------------------------

   SELECT * FROM Shot INNER LEFT JON LALALA WHERE Project.id=Shot.project_id

You can simply write: ::

   >>> prj.shots
   [Shot(code='s1', id=1), Shot(code='s2', id=2)]
   >>> prj.assets
   [Asset(code='a1', id=1), Asset(code='a2', id=2)]
   >>> shots[0].project
   Project(code='test', id=1)
   >>> prj.shots[0].assets
   [Asset(code='a1', id=1), Asset(code='a2', id=2)]
   >>> prj.shots[0].assets[0].project
   Project(code='test', id=1)

And so on

5 Example
-------------------------------------

To sum everything up, here's a complete script for setting up a new project and adding a few shots and assets to it. ::

  from qshot.sql.examples.model_sqlite import *
  
  prj = Project('test')
  sequence = Sequence('q1')
  shots = [Shot('s1', project=prj, sequence=sequence), 
           Shot('s2', project=prj, sequence=sequence)] 
  assets = [Asset('a1', project=prj), 
            Asset('a2', project=prj)] 
  shots[0].assets = assets
  shots[1].assets = assets[0]
  prj.assets = assets
  
  prj.add_to_session()
  prj.commit()


    
Querying
================================================================================


Session query methods
--------------------------------------------------------------------------------
The qShot SqlAlchemy session provides a couple of helper classes to make writing queries easier: 

 **query()**

 Returns an SqlAlchemy ``Query`` instance. This function takes the same arguments as the standard query method, but in addition it takes: 

 * ``scoped``
   Opens a separate session to execute the query in. This is off by default. This is mainly useful when doing database queries from threads - SqlAlchemy will crash in no time if several threads are using the same session.
 * ``retired``
   Include retired records in query result
 * ``joined_load``
   List of relation columns to include.
 * ``lazy_load``
   Whatever
 * ``order_by``
   Adds an ``order_by`` clause to the query

 **find()**

 Behaves just like the ``query`` method, but also extracts the result set by issuing ``all()`` on the query.

 **find_one()**

 Same as ``find``, but raises an exception if the result isn't exactly one record.


 **find_columns()**
 Lalala ::

    >>> Q = Sequence
    >>> Q.find_columns(Q.code,
    ...                Q.projectname=='big_buck_bunny')
    ... 
    [u'08_a-team', u'09_tree_trunk']
    ... 
    >>> Q.find_columns([Q.code, Q.title],
    ...                [Q.projectname=='big_buck_bunny', 
                        Q.code.like('%08%')])
    ... 
    [{'code': u'08_a-team', 'title': None}]
    
    
Svette baller
-----------------------

Straight SQL: ::
   
   SELECT * FROM users WHERE description='animator'  ORDER BY name

SqlALchemy Standard ::

   session.query(User).filter(User.description=='animator').order_by(User.name)

qShot Model ::

   User.find(User.description=='animator', order_by=['name'])

or, using the session: ::
   
   User.query().filter(User.description=='animator')

And finally, using the api ::

   find_user(description='animator')
   # or
   find('User', description='animator')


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

* IS NULL::

    User.find(User.name == None)
    find_user(name='None') # or 'none', 'NULL', 'null'

**IS NOT NULL** ::

    User.find(User.name != None)
    find_user(['name', 'is not', None])  # or 'None', 'none', 'NULL', 'null'

**AND** ::

    # use and_()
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



Misc
=========================

Using raw Sql
----------------------------------

While using SqlAlchemy makes life a lot easier for a developer (most of the time), it is also many times slower than using raw SQL queries. So you may find that it’s better to query the database directly in some cases.

However, modifying records directly may cause inconsistencies. qShot’s SqlAlchemy classes perform a lot of 'magic' when creating and updating records. For example, the EventLog depends on all changes being made through SqlALchemy. There are also a few 'cache' columns - such as Sequence.shot_count, Task.note_count that are set automatically by SqlAlchemy's event triggers. Most of the time, though, using raw Sql should work fine.


Using SqlLite for testing
--------------------------------------------------------------------------------

By default, qshot will use a MySql server, but you can also use it with an in-memory SqLite database. SqLite comes bundled with Python, so you can start testing the database functionality straight away without having to install anything.

Usually the connection to the MySql server is established the moment you import  :module:qshot.sql.model. To set up an in-memory SqLite database, just import ``qshot.sql.examples.model_sqlite`` instead of ``qshot.sql.model``. Once you've done that, you'll have a database that's ready for testing, but with no data in it. ::

   >>> from qshot.sql.model_sqlite import *
   >>>
   >>> # This database has no data:
   >>> Project.find()

   >>> # This database has no data:
   >>> Project.find()
   []
   >>> prj = Project('test')
   >>> prj
   Project(code='test', id=None)
   >>> Add the project to the session and commit it
   >>> prj.add_to_session()
   >>> prj.commit()
   >>> Project.find()
   [Project(code='test', id=1)

And so on