Introduction to SQLAlchemy
==================================================================


.. contents::
    :local:
    
    
::
	
	sql="INSERT INTO user(user_name, password) VALUES (%s, %s)"
	cursor = conn.cursor()
	cursor.execute(sql, ('rick', 'parrot'))
	  
	  
::

	sql="INSERT INTO user(user_name, password) VALUES (:1, :2)"
	cursor = conn.cursor()
	cursor.execute(sql, 'rick', 'parrot')
	  
	  
::

	sql="INSERT INTO user(user_name, password) VALUES ('%s', '%s')"
	cursor = conn.cursor()
	cursor.execute(sql % (user_name, password))
	  
	  
::

	statement = user_table.insert(user_name='rick', password='parrot')
	statement.execute()
	  
	  
::

	statement = user_table.select(and_(
	  user_table.c.created >= date(2007,1,1), 
	  user_table.c.created <  date(2008,1,1))
	result = statement.execute()
	  
	  
::

	metadata=MetaData('sqlite://') # use an in-memory SQLite database
	user_table = Table(
	  'tf_user', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('user_name', Unicode(16), unique=True, nullable=False),
	Column('email_address', Unicode(255), unique=True, nullable=False),
	  Column('password', Unicode(40), nullable=False),
	  Column('first_name', Unicode(255), default=''),
	  Column('last_name', Unicode(255), default=''),
	  Column('created', DateTime, default=datetime.now))
	  
	  
::

	users_table = Table('users', metadata, autoload=True)
	  
	  
::

	class User(object): pass
	mapper(User, user_table)
	  
	  
::

	CREATE TABLE tf_user (
	      id INTEGER NOT NULL, 
	      user_name VARCHAR(16) NOT NULL, 
	      email_address VARCHAR(255) NOT NULL, 
	      password VARCHAR(40) NOT NULL, 
	      first_name VARCHAR(255), 
	      last_name VARCHAR(255), 
	      created TIMESTAMP, 
	      PRIMARY KEY (id), 
	       UNIQUE (user_name), 
	       UNIQUE (email_address));
	CREATE TABLE tf_group (
	      id INTEGER NOT NULL, 
	      group_name VARCHAR(16) NOT NULL, 
	      PRIMARY KEY (id), 
	       UNIQUE (group_name));
	CREATE TABLE tf_permission (
	      id INTEGER NOT NULL, 
	      permission_name VARCHAR(16) NOT NULL, 
	      PRIMARY KEY (id), 
	       UNIQUE (permission_name));
	-- Relate the user and group tables
	CREATE TABLE user_group (
	      user_id INTEGER, 
	      group_id INTEGER, 
	 PRIMARY KEY(user_id, group_id),
	       FOREIGN KEY(user_id) REFERENCES tf_user (id), 
	       FOREIGN KEY(group_id) REFERENCES tf_group (id));
	-- Relate the group and permission tables
	CREATE TABLE group_permission (
	      group_id INTEGER, 
	      permission_id INTEGER, 
	 PRIMARY KEY(group_id, permission_id),
	       FOREIGN KEY(group_id) REFERENCES tf_group (id), 
	       FOREIGN KEY(permission_id) REFERENCES tf_permission (id));
	  
	  
::

	SELECT COUNT(*) FROM tf_user, tf_group, tf_permission WHERE
	  tf_user.user_name='rick' AND tf_user.id=user_group.user_id
	  AND user_group.group_id = group_permission.group_id
	  AND group_permission.permission_id = tf_permission.id
	  AND permission_name='admin';
	  
	  
::

	class User(object):
	  groups=[]
	
	class Group(object):
	  users=[]
	  permissions=[]
	
	class Permission(object):
	  groups=[]
	  
	  
::

	print 'Summary for %s' % user.user_name
	for g in user.groups:
	  print '  Member of group %s' % g.group_name
	  for p in g.permissions:
	      print '    ... which has permission %s' % p.permission_name
	  
	  
::

	def user_has_permission(user, permission_name):
	  for g in user.groups:
	      for p in g.permissions:
	          if p.permission_name == 'admin':
	              return True
	  return False
	  
	  
::

	mapper(User, user_table, properties=dict(
	  groups=relation(Group, secondary=user_group, backref='users')))
	mapper(Group, group_table, properties=dict(
	  permissions=relation(Permission, secondary=group_permission, 
	                       backref='groups')))
	mapper(Permission, permission_table)
	  
	  
::

	q = session.query(Permission)
	rick_is_admin = q.count_by(permission_name='admin',
	... user_name='rick')
	  
	  
::

	SELECT count(tf_permission.id) 
	FROM tf_permission, tf_user, group_permission, tf_group, user_group 
	WHERE (tf_user.user_name = ? 
	  AND ((tf_permission.id = group_permission.permission_id 
	  AND tf_group.id = group_permission.group_id) 
	  AND (tf_group.id = user_group.group_id 
	  AND tf_user.id = user_group.user_id))) 
	  AND (tf_permission.permission_name = ?)
	  
	  
::

	for p in permissions:
	  users = set()
	  for g in p.groups:
	      for u in g.users:
	          users.add(u)
	print 'Permission %s has %d users' % (p.permission_name, len(users))
	  
	  
::

	q=select([Permission.c.permission_name, 
	        func.count(user_group.c.user_id)],
	       and_(Permission.c.id==group_permission.c.permission_id,
	            Group.c.id==group_permission.c.group_id,
	            Group.c.id==user_group.c.group_id),
	       group_by=[Permission.c.permission_name],
	       distinct=True)
	rs=q.execute()
	for permission_name, num_users in q.execute():
	print 'Permission %s has %d users' % (permission_name, num_users)
	  
	  
::

	class User(object):
	
	  def __init__(self, user_name=None, password=None, groups=None):
	      if groups is None: groups = []
	      self.user_name = user_name
	      self.password = password
	      self._groups = groups
	
	  def join_group(self, group):
	      self._groups.append(group)
	
	  def leave_group(self, group):
	      self._groups.remove(group)
	
	class Group(object):
	
	def __init__(self, group_name=None, users=None, permissions=None):
	      if users is None: users = []
	      if permissions is None: permissions = []
	      self.group_name = group_name
	      self._users = users
	      self._permissions = permissions
	
	  def add_user(self, user):
	      self._users.append(user)
	
	  def del_user(self, user):
	      self._users.remove(user)
	
	  def add_permission(self, permission):
	      self._permissions.append(permission)
	
	  def del_permission(self, permission):
	      self._permissions.remove(permission)
	
	class Permission(object):
	
	  def __init__(self, permission_name=None, groups=None):
	      self.permission_name = permission_name
	      self._groups = groups
	
	  def join_group(self, group):
	      self._groups.append(group)
	
	  def leave_group(self, group):
	      self._groups.remove(group)
	  
	  
::

	user_table = Table(
	  'tf_user', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('user_name', Unicode(16), unique=True, nullable=False),
	  Column('password', Unicode(40), nullable=False))
	
	group_table = Table(
	  'tf_group', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('group_name', Unicode(16), unique=True, nullable=False))
	
	permission_table = Table(
	  'tf_permission', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('permission_name', Unicode(16), unique=True, 
	         nullable=False))
	
	user_group = Table(
	  'user_group',  metadata,
	  Column('user_id', None, ForeignKey('tf_user.id'), 
	         primary_key=True),
	  Column('group_id', None, ForeignKey('tf_group.id'), 
	         primary_key=True))
	
	group_permission = Table(
	  'group_permission',  metadata,
	  Column('group_id', None, ForeignKey('tf_group.id'), 
	         primary_key=True),
	  Column('permission_id', None, ForeignKey('tf_permission.id'), 
	         primary_key=True))
	  
	  
::

	mapper(User, user_table, properties=dict(
	_groups=relation(Group, secondary=user_group, backref='_users')))
	mapper(Group, group_table, properties=dict(
	  _permissions=relation(Permission, secondary=group_permission, 
	                        backref=_'groups')))
	mapper(Permission, permission_table)
	  
	  
::

	metadata=MetaData('sqlite://')
	engine = metadata.bind
	  
	  
::

	engine=create_engine('sqlite://')
	  
	  
::

	metadata.bind = engine
	  
	  
::

	user_table.create(bind=engine)
	  
	  
::

	for row in engine.execute("select user_name from tf_user"):
	  print 'user name: %s' % row['user_name']
	  
	  
::

	engine = create_engine('sqlite://')
	connection = engine.connect()
	result = connection.execute("select user_name from tf_user")
	for row in result:
	  print 'user name: %s' % row['user_name']
	result.close()
	  
	  
::

	engine = create_engine('sqlite://', strategy='threadlocal')
	  
	  
::

	from sqlalchemy.databases.mysql import MSEnum, MSBigInteger
	
	user_table = Table('tf_user', meta,
	  Column('id', MSBigInteger),
	Column('honorific', MSEnum('Mr', 'Mrs', 'Ms', 'Miss', 'Dr',
	... 'Prof')))
	  
	  
::

	# create an unbound MetaData
	unbound_meta = MetaData()
	
	# create an Engine and bind the MetaData to it
	db1 = create_engine('sqlite://')
	unbound_meta.bind = db1
	
	# Create an engine and then a bound MetaData
	db2 = MetaData('sqlite:///test1.db')
	bound_meta1 = MetaData(db2)
	
	# Create a bound MetaData with an implicitly created engine
	bound_meta2 = MetaData('sqlite:///test2.db')
	  
	  
::

	# Create a bound MetaData
	meta = MetaData('sqlite://')
	
	# Define a couple of tables
	user_table = Table(
	  'tf_user', meta,
	  Column('id', Integer, primary_key=True),
	  Column('user_name', Unicode(16), unique=True, nullable=False),
	  Column('password', Unicode(40), nullable=False))
	
	group_table = Table(
	  'tf_group', meta,
	  Column('id', Integer, primary_key=True),
	  Column('group_name', Unicode(16), unique=True, nullable=False))
	
	# Create all the tables in the (empty) database
	meta.create_all()
	
	# Select all the groups from the tf_group table
	result_set = group_table.select().execute()
	  
	  
::

	meta = MetaData()
	engine1 = create_engine('sqlite:///test1.db')
	engine2 = create_engine('sqlite:///test2.db')
	
	# Use the engine parameter to load tables from the first engine
	user_table = Table(
	  'tf_user', meta, autoload=True, autoload_with=engine1)
	group_table = Table(
	  'tf_group', meta, autoload=True, autoload_with=engine1)
	permission_table = Table(
	  'tf_permission', meta, autoload=True, autoload_with=engine1)
	user_group_table = Table(
	  'user_group', meta, autoload=True, autoload_with=engine1)
	group_permission_table = Table(
	  'group_permission', meta, autoload=True, autoload_with=engine1)
	
	# Create the tables in the second engine
	meta.create_all(engine2)
	
	# Select some data
	result_set = engine1.execute(user_table.select())
	  
	  
::

	class ImageType(sqlalchemy.types.Binary):
	
	  def convert_bind_param(self, value, engine):
	      sfp = StringIO()
	      value.save(sfp, 'JPEG')
	      return sfp.getvalue()
	  
	  def convert_result_value(self, value, engine):
	      sfp = StringIO(value)
	      image = PIL.Image.open(sfp)
	      return image
	  
	  
::

	select([user_table.c.user_name, user_table.c.password],
	     where=user_table.c.user_name=='rick')
	  
	  
::

	SELECT tf_user.user_name, tf_user.password 
	FROM tf_user 
	WHERE tf_user.user_name = ?
	  
	  
::

	# Select all users with a username starting with 'r' who were 
	#    created before June 1, 2007
	q = user_table.select(
	  user_table.c.user_name.like('r%') 
	  & user_table.c.created < datetime(2007,6,1))
	
	# Alternate syntax to do the same thing
	q = user_table.select(and_(
	  user_table.c.user_name.like('r%'),
	  user_table.c.created < datetime(2007,6,1)))
	  
	  
::

	q = session.query(User)
	q = q.filter(User.c.user_name.like('r%') 
	           & User.c.created > datetime(2007,6,1))
	  
	  
::

	q = user_table.select("""tf_user.user_name LIKE 'r%'""")
	  
	  
::

	q=select([Permission.c.permission_name, 
	        func.count(user_group.c.user_id)],
	       and_(Permission.c.id==group_permission.c.permission_id,
	            Group.c.id==group_permission.c.group_id,
	            Group.c.id==user_group.c.group_id),
	       group_by=[Permission.c.permission_name],
	       distinct=True)
	  
	  
::

	user_table = Table(
	  'tf_user', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('user_name', Unicode(16), unique=True, nullable=False),
	Column('email_address', Unicode(255), unique=True, nullable=False),
	  Column('password', Unicode(40), nullable=False),
	  Column('first_name', Unicode(255), default=''),
	  Column('last_name', Unicode(255), default=''),
	  Column('created', DateTime, default=datetime.now))
	
	group_table = Table(
	  'tf_group', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('group_name', Unicode(16), unique=True, nullable=False))
	
	user_group = Table(
	  'user_group',  metadata,
	Column('user_id', None, ForeignKey('tf_user.id'), primary_key=True),
	Column('group_id', None, ForeignKey('tf_group.id'),
	... primary_key=True))
	
	class User(object): pass
	
	class Group(object): pass
	
	mapper(User, user_table)
	mapper(Group, group_table)
	  
	  
::

	import sha
	class User(object):
	
	  def _get_password(self):
	      return self._password
	  def _set_password(self, value):
	      self._password = sha.new(value).hexdigest()
	  password=property(_get_password, _set_password)
	
	  def password_matches(self, password):
	      return sha.new(password).hexdigest() == self._password
	
	mapper(User, user_table, properties=dict(
	  _password=user_table.c.password))
	  
	  
::

	mapper(User, user_table, properties=dict(
	  _password=user_table.c.password,
	  groups=relation(Group, secondary=user_group, backref='users')))
	  
	  
::

	# user1's "groups" property will automatically be updated
	group1.users.append(user1) 
	
	# group2's "users" property will automatically be updated
	user2.groups.append(group2)
	  
	  
::

	Session=sessionmaker()
	session=Session()
	u = User()
	u.user_name='rick'
	u.password='foo'
	u.email_address='rick@pyatl.org'
	session.save(u) # tell SQLAlchemy to track the object
	session.flush() # actually perform the insert
	  
	  
::

	q = session.query(User)
	
	user = q.get(1) # retrieve by primary key
	
	# retrieve one object by property
	user = q.get_by(user_name='rick') 
	
	# retrieve multiple objects
	users = list(q.filter_by(first_name=None))
	
	# retrieve multiple objects using the SQL expression language
	users = list(q.filter(User.c.first_name==None))
	  
	  
::

	# Retrieve all users in a group named 'admin'
	users = list(q.filter_by(group_name='admin'))
	  
	  
::

	q = session.query(User)
	q = q.join('groups') # use the mapped property name for joins
	q = q.filter(Group.c.group_name=='admin')
	users = list(q)
	  
	  
::

	q = session.query(User)
	# groups is a property of a User, permissions is a property of a
	... Group
	q = q.join(['groups', 'permissions']) 
	q = q.filter(Permission.c.permission_name=='admin')
	users = list(q)
	  
	  
::

	SELECT tf_user.first_name AS tf_user_first_name, 
	  tf_user.last_name AS tf_user_last_name, 
	  tf_user.created AS tf_user_created, 
	  tf_user.user_name AS tf_user_user_name, 
	  tf_user.password AS tf_user_password, 
	  tf_user.email_address AS tf_user_email_address, 
	  tf_user.id AS tf_user_id 
	FROM tf_user 
	  JOIN user_group ON tf_user.id = user_group.user_id 
	  JOIN tf_group ON tf_group.id = user_group.group_id 
	JOIN group_permission ON tf_group.id = group_permission.group_id 
	JOIN tf_permission ON tf_permission.id =
	... group_permission.permission_id 
	WHERE tf_permission.permission_name = ? ORDER BY tf_user.oid
	  
	  
::

	
Getting Started
==================================================================

::
	
	from sqlalchemy import *
	from datetime import datetime
	  
	  
::

	metadata = MetaData('sqlite:///tutorial.sqlite')
	  
	  
::

	user_table = Table(
	  'tf_user', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('user_name', Unicode(16),
	         unique=True, nullable=False),
	  Column('password', Unicode(40), nullable=False),
	  Column('display_name', Unicode(255), default=''),
	  Column('created', DateTime, default=datetime.now))
	  
	  
::

	group_table = Table(
	  'tf_group', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('group_name', Unicode(16),
	         unique=True, nullable=False))
	
	permission_table = Table(
	  'tf_permission', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('permission_name', Unicode(16),
	         unique=True, nullable=False))
	  
	  
::

	user_group_table = Table(
	  'tf_user_group', metadata,
	  Column('user_id', None, ForeignKey('tf_user.id'),
	         primary_key=True),
	  Column('group_id', None, ForeignKey('tf_group.id'),
	         primary_key=True))
	
	group_permission_table = Table(
	  'tf_group_permission', metadata,
	  Column('permission_id', None, ForeignKey('tf_permission.id'),
	         primary_key=True),
	  Column('group_id', None, ForeignKey('tf_group.id'),
	         primary_key=True))
	  
	  
::

	metadata.create_all()
	  
	  
::

	stmt = user_table.insert()
	  
	  
::

	stmt.execute(user_name='rick', password='secret',
	           display_name='Rick Copeland')
	stmt.execute(user_name='rick1', password='secret',
	           display_name='Rick Copeland Clone')
	  
	  
::

	from sqlalchemy.orm import *
	  
	  
::

	class User(object): pass
	class Group(object): pass
	class Permission(object): pass
	
	mapper(User, user_table)
	mapper(Group, group_table)
	mapper(Permission, permission_table)
	  
	  
::

	Session = sessionmaker()
	session = Session()
	  
	  
::

	query = session.query(User)
	  
	  
::

	
Engines and MetaData
==================================================================

::
	
	# Create a connection to a SQLite in-memory database
	engine = create_engine('sqlite://')
	
	# Create a connection to a SQLite on-disk database "data.sqlite"
	engine = create_engine('sqlite:///data.sqlite')
	
	# Create a connection to a PostGreSQL database
	engine = create_engine('postgres://rick:foo@localhost:5432/pg_db')
	
	# Create a connection to a MySQL database
	engine = create_engine('mysql://localhost/mysql_db')
	
	# Create a connection to an Oracle database (via TNS)
	engine = create_engine('oracle://rick:foo@oracle_tns')
	
	# Create a connection to an Oracle database (without a TNS name)
	engine =
	... create_engine('oracle://rick:foo@localhost:1521/oracle_sid')
	  
	  
::

	url='postgres://rick:foo@localhost/pg_db?arg1=foo&arg2=bar'
	engine = create_engine(url)
	  
	  
::

	engine = create_engine('postgres://rick:foo@localhost/pg_db',
	  connect_args=dict(arg1='foo', arg2='bar'))
	  
	  
::

	import psycopg
	def connect_pg():
	  return psycopg.connect(user='rick', host='localhost')
	engine = create_engine('postgres://', creator=connect_pg)
	  
	  
::

	import logging
	handler = logging.FileHandler('sqlalchemy.engine.log')
	handler.level = logging.DEBUG
	logging.getLogger('sqlalchemy.engine').addHandler(handler)
	  
	  
::

	conn = engine.connect()
	result = conn.execute('select user_name, email_address from
	... tf_user')
	for row in result:
	  print 'User name: %s Email address: %s' % (
	      row['user_name'], row['email_address'])
	conn.close()
	  
	  
::

	from sqlalchemy import pool
	import psycopg2
	psycopg = pool.manage(psycopg2)
	
	connection = psycopg.connect(database='mydb', 
	  username='rick', password='foo')
	  
	  
::

	from sqlalchemy import pool
	import psycopg2
	import sqlite
	
	def getconn_pg():
	  c = psycopg2.connect(database='mydb', username='rick',
	    password='foo')
	  return c
	
	def getconn_sl():
	  c = sqlite.connect(filename='devdata.sqlite')
	  return c
	
	pool_pg = pool.QueuePool(getconn_pg, use_threadlocal=True)
	
	# SQLite requires use of the SingletonThreadPool
	    pool_sl = pool.SingletonThreadPool(getconn_sl)
	  
	  
::

	# create an unbound MetaData
	unbound_meta = MetaData()
	
	# create an Engine and bind the MetaData to it
	db1 = create_engine('sqlite://')
	unbound_meta.bind = db
	
	# Create an engine and then a bound MetaData
	db2 = MetaData('sqlite:///test1.db')
	bound_meta1 = MetaData(db2)
	
	# Create a bound MetaData with an implicitly created engine
	bound_meta2 = MetaData('sqlite:///test2.db')
	  
	  
::

	table.create()
	  
	  
::

	table.create(bind=some_engine_or_connection)
	  
	  
::

	from sqlalchemy import *
	from datetime import datetime
	
	metadata=MetaData()
	user_table = Table(
	  'tf_user', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('user_name', Unicode(16), unique=True, nullable=False),
	Column('email_address', Unicode(255), unique=True, nullable=False),
	  Column('password', Unicode(40), nullable=False),
	  Column('first_name', Unicode(255), default=''),
	  Column('last_name', Unicode(255), default=''),
	  Column('created', DateTime, default=datetime.now))
	  
	  
::

	brand_table = Table(
	  'brand', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('name', Unicode(255), unique=True, nullable=False))
	
	product_table = Table(
	  'product', metadata,
	Column('brand_id', Integer, ForeignKey('brand.id'),
	... primary_key=True),
	  Column('sku', Unicode(80), primary_key=True))
	
	style_table = Table(
	  'style', metadata,
	  Column('brand_id', Integer, primary_key=True),
	  Column('sku', Unicode(80), primary_key=True),
	  Column('code', Unicode(80), primary_key=True),
	  ForeignKeyConstraint(['brand_id', 'sku'], 
	                       ['product.brand_id', 
	                        'product.sku']))
	  
	  
::

	db = create_engine('sqlite:///devdata.sqlite')
	brand_table = Table('brand', metadata, autoload=True,
	... autoload_with=db)
	  
	  
::

	brand_table = Table('brand', metadata, 
	  Column('name', Unicode(255)), # override the reflected type
	  autoload=True)
	  
	  
::

	db = create_engine('sqlite:///devdata.sqlite')
	metadata = MetaData(bind=db, reflect=True)
	brand_table = metadata.tables['brand']
	  
	  
::

	product_table = Table(
	  'product', metadata,
	Column('brand_id', Integer, ForeignKey('brand.id'),
	... primary_key=True),
	  Column('sku', Unicode(80), primary_key=True))
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('brand_id', Integer, ForeignKey('brand.id')),
	  Column('sku', Unicode(80)),
	  PrimaryKeyConstraint('brand_id', 'sku', name='prikey'))
	  
	  
::

	style_table = Table(
	  'style', metadata,
	  Column('brand_id', Integer, primary_key=True),
	  Column('sku', Unicode(80), primary_key=True),
	  Column('code', Unicode(80), primary_key=True),
	  ForeignKeyConstraint(
	      ['brand_id', 'sku'], 
	      ['product.brand_id', 'product.sku']))
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('brand_id', Integer, ForeignKey('brand.id')),
	  Column('sku', Unicode(80)),
	  UniqueConstraint('brand_id', 'sku'))
	  
	  
::

	payment_table = Table(
	  'payment', metadata,
	  Column('amount', Numeric(10,2), CheckConstraint('amount > 0')))
	  
	  
::

	from datetime import datetime
	user_table = Table(
	  'tf_user', MetaData(),
	  Column('id', Integer, primary_key=True),
	  Column('user_name', Unicode(16), unique=True, nullable=False),
	  Column('password', Unicode(40), nullable=False),
	  Column('first_name', Unicode(255), default=''),
	  Column('last_name', Unicode(255), default=''),
	  Column('created_apptime', DateTime, default=datetime.now),
	  Column('created_dbtime', DateTime,
	        default=func.current_timestamp(),
	  Column('modified', DateTime, onupdate=datetime.now)))
	  
	  
::

	from sqlalchemy import *
	from datetime import datetime
	
	user_table = Table(
	  'tf_user', MetaData(),
	  Column('id', Integer, primary_key=True),
	  Column('user_name', Unicode(16), unique=True, nullable=False),
	  Column('password', Unicode(40), nullable=False),
	  Column('first_name', Unicode(255), default=''),
	  Column('last_name', Unicode(255), default=''),
	  Column('created_apptime', DateTime, default=datetime.now),
	  Column('created_dbtime', DateTime, PassiveDefault('sysdate')),
	  Column('modified', DateTime, onupdate=datetime.now))
	  
	  
::

	user_table = Table(
	  'tf_user', MetaData(),
	  Column('id', Integer, primary_key=True),
	Column('user_name', Unicode(16), unique=True, nullable=False,
	... index=True),
	  Column('password', Unicode(40), nullable=False),
	  Column('first_name', Unicode(255), default=''),
	  Column('last_name', Unicode(255), default='', index=True))
	  
	  
::

	i = Index('idx_name', user_table.c.first_name,
	... user_table.c.last_name,
	        unique=True)
	  
	  
::

	brand_table = Table(
	  'brand', metadata,
	Column('id', Integer, Sequence('brand_id_seq'), primary_key=True),
	  Column('name', Unicode(255), unique=True, nullable=False))
	  
	  
::

	# Create a bound MetaData with an implicitly created engine
	bound_meta2 = MetaData('sqlite:///test2.db')
	
	# Create an engine and then a bound MetaData
	db2 = MetaData('sqlite:///test1.db')
	bound_meta1 = MetaData(db2)
	
	# Create an unbound MetaData
	unbound_meta = MetaData()
	
	# Create an Engine and bind the MetaData to it
	db1 = create_engine('sqlite://')
	unbound_meta.bind = db1
	  
	  
::

	from sqlalchemy import *
	
	metadata = MetaData('sqlite://')
	
	user_table = Table(
	  'tf_user', metadata,
	  Column('id', Integer, primary_key=True),
	Column('user_name', Unicode(16), unique=True, nullable=False,
	... index=True),
	  Column('password', Unicode(40), nullable=False),
	  Column('first_name', Unicode(255), default=''),
	  Column('last_name', Unicode(255), default='', index=True))
	
	user_table.create()  # we can omit the bind parameter
	  
	  
::

	meta1 = MetaData('postgres://postgres:password@localhost/test',
	... reflect=True)
	meta2 = MetaData('sqlite://')
	for table in meta1.table_iterator():
	  table.tometadata(meta2)
	meta2.create_all()
	  
	  
::

	
SQLAlchemy Type Engines
==================================================================
	
::

	test_table3 = Table(
	  'test3', metadata,
	  Column('c0', Numeric),
	  Column('c1', Numeric(4,6)),
	  Column('c3', String),
	  Column('c4', String(10)))
	  
	  
::

	CREATE TABLE test3 (
	      c0 NUMERIC(10, 2), 
	      c1 NUMERIC(4, 6), 
	      c3 TEXT, 
	      c4 VARCHAR(10)
	)
	  
	  
::

	from sqlalchemy import types
	
	class MyCustomEnum(types.TypeDecorator):
	
	  impl=types.Integer
	
	  def __init__(self, enum_values, *l, ==kw):
	      types.TypeDecorator.__init__(self, *l, ==kw)
	      self._enum_values = enum_values
	
	  def convert_bind_param(self, value, engine):
	      result = self.impl.convert_bind_param(value, engine)
	      if result not in self._enum_values:
	          raise TypeError, (
	"Value %s must be one of %s" % (result, self._enum_values))
	      return result
	
	  def convert_result_value(self, value, engine):
	      'Do nothing here'
	      return self.impl.convert_result_value(value, engine)
	  
	  
::

	class NewType(types.TypeEngine):
	
	  def __init__(self, *args):
	      self._args = args
	
	  def get_col_spec(self):
	      return 'NEWTYPE(%s)' % ','.join(self._args)
	
	  def convert_bind_param(self, value, engine):
	      return value
	
	  def convert_result_value(self, value, engine):
	      return value
	  
	  
::

	
Running Queries and Updates
==================================================================

::

	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	store_table = Table(
	  'store', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('name', Unicode(255)))
	product_price_table = Table(
	  'product_price', metadata,
	  Column('sku', None, ForeignKey('product.sku'), primary_key=True),
	  Column('store_id', None, ForeignKey('store.id'), primary_key=True),
	  Column('price', Numeric, default=0))
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('sku', String(20), unique=True),
	  Column('manufacturer', Unicode(255)),
	  Column('department', Unicode(255)),
	  Column('category', Unicode(255)),
	  Column('class', Unicode(255)),
	  Column('subclass', Unicode(255)))
	  
	  
::

	def get_prods(manufacturer=None,
	            department=None,
	            category=None,
	            class_=None,
	            subclass=None,
	            offset=None,
	            limit=None):
	  where_parts = []
	  if manufacturer is not None:
	      where_parts.append(product_table.c.manufacturer
	                         == manufacturer)
	  if department is not None:
	      where_parts.append(product_table.c.department
	                         == department)
	  if category is not None:
	      where_parts.append(product_table.c.category
	                         == category)
	  if class_ is not None:
	      where_parts.append(product_table.c.class_
	                         == class_)
	  if subclass is not None:
	      where_parts.append(product_table.c.subclass
	                         == subclass)
	  whereclause=and_(*where_parts)
	  query = product_table.select(whereclause,
	                               offset=offset, limit=limit)
	  return query
	  
	  
::

	def get_prods(manufacturer=None,
	            department=None,
	            category=None,
	            class_=None,
	            subclass=None,
	            offset=None,
	            limit=None):
	  query = product_table.select()
	  if manufacturer is not None:
	      query = query.where(product_table.c.manufacturer
	                          == manufacturer)
	  if department is not None:
	      query = query.where(product_table.c.department
	                          == department)
	  if category is not None:
	      query = query.where(product_table.c.category
	                          == category)
	  if class_ is not None:
	      query = query.where(product_table.c.class_
	                          == class_)
	  if subclass is not None:
	      query = query.where(product_table.c.subclass
	                          == subclass)
	  query = query.offset(offset)
	  query = query.limit(limit)
	  return query
	  
	  
::

	SELECT store.name 
	FROM store 
	  JOIN product_price ON store.id=product_price.store_id
	  JOIN product ON product_price.sku=product.sku
	WHERE product.msrp != product_price.price;
	  
	  
::

	employee_table = Table(
	  'employee', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('manager', None, ForeignKey('employee.id')),
	  Column('name', String(255)))
	  
	  
::

	SELECT employee.name
	FROM employee, employee AS manager
	WHERE employee.manager_id = manager.id
	  AND manager.name = 'Fred'
	  
	  
::

	
Building an Object Mapper
==================================================================

::
	
	level_table = Table(
	  'level', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('parent_id', None, ForeignKey('level.id')),
	  Column('name', String(20)))
	category_table = Table(
	  'category', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('level_id', None, ForeignKey('level.id')),
	  Column('parent_id', None, ForeignKey('category.id')),
	  Column('name', String(20)))
	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	product_summary_table = Table(
	  'product_summary', metadata,
	  Column('sku', None, ForeignKey('product.sku'), primary_key=True),
	  Column('name', Unicode(255)),
	  Column('description', Unicode))
	product_category_table = Table(
	  'product_category', metadata,
	  Column('product_id', None, ForeignKey('product.sku'), primary_key=True),
	  Column('category_id', None, ForeignKey('category.id'), primary_key=True))
	region_table = Table(
	  'region', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('name', Unicode(255)))
	store_table = Table(
	  'store', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('region_id', None, ForeignKey('region.id')),
	  Column('name', Unicode(255)))
	product_price_table = Table(
	  'product_price', metadata,
	  Column('sku', None, ForeignKey('product.sku'), primary_key=True),
	  Column('store_id', None, ForeignKey('store.id'), primary_key=True),
	  Column('price', Numeric, default=0))
	  
	  
::

	class Level(object):
	
	  def __init__(self, name, parent=None):
	      self.name = name
	      self.parent = parent
	
	  def __repr__(self):
	      return '<Level %s>' % self.name
	
	class Category(object):
	
	  def __init__(self, name, level, parent=None):
	      self.name = name
	      self.level = level
	      self.parent = parent
	
	  def __repr__(self):
	      return '<Category %s.%s>' % (self.level.name, self.name)
	
	class Product(object):
	
	  def __init__(self, sku, msrp, summary=None):
	      self.sku = sku
	      self.msrp = msrp
	      self.summary = summary
	      self.categories = []
	      self.prices = []
	
	  def __repr__(self):
	      return '<Product %s>' % self.sku
	
	class ProductSummary(object):
	
	  def __init__(self, name, description):
	      self.name = name
	      self.description = description
	
	  def __repr__(self):
	      return '<ProductSummary %s>' % self.name
	
	class Region(object):
	
	  def __init__(self, name):
	      self.name = name
	
	  def __repr__(self):
	      return '<Region %s>' % self.name
	
	class Store(object):
	
	  def __init__(self, name):
	      self.name = name
	
	  def __repr__(self):
	      return '<Store %s>' % self.name
	
	class Price(object):
	
	  def __init__(self, product, store, price):
	      self.product = product
	      self.store = store
	      self.price = price
	
	  def __repr__(self):
	      return '<Price %s at %s for $%.2f>' % (
	          self.product.sku, self.store.name, self.price)
	  
	  
::

	segment_table = Table(
	  'segment', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('lat0', Float),
	  Column('long0', Float),
	  Column('lat1', Float),
	  Column('long1', Float))
	  
	  
::

	class RouteSegment(object):
	  def __init__(self, begin, end):
	      self.begin = begin
	      self.end = end
	  def __repr__(self):
	      return '<Route %s to %s>' % (self.begin, self.end)
	
	class MapPoint(object):
	  def __init__(self, lat, long):
	      self.coords = lat, long
	  def __composite_values__(self):
	      return self.coords
	  def __eq__(self, other):
	      return self.coords == other.coords
	  def __ne__(self, other):
	      return self.coords != other.coords
	  def __repr__(self):
	      return '(%s lat, %s long)' % self.coords
	  
	  
::

	class MapPointComparator(PropComparator):
	  def __lt__(self, other):
	      return and_(*[a<b for a, b in
	                    zip(self.prop.columns,
	                        other.__composite_values__())])
	
	mapper(RouteSegment, segment_table, properties=dict(
	  begin=composite(MapPoint,
	                  segment_table.c.lat0, segment_table.c.long0,
	                  comparator=MapPointComparator),
	  end=composite(MapPoint,
	                segment_table.c.lat1, segment_table.c.long1,
	                comparator=MapPointComparator)))
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric),
	  Column('image', BLOB))
	  
	  
::

	mapper(Product, product_table, properties=dict(
	  image=deferred(product_table.c.image)))
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric),
	  Column('image1', Binary),
	  Column('image2', Binary),
	  Column('image3', Binary))
	
	mapper(Product, product_table, properties=dict(
	  image1=deferred(product_table.c.image, group='images'),
	  image2=deferred(product_table.c.image, group='images'),
	  image3=deferred(product_table.c.image, group='images')))
	  
	  
::

	q = product_table.join(
	  product_summary_table,
	product_table.c.sku==product_summary_table.c.sku).alias('full_product')
	
	class FullProduct(object): pass
	
	mapper(FullProduct, q)
	  
	  
::

	mapper(Region, region_table, properties=dict(
	  stores=relation(Store,
	                  primaryjoin=(store_table.c.region_id
	                               ==region_table.c.id))))
	  
	  
::

	category_table = Table(
	  'category', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('level_id', None, ForeignKey('level.id')),
	  Column('parent_id', None, ForeignKey('category.id')),
	  Column('name', String(20)))
	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	product_category_table = Table(
	  'product_category', metadata,
	Column('product_id', None, ForeignKey('product.sku'),
	... primary_key=True),
	Column('category_id', None, ForeignKey('category.id'),
	... primary_key=True))
	  
	  
::

	mapper(Category, category_table, properties=dict(
	  products=relation(Product, secondary=product_category_table,
	primaryjoin=(product_category_table.c.category_id
	                                 == category_table.c.id),
	secondaryjoin=(product_category_table.c.product_id
	                                   == product_table.c.sku))))
	mapper(Product, product_table, properties=dict(
	  categories=relation(Category, secondary=product_category_table,
	primaryjoin=(product_category_table.c.product_id
	                                   == product_table.c.sku),
	secondaryjoin=(product_category_table.c.category_id
	                                     == category_table.c.id))))
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	product_summary_table = Table(
	  'product_summary', metadata,
	Column('sku', None, ForeignKey('product.sku'), primary_key=True),
	  Column('name', Unicode(255)),
	  Column('description', Unicode))
	  
	  
::

	mapper(ProductSummary, product_summary_table, properties=dict(
	  product=relation(Product, 
	                   backref=backref('summary', uselist=False))))
	mapper(Product, product_table)
	  
	  
::

	level_table = Table(
	  'level', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('parent_id', None, ForeignKey('level.id')),
	  Column('name', String(20)))
	  
	  
::

	mapper(Level, level_table, properties=dict(
	  children=relation(Level)))
	  
	  
::

	mapper(Level, level_table, properties=dict(
	  parent=relation(Level, remote_side=[level_table.c.parent_id],
	                  backref='children')))
	  
	  
::

	mapper(Region, region_table, properties=dict(
	  stores=relation(Store)))
	  
	  
::

	mapper(Region, region_table, properties=dict(
	  stores=relation(Store, collection_class=set)))
	  
	  
::

	class SetAndListLike(object):
	  __emulates__ = set
	  def __init__(self):
	      self._c = set()
	  def append(self, o):
	      self._c.add(o)
	  def remove(self, o):
	      self._c.remove(o)
	  def __iter__(self):
	      return iter(self._c)
	  
	  
::

	from sqlalchemy.orm.collections import collection
	
	class SetAndListLike(object):
	  __emulates__ = set
	  def __init__(self):
	      self._c = set()
	  @collection.appender
	  def append(self, o):
	      self._c.add(o)
	  def remove(self, o):
	      self._c.remove(o)
	  def __iter__(self):
	      return iter(self._c)
	  
	  
::

	mapper(Region, region_table, properties=dict(
	  stores=relation(Store,
	collection_class=column_mapped_collection(store_table.c.name)))
	  
	  
::

	mapper(Region, region_table, properties=dict(
	  stores=relation(Store,
	collection_class=attribute_mapped_collection('name')))
	  
	  
::

	engine1 = create_engine('sqlite://')
	engine2 = create_engine('sqlite://')
	
	metadata = MetaData()
	
	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	product_summary_table = Table(
	  'product_summary', metadata,
	Column('sku', None, ForeignKey('product.sku'), primary_key=True),
	  Column('name', Unicode(255)),
	  Column('description', Unicode))
	
	product_table.create(bind=engine1)
	product_summary_table.create(bind=engine2)
	
	stmt = product_table.insert()
	engine1.execute(
	  stmt,
	  [dict(sku="123", msrp=12.34),
	   dict(sku="456", msrp=22.12),
	   dict(sku="789", msrp=41.44)])
	stmt = product_summary_table.insert()
	engine2.execute(
	  stmt,
	  [dict(sku="123", name="Shoes", description="Some Shoes"),
	   dict(sku="456", name="Pants", description="Some Pants"),
	   dict(sku="789", name="Shirts", description="Some Shirts")])
	  
	  
::

	class Product(object):
	  def __init__(self, sku, msrp, summary=None):
	      self.sku = sku
	      self.msrp = msrp
	      self.summary = summary
	  def __repr__(self):
	      return '<Product %s>' % self.sku
	
	class ProductSummary(object):
	  def __init__(self, name, description):
	      self.name = name
	      self.description = description
	  def __repr__(self):
	      return '<ProductSummary %s>' % self.name
	
	clear_mappers()
	mapper(ProductSummary, product_summary_table, properties=dict(
	  product=relation(Product, 
	                   backref=backref('summary', uselist=False))))
	mapper(Product, product_table)
	  
	  
::

	Session = sessionmaker(class_=ShardedSession)
	  
	  
::

	engine1 = create_engine('sqlite://')
	engine2 = create_engine('sqlite://')
	
	metadata = MetaData()
	
	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	metadata.create_all(bind=engine1)
	metadata.create_all(bind=engine2)
	
	class Product(object):
	  def __init__(self, sku, msrp):
	      self.sku = sku
	      self.msrp = msrp
	  def __repr__(self):
	      return '<Product %s>' % self.sku
	
	clear_mappers()
	product_mapper = mapper(Product, product_table)
	
	def shard_chooser(mapper, instance, clause=None):
	  if mapper is not product_mapper:
	      return 'odd'
	  if (instance.sku 
	      and instance.sku[0].isdigit() 
	      and int(instance.sku[0]) % 2 == 0):
	      return 'even'
	  else:
	      return 'odd'
	
	def id_chooser(query, ident):
	  if query.mapper is not product_mapper:
	      return ['odd']
	  if (ident \
	      and ident[0].isdigit() 
	      and int(ident[0]) % 2 == 0):
	      return ['even']
	  return ['odd']
	
	def query_chooser(query):
	  return ['even', 'odd']
	  
	Session = sessionmaker(class_=ShardedSession)
	session = Session(
	  shard_chooser=shard_chooser,
	  id_chooser=id_chooser,
	  query_chooser=query_chooser,
	  shards=dict(even=engine1,
	              odd=engine2))
	  
	  
::

	
Querying and Updating at the ORM Level
==================================================================

::	
	
	# Create a Session class with the default
	#    options
	Session = sessionmaker(bind=engine)
	
	# Create an unbound Session class
	Session = sessionmaker()
	
	# Bind the Session class once the engine
	#    is available
	Session.configure(bind=engine)
	  
	  
::

	from sqlalchemy import *
	from sqlalchemy.orm import *
	
	engine = create_engine('sqlite://')
	metadata = MetaData(engine)
	
	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	
	class Product(object):
	  def __init__(self, sku, msrp, summary=None):
	      self.sku = sku
	      self.msrp = msrp
	      self.summary = summary
	      self.categories = []
	      self.prices = []
	  def __repr__(self):
	      return '<Product %s>' % self.sku
	
	mapper(Product, product_table)
	  
	  
::

	level_table = Table(
	  'level', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('parent_id', None, ForeignKey('level.id')),
	  Column('name', String(20)))
	
	category_table = Table(
	  'category', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('level_id', None, ForeignKey('level.id')),
	  Column('parent_id', None, ForeignKey('category.id')),
	  Column('name', String(20)))
	
	product_category_table = Table(
	  'product_category', metadata,
	Column('product_id', None, ForeignKey('product.sku'),
	... primary_key=True),
	Column('category_id', None, ForeignKey('category.id'),
	... primary_key=True))
	
	class Product(object):
	  def __init__(self, sku, msrp, summary=None):
	      self.sku = sku
	      self.msrp = msrp
	      self.summary = summary
	      self.categories = []
	      self.prices = []
	  def __repr__(self):
	      return '<Product %s>' % self.sku
	
	class Level(object):
	  def __init__(self, name, parent=None):
	      self.name = name
	      self.parent = parent
	  def __repr__(self):
	      return '<Level %s>' % self.name
	
	class Category(object):
	  def __init__(self, name, level, parent=None):
	      self.name = name
	      self.level = level
	      self.parent = parent
	  def __repr__(self):
	      return '<Category %s.%s>' % (self.level.name, self.name)
	
	# Clear the mappers so we can re-map the Product class
	#    with an additional property
	clear_mappers()
	
	mapper(Product, product_table, properties=dict(
	  categories=relation(Category, secondary=product_category_table,
	                      backref='products')))
	
	mapper(Level, level_table, properties=dict(
	  children=relation(Level, backref='parent'),
	  categories=relation(Category, backref='level')))
	
	mapper(Category, category_table, properties=dict(
	  children=relation(Category, backref='parent')))
	  
	  
::

	account_table = Table(
	  'account', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('balance', Numeric))
	
	class Account(object): pass
	
	mapper(Account, account_table)
	  
	  
::

	mapper(Product, product_table, properties=dict(
	  categories=relation(Category, secondary=product_category_table,
	                      backref='products')))
	
	mapper(Level, level_table, properties=dict(
	  children=relation(Level, backref='parent'),
	  categories=relation(Category, backref='level')))
	
	mapper(Category, category_table, properties=dict(
	  children=relation(Category, backref='parent')))
	  
	  
::

	Session.mapper(Product, product_table, properties=dict(
	  categories=relation(Category, secondary=product_category_table,
	                      backref='products')))
	
	Session.mapper(Level, level_table, properties=dict(
	  children=relation(Level, backref='parent'),
	  categories=relation(Category, backref='level')))
	
	Session.mapper(Category, category_table, properties=dict(
	  children=relation(Category, backref='parent')))
	  
	  
::

	
Inheritance Mapping
==================================================================

::
	
	class Product(object):
	  def __init__(self, sku, msrp):
	      self.sku = sku
	      self.msrp = msrp
	  def __repr__(self):
	      return '<%s %s>' % (
	          self.__class__.__name__, self.sku)
	
	class Clothing(Product):
	  def __init__(self, sku, msrp, clothing_info):
	      Product.__init__(self, sku, msrp)
	      self.clothing_info = clothing_info
	
	class Accessory(Product):
	  def __init__(self, sku, msrp, accessory_info):
	      Product.__init__(self, sku, msrp)
	      self.accessory_info = accessory_info
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True),
	  Column('msrp', Numeric),
	  Column('clothing_info', String),
	  Column('accessory_info', String),
	  Column('product_type', String(1), nullable=False))
	  
	  
::

	mapper(
	  Product, product_table,
	  polymorphic_on=product_table.c.product_type,
	  polymorphic_identity='P')
	
	mapper(Clothing, inherits=Product,
	     polymorphic_identity='C')
	
	mapper(Accessory, inherits=Product,
	     polymorphic_identity='A')
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True),
	  Column('msrp', Numeric))
	
	clothing_table = Table(
	  'clothing', metadata,
	  Column('sku', String(20), primary_key=True),
	  Column('msrp', Numeric),
	  Column('clothing_info', String))
	
	accessory_table = Table(
	  'accessory', metadata,
	  Column('sku', String(20), primary_key=True),
	  Column('msrp', Numeric),
	  Column('accessory_info', String))
	  
	  
::

	mapper(Product, product_table)
	mapper(Clothing, clothing_table)
	mapper(Accessory, accessory_table)
	  
	  
::

	mapper(
	  Product, product_table, select_table=punion,
	  polymorphic_on=punion.c.type_,
	  polymorphic_identity='P')
	mapper(Clothing, clothing_table, inherits=Product,
	     polymorphic_identity='C',
	     concrete=True)
	mapper(Accessory, accessory_table, inherits=Product,
	     polymorphic_identity='A',
	     concrete=True)
	  
	  
::

	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True),
	  Column('msrp', Numeric),
	  Column('product_type', String(1), nullable=False))
	
	clothing_table = Table(
	  'clothing', metadata,
	  Column('sku', None, ForeignKey('product.sku'),
	         primary_key=True),
	  Column('clothing_info', String))
	
	accessory_table = Table(
	  'accessory', metadata,
	  Column('sku', None, ForeignKey('product.sku'),
	         primary_key=True),
	  Column('accessory_info', String))
	  
	  
::

	mapper(
	  Product, product_table, 
	  polymorphic_on=product_table.c.product_type,
	  polymorphic_identity='P')
	
	mapper(Clothing, clothing_table, inherits=Product,
	     polymorphic_identity='C')
	
	mapper(Accessory, accessory_table, inherits=Product,
	     polymorphic_identity='A')
	  
	  
::

	mapper(
	  Product, product_table, 
	  polymorphic_on=product_table.c.product_type,
	  polymorphic_identity='P',
	  polymorphic_fetch='deferred')
	
	mapper(Clothing, clothing_table, inherits=Product,
	     polymorphic_identity='C')
	
	mapper(Accessory, accessory_table, inherits=Product,
	     polymorphic_identity='A')
	  
	  
::

	pjoin = product_table
	pjoin = pjoin.outerjoin(clothing_table)
	pjoin = pjoin.outerjoin(accessory_table)
	
	mapper(
	  Product, product_table, 
	  polymorphic_on=product_table.c.product_type,
	  polymorphic_identity='P',
	  select_table=pjoin)
	
	mapper(Clothing, clothing_table, inherits=Product,
	     polymorphic_identity='C')
	
	mapper(Accessory, accessory_table, inherits=Product,
	     polymorphic_identity='A')
	  
	  
::

	store_table = Table(
	  'store', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('name', String))
	
	inventory_table = Table(
	  'inventory', metadata,
	  Column('store_id', None, ForeignKey('store.id')),
	  Column('product_id', None, ForeignKey('product.sku')),
	  Column('quantity', Integer, default=0)
	
	class Store(object): pass
	
	class Inventory(object): pass
	
	mapper(Store, store_table, properties=dict(
	  inventory=relation(Inventory, backref='store')))
	
	mapper(Inventory, inventory_table, properties=dict(
	  product=relation(Product, backref='inventory')))
	  
	  
::

	vendor_table = Table(
	  'vendor', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('name', String))
	
	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True),
	  Column('msrp', Numeric),
	  Column('vendor_id', None, ForeignKey('vendor.id'))
	
	clothing_table = Table(
	  'clothing', metadata,
	  Column('sku', String(20), primary_key=True),
	  Column('msrp', Numeric),
	  Column('vendor_id', None, ForeignKey('vendor.id'),
	  Column('clothing_info', String))
	
	accessory_table = Table(
	  'accessory', metadata,
	  Column('sku', String(20), primary_key=True),
	  Column('msrp', Numeric),
	  Column('vendor_id', None, ForeignKey('vendor.id'),
	  Column('accessory_info', String))
	
	punion = polymorphic_union(
	  dict(P=product_table,
	       C=clothing_table,
	       A=accessory_table),
	  'type_')
	
	mapper(
	  Product, product_table, select_table=punion,
	  polymorphic_on=punion.c.type_,
	  polymorphic_identity='P')
	
	mapper(Clothing, clothing_table, inherits=Product,
	     polymorphic_identity='C',
	     concrete=True)
	
	mapper(Accessory, accessory_table, inherits=Product,
	     polymorphic_identity='A',
	     concrete=True)
	
	class Vendor(object): pass
	
	mapper(Vendor, vendor_table, properties=dict(
	  products=relation(Product)))
	  
	  
::

	
Elixir: A Declarative Extension to SQLAlchemy
==================================================================

::
	
	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	store_table = Table(
	  'store', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('name', Unicode(255)))
	product_price_table = Table(
	  'product_price', metadata,
	Column('sku', None, ForeignKey('product.sku'), primary_key=True),
	Column('store_id', None, ForeignKey('store.id'), primary_key=True),
	  Column('price', Numeric, default=0))
	
	class Product(object):
	  def __init__(self, sku, msrp):
	      self.sku = sku
	      self.msrp = msrp
	      self.prices = []
	  def __repr__(self):
	      return '<Product %s>' % self.sku
	
	class Store(object):
	  def __init__(self, name):
	      self.name = name
	  def __repr__(self):
	      return '<Store %s>' % self.name
	
	class Price(object):
	  def __init__(self, product, store, price):
	      self.product = product
	      self.store = store
	      self.price = price
	  def __repr__(self):
	      return '<Price %s at %s for $%.2f>' % (
	          self.product.sku, self.store.name, self.price)
	
	mapper(Product, product_table, properties=dict(
	  prices=relation(Price, backref='product')))
	mapper(Store, store_table, properties=dict(
	  prices=relation(Price, backref='store')))
	mapper(Price, product_price_table)
	  
	  
::

	class Product(Entity):
	  sku=Field(String(20), primary_key=True)
	  msrp=Field(Numeric)
	  prices=OneToMany('Price')
	  
	  def __repr__(self):
	      return '<Product %s>' % self.sku
	
	class Store(Entity):
	  name=Field(Unicode(255))
	  prices=OneToMany('Price')
	  
	  def __repr__(self):
	      return '<Store %s>' % self.name
	
	class Price(Entity):
	  price=Field(Numeric, default=0)
	  product=ManyToOne('Product')
	  store=ManyToOne('Store')
	  
	  def __repr__(self):
	      return '<Price %s at %s for $%.2f>' % (
	          self.product.sku, self.store.name, self.price)
	  
	  
::

	elixir.options_defaults['autosetup'] = True
	  
	  
::

	from elixir import *
	
	metadata.bind = 'sqlite://'
	
	class Product(Entity):
	  has_field('sku', String(20), primary_key=True)
	  has_field('msrp', Numeric)
	  has_many('prices', of_kind='Price')
	
	class Store(Entity):
	  has_field('name', Unicode(255))
	  has_many('prices', of_kind='Price')
	
	class Price(Entity):
	  has_field('price', Numeric, default=0)
	  belongs_to('product', of_kind='Product')
	  belongs_to('store', of_kind='Store')
	  
	  
::

	class Price(Entity):
	  has_field('price', Numeric, default=0)
	  belongs_to('product', of_kind='Product')
	  belongs_to('store', of_kind='Store')
	  has_field('store_name', through='store', attribute='name')
	  has_field('sku', through='product')
	  
	  
::

	class Product(Entity):
	  has_field('sku', String(20), primary_key=True)
	  has_field('msrp', Numeric)
	
	  # Using has_property DSL
	  has_property(
	      'sale_price1',
	      lambda c: column_property(c.msrp * 0.9))
	
	  # Using GenericProperty attribute
	  sale_price2 = GenericProperty(
	      lambda c: column_property(c.msrp * 0.8))
	
	  # Using ColumnProperty attribute
	  sale_price2 = ColumnProperty(
	      lambda c: c.msrp * 0.8)
	  
	  
::

	class Entity2(Entity):
	  entity1=ManyToOne('package.model1.Entity')
	  
	  
::

	class Product(Entity):
	  using_options(inheritance='multi', polymorphic=True)
	  sku=Field(String(20), primary_key=True)
	  msrp=Field(Numeric)
	
	class Clothing(Product):
	  using_options(inheritance='multi', polymorphic=True)
	  clothing_info=Field(String)
	
	class Accessory(Product):
	  using_options(inheritance='multi', polymorphic=True)
	  accessory_info=Field(String)
	  
	  
::

	class Address(Entity):
	  has_field('street', Unicode(255))
	  has_field('city', Unicode(255))
	  has_field('postal_code', Unicode(10))
	
	# Create the DSL statement.
	is_addressable = associable(Address, 'addresses')
	
	class Brand(Entity):
	  has_field('name', Unicode(255)),
	  has_field('description', Unicode)
	  is_addressable()
	
	class Retailer(Entity):
	  has_field('name', Unicode(255)),
	  has_field('description', Unicode)
	  is_addressable()
	  
	  
::

	class Product(Entity):
	  has_field('sku', String(20), primary_key=True)
	  has_field('msrp', Numeric)
	  acts_as_versioned()
	
	  def __repr__(self):
	      return '<Product %s, mrsp %s>' % (self.sku, self.msrp)
	
	  @after_revert
	  def price_rollback(self):
	      print "Rolling back prices to %s" % self.msrp
	  
	  
::

	
SqlSoup: An Automatic Mapper for SQLAlchemy
==================================================================

::
	
	from sqlalchemy import *
	
	engine = create_engine('sqlite:///chapter10.db')
	
	metadata = MetaData(engine)
	
	product_table = Table(
	  'product', metadata,
	  Column('sku', String(20), primary_key=True), 
	  Column('msrp', Numeric))
	store_table = Table(
	  'store', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('name', Unicode(255)))
	product_price_table = Table(
	  'product_price', metadata,
	Column('sku', None, ForeignKey('product.sku'), primary_key=True),
	Column('store_id', None, ForeignKey('store.id'), primary_key=True),
	  Column('price', Numeric, default=0))
	
	metadata.create_all()
	
	stmt = product_table.insert()
	stmt.execute([dict(sku="123", msrp=12.34),
	            dict(sku="456", msrp=22.12),
	            dict(sku="789", msrp=41.44)])
	stmt = store_table.insert()
	stmt.execute([dict(name="Main Store"),
	            dict(name="Secondary Store")])
	stmt = product_price_table.insert()
	stmt.execute([dict(store_id=1, sku="123"),
	            dict(store_id=1, sku="456"),
	            dict(store_id=1, sku="789"),
	            dict(store_id=2, sku="123"),
	            dict(store_id=2, sku="456"),
	            dict(store_id=2, sku="789")])
	  
	  
::

	
Other SQLAlchemy Extensions
==================================================================

::
	
	user_table = Table(
	  'user', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('user_name', String(255), unique=True),
	  Column('password', String(255)))
	
	brand_table = Table(
	  'brand', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('name', String(255)))
	
	sales_rep_table = Table(
	  'sales_rep', metadata,
	Column('brand_id', None, ForeignKey('brand.id'), primary_key=True),
	Column('user_id', None, ForeignKey('user.id'), primary_key=True),
	  Column('commission_pct', Integer, default=0))
	  
	  
::

	class User(object): pass
	class Brand(object): pass
	class SalesRep(object): pass
	
	mapper(User, user_table, properties=dict(
	  sales_rep=relation(SalesRep, backref='user', uselist=False)))
	mapper(Brand, brand_table, properties=dict(
	  sales_reps=relation(SalesRep, backref='brand')))
	mapper(SalesRep, sales_rep_table)
	  
	  
::

	class Brand(object):
	  @property
	  def users(self):
	      return [ sr.user for sr in self.sales_reps ]
	  
	  
::

	from sqlalchemy.ext.associationproxy import association_proxy
	
	class Brand(object):
	  users=association_proxy('sales_reps', 'user')
	  
	  
::

	mapper(Brand, brand_table, properties=dict(
	  sales_reps=relation(SalesRep, backref='brand')))
	Brand.users=association_proxy('sales_reps', 'user')
	  
	  
::

	class User(object):
	  def __init__(self, user_name=None, password=None):
	      self.user_name=user_name
	      self.password=password
	
	class Brand(object):
	  def __init__(self, name=None):
	      self.name = name
	
	class SalesRep(object):
	  def __init__(self, user=None, brand=None, commission_pct=0):
	      self.user = user
	      self.brand = brand
	      self.commission_pct=commission_pct
	  
	  
::

	Brand.users=association_proxy(
	  'sales_reps', 'user',
	  creator=lambda u:SalesRep(user=u, commission_pct=10))
	  
	  
::

	from sqlalchemy.orm.collections import attribute_mapped_collection
	
	reps_by_user_class=attribute_mapped_collection('user')
	
	mapper(Brand, brand_table, properties=dict(
	  sales_reps_by_user=relation(
	      SalesRep, backref='brand',
	      collection_class=reps_by_user_class)))
	Brand.commissions=association_proxy(
	  'sales_reps_by_user', 'commission_pct',
	creator=lambda key,value: SalesRep(user=key, commission_pct=value))
	  
	  
::

	todo_list_table = Table(
	  'todo_list', metadata,
	  Column('name', Unicode(255), primary_key=True))
	
	todo_item_table = Table(
	  'todo_item', metadata,
	  Column('id', Integer, primary_key=True),
	  Column('list_name', None, ForeignKey('todo_list.name')),
	  Column('list_position', Integer),
	  Column('value', Unicode))
	  
	  
::

	class TodoList(object):
	  def __init__(self, name):
	      self.name = name
	  def __repr__(self):
	      return '<TodoList %s>' % self.name
	
	class TodoItem(object):
	  def __init__(self, value, position=None):
	      self.value = value
	      self.list_position = position
	  def __repr__(self):
	      return '<%s: %s>' % (self.list_position, self.value)
	
	mapper(TodoList, todo_list, properties=dict(
	  items=relation(TodoItem,
	                 backref='list',
	                 order_by=[todo_item_table.c.list_position])))
	mapper(TodoItem, todo_item)
	  
	  
::
