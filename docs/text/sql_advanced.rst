Advanced SqlAlchemy
========================================

This section repeats some of the subjects described above, but in greater
detail and with more SqlAlchemy specific information.



Creating Tables
-------------------
::

    from sqlalchemy import Column, Integer, String, Date
    from qshot.sql.base EntityBase

    class Project(EntityBase):
        __tablename__ = 'Project'
        project_type = Column(String(16))
        start_date = Column(Date)

Each Qshot table class inherits from ``EntityBase``. This adds certain default columns to each table - including *code*, *id* (the primary key) and a few columns that track when each record was created or updated and by who.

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
     `project_type ` varchar(16) DEFAULT NULL
     PRIMARY KEY (`id`),
     KEY `Project.updated_by_id` (`updated_by_id`),
     KEY `Project.created_by_id` (`created_by_id`),
     CONSTRAINT `Project?created_by_id` FOREIGN KEY (`created_by_id`) REFERENCES `user` (`id`),
     CONSTRAINT `Project?updated_by_id` FOREIGN KEY (`updated_by_id`) REFERENCES `user` (`id`)
   ) ENGINE=InnoDB AUTO_INCREMENT=896 DEFAULT CHARSET=latin1;


Relationships
-------------------

Instead of setting up the link between Shot and Project explicitely, we simply let Shot inherit from ``ProjectLink_mixin``, which takes care of creating the Project.shots and Shot.project columns and setting up the relation between them:
::

    from qshot.sql.base ProjectLink_mixin

    class Shot(EntityBase, ProjectLink_mixin):
        __tablename__ = 'Shot'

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

Finally, we'll create an Asset class. This too has a *one to many* relationship to Project, as well as a *many to many* relationship to Shot (each asset may be linked to several shots, and each shot to several assets): The many to many relationship is set up using the ``setup_many_to_many`` helper function.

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
     `code` varchar(256) DEFAULT NULL,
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


SqlAlchemy without Qshot
-------------------

So far, we've left some of the heavy lifting to the model. Here's a barebones version of the above examples using nothing but default SqlALchemy. Please see the SqlAlchemy documentation for further explanation of what all this means.

::

   from sqlalchemy.ext.declarative import declarative_base
   from sqlalchemy import Column, Integer, String, ForeignKey, Date, create_engine
   from sqlalchemy.orm import relationship, backref
   import sqlalchemy.orm as orm
   
   # Create an declarative base class, wich will then be inherited by all table classes.
   # Qshot usually handles this behind the scenes:
   Base = declarative_base()
   
   # Create the table classes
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
   
   # This is where the angels get their wings.  Here, we use an in-memory 
   # SQLite database, that will disappear once the script stops running. 
    We can also use and SQLite file on disk, or a MySQL/MariaDb database url
   engine = create_engine('sqlite:///:memory:')
   Base.metadata.create_all(engine)
   
   # Create the session
   sessionmaker = orm.sessionmaker(bind=engine)
   session = sessionmaker()

When the code above is run, SqlAlchemy creates Shot and Project tables with columns corresponding to the ``Column`` attributes above, and a session that we can then use to interact with the database: ::

    >>> project = Project(code='MyMovie')
    >>> shots = [Shot(code='s1', project=project),
    ...          Shot(code='s2', project=project),
    ...          Shot(code='s3', project=project)]
    ... 
    >>> shots
    [<__main__.Shot object at 0x0000000004FF4F28>,
     <__main__.Shot object at 0x0000000004F92278>,
     <__main__.Shot object at 0x0000000005002390>]
    >>> session.add(project)
    >>> session.commit()
    >>> shots2 = session.query(Shot).filter(Shot.project_id==project.id).all()
    >>> [(s.code, s.id) for s in shots]
    [(u's1', 1), (u's2', 2), (u's3', 3)]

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

This section is incomplete and not entirely correct!

For example, normally this would be nice and fast: ::

  shots = Shot.find(Shot.projectname=='knutsen', joinedload=['assets'])
  for s in shots:
     s.assets

Here, the Asset records are fetched as part of the shot query. When you access
them in the loop, they're already in memory, so SqlALchemy doesn't need to fetch them.

But if you perform any other query after fetching the shots... ::

  shots = Shot.find(Shot.projectname=='knutsen', joinedload=['assets'])
  sequences = Sequence.find(Shot.projectname=='knutsen')
  for s in shots:
     s.assets

When you do the sequence query, the session is committed. Once this is done,
SqlALchemy will fire off new database querues for every single iteration of
the loop when you access ``shot.assets``.


Threading
-----------------------

By default, Qshot uses the same session all the time - meaning it establishes
a single database connection, and each record only exists as a single
instance in memory. This means that you can expect Python to crash pretty
much IMMEDIATELY if you try to use SqlALchemy classes in a thread. There are
ways to avoid this, but let's leave that for another day
