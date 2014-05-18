Database Model
**************************

.. contents::
    :local:
    
    
Introduction
================================================================================
qShot uses SqlAlchemy for all database functionality. SqlALchemy is an Object-Relational mapper, which allows us to construct the database tables as Python classes, and to write queries in an object oriented - 'Pythonic' - manner. 

This article maninly covers working directly with qShot's implementation of SqlAlchemy. It assumes that you are already familiar with how databases work - including concepts such as relationships, foreign keys and joins. 

It gives only a very basic introduction to most of the SqlAlchemy functionality that is available in qShot - providing a more detailed introduction to SqlALchemy is outside te scope of this document. If you're not familiar with SqlALchemy, you're probably better off using qShot's (somewhat incomplete) api most of the time, instead of worig directly with the model).

::

   qshot.api
   qshot.sql.model
   SqlAlchemy
   MySql Database


The Model
=========================

The database model represents all tables that make up qShot's database, and the relationship between them - for example between ``Asset.shots`` and ``Shot.assets``. Each database table has a corresponding Model class, and each column in the table is defined by a column property. 

Creating Tables
------------------------------------------------------------------------

For example, here's a very basic definition of a project class:
::

    from sqlalchemy import Column, Integer, String, Date
    from qshot.sql.base EntityBase

    class Project(EntityBase):
        __tablename__ = 'Project'
        project_type = Column(String(16))
        status = Column(String(16))
        description = Column(String(512))
        start_date = Column(Date)
        due_date = Column(Date)


Each qShot table class inherits from ``EntityBase``. This adds certain default columns to each table - including *code*, *id* (the primary key) and a few columns that track when each record was created or updated and by who. 

When the model is executed the first time, all the database tables are created in the database. The above example is more or less similar to the following sql statement: 
::

   CREATE TABLE `project` (
     `id` int(11) NOT NULL AUTO_INCREMENT,
     `code` varchar(256) DEFAULT NULL,
     `created_at` datetime DEFAULT NULL,
     `updated_at` datetime DEFAULT NULL,
     `updated_by_id` int(11) DEFAULT NULL,
     `created_by_id` int(11) DEFAULT NULL,
     `retired` tinyint(1) NOT NULL,
     `project_type ` varchar(16) DEFAULT NULL,
     `status` varchar(16) DEFAULT NULL,
     `description ` varchar(265) DEFAULT NULL,
     `start_date` date DEFAULT NULL,
     `due_date` date DEFAULT NULL,
     PRIMARY KEY (`id`),
     KEY `Project.updated_by_id` (`updated_by_id`),
     KEY `Project.created_by_id` (`created_by_id`),
     CONSTRAINT `Project?created_by_id` FOREIGN KEY (`created_by_id`) REFERENCES `user` (`id`),
     CONSTRAINT `Project?updated_by_id` FOREIGN KEY (`updated_by_id`) REFERENCES `user` (`id`)
   ) ENGINE=InnoDB AUTO_INCREMENT=896 DEFAULT CHARSET=latin1;

Relationships
--------------------------

Now that we have a project class, let's create one for shots as well:
::

    from qshot.sql.base ProjectLink_mixin

    class Shot(EntityBase, ProjectLink_mixin):
        __tablename__ = 'Shot'
        cut_in = Column(Integer)
        cut_out = Column(Integer)

Again, this table will get several standard columns added automatically. Also, because it inherits from ``ProjectLink_mixin``, a One to Many relationship between the ``Project`` and ``Shot`` tables is set up automatically: ::

   CREATE TABLE `shot` (
     `id` int(11) NOT NULL AUTO_INCREMENT,
     `code` varchar(256) DEFAULT NULL,
     `projectname` varchar(64) DEFAULT NULL,
     `project_id` int(11) DEFAULT NULL,
     ...
     KEY `fk_Shot_project_id` (`project_id`),
     ...
   ) 

Finally, we'll create an Asset class. This too has a *one to many* relationship to Project (meaning one project may have several assets, but each asset can only be linked to one project) - as well as a *many to many* relationship to Shot (each asset may be linked to several shots, and each shot to several assets): The many to many relationship is set up using the ``setup_many_to_many`` helper function.
 ::

    from qshot.sql.helpers import setup_many_to_many
    class Asset(Base, ProjectLink_mixin):
        __tablename__ = 'Shot'
        cut_in = Column(Integer)
        cut_out = Column(Integer)

   x_Shot_Asset = setup_many_to_many(Shot, Asset, lazy='select')

Which is equivalent to... 
::

   CREATE TABLE `asset` (
      `id` int(11) NOT NULL AUTO_INCREMENT,
   ...
   CREATE TABLE `x_shot_asset` (
     `Shot_id` int(11) DEFAULT NULL,
     `Asset_id` int(11) DEFAULT NULL,
     KEY `Shot_id` (`Shot_id`),
     KEY `Asset_id` (`Asset_id`),
     CONSTRAINT `x_shot_asset_ibfk_1` FOREIGN KEY (`Shot_id`) REFERENCES `shot` (`id`),
     CONSTRAINT `x_shot_asset_ibfk_2` FOREIGN KEY (`Asset_id`) REFERENCES `asset` (`id`)
   ) ENGINE=InnoDB DEFAULT CHARSET=latin1;


``x_Shot_Asset`` represents a relational join table. With all relationships, SqlAlchemy provides various behind the scenes magic that lets us access each side of the relationship from corresponding attributes on the other side, while the joining of the two tables happens transparently to the user: ::

   >>> shot = Shot('shot1')
   >>> asset = Asset('ass1')
   >>> shot.assets = [asset]
   >>> shot.assets
   [Asset(code='ass1', id=None)]

qShot sets up a lot of standard relationships. For example, Sequence, Shot and Asset all are linked to a single project. A Sequence can have many shots, while each shot can have one sequence. Shot, Asset and many other entity types all have multiple tasks - while each task can only be linked to a single entity.




Vanilla SqlAlchemy
------------------------------------------------------

For tyhe sake of completeness - the above examples use a lot of qShot magic. Here's a straight SqlAlcemy version to achieve more or less the same shit

::

    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy import Column, Integer, String, ForeignKey
    from sqlalchemy.orm import relationship, backref
    
    Base = declarative_base()
    
    class Project(Base):
        __tablename__ = 'Project'
        id = Column(Integer, primary_key=True)
        code = Column(String(64), nullable=False)
        project_type = Column(String(16))
        status = Column(String(16))
        description = Column(String(512))
        start_date = Column(Date)
        due_date = Column(Date)

    class Shot(Base):
        __tablename__ = 'Shot'
    
        id = Column(Integer, primary_key=True)
        code = Column(String)
        cut_in = Column(Integer)
        cut_out = Column(Integer)
        project_id = Column(Integer, ForeignKey('Project.id'))
        project = relationship("Project", 
                               backref=backref('shots', order_by=code))

   engine = create_engine('sqlite:///sqlalchemy_example.db')
   Base.metadata.create_all(engine)

Creating a qShot project
===========================================

1. Creating records
------------------------------------------------

Let's begin by creating a new project.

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

   >>> shots = [Shot('s1'), Shot('s2')] 
   >>> shots
   [Shot(code='s1', id=None), Shot(code='s2', id=None)]
   >>> assets = [Asset('a1'), Asset('a2'), Asset('a3')] 
   >>> prj.shots = shots
   >>> prj.assets = assets
   >>> shots[0].assets = [assets[0], assets[1]]
 
Again, you need to add the records to the session and commit to the database. We can call commit on any of our records; commit always applies to all new and updated records that are members of the session ::

   >>> for x in shots + assets:
           x.add_to__session()
    shots[0].commit()

2. Finding records 
-------------------------------------------------------------

If you want to, you can access the database using raw SQL: ::

   >>> from qshot.sql.helpers import execute
   >>> execute('SELECT code, id FROM Project')
   [{u'code': u'test', u'id': 1}]
   >>> execute('SELECT code, id FROM Shot WHERE id=1')
   [{u'code': u's1', u'id': 1}]

Although normally, you would want to do this using either qShot's API, or standard SqlAlchemy queries: ::

   >>> Project.find()
   [Project(code='test', id=1)]
   >>> Shot.find(Shot.id==1)
   [Shot(code='s1', id=1)]

Using SqlAlchemy objects also have the advantage of relations being resolved automatically. So instead of writing... ::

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

So... To sum everything up, here's a complete script for setting up a new project and adding a few shots and assets to it. ::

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