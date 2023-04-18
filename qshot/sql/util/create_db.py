from __future__ import absolute_import

import os, imp
os.environ['CREATING_DB'] = '1'

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot
import _qshot_bootstrap
_qshot_bootstrap.bootstrap_sqalchemy()

qshot._CREATING_TABLES = True # quickfix for some onscure new bug - don't init events while creating tables
import sqlalchemy
import qshot.sql.base as base
import qshot.sql.model

_dbconfig = qshot.database_config()
_dbconfig.init(caller='session')
CHARSET = '?charset=utf8'

def init(database  = _dbconfig.database,
         in_memory = _dbconfig.sqlite_in_memory):

	database_url = _dbconfig.database_url
	if qshot.sql.config.CONNECTION_POOLING:
		# Impose a limit on the number of open connections
		from sqlalchemy.pool import QueuePool
		poolclass = QueuePool
	else:
		poolclass = None

	engine = sqlalchemy.create_engine(database_url+CHARSET,
                                      echo = True,
                                      convert_unicode = True)

	base.DeclarativeBase.metadata.create_all(engine)

	sessionmaker = sqlalchemy.orm.sessionmaker(bind=engine)
	session = sessionmaker()
	return session


if __name__=='__main__':
	# -database mysql://root:a@localhost:3306/qshot4
	init()


"""
CREATE TABLE `Service` (
	id INTEGER NOT NULL AUTO_INCREMENT,
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL DEFAULT '0',
	fm INTEGER,
	code VARCHAR(128),
	type VARCHAR(128),
	`order` INTEGER,
	description VARCHAR(256),
	mail_support VARCHAR(256),
	mail_cc VARCHAR(256),
	mail_subject VARCHAR(256),
	sync_date DATETIME,
	sync_status VARCHAR(128),
	updated_by_id INTEGER,
	created_by_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1))
)

CREATE TABLE `ProjectCost` (
	id INTEGER NOT NULL AUTO_INCREMENT,
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL DEFAULT '0',
	fm INTEGER,
	code VARCHAR(128),
	details VARCHAR(128),
	total_cost INTEGER,
	storage_tb INTEGER,
	cost_per_tb INTEGER,
	sync_date DATETIME,
	sync_status VARCHAR(128),
	project_id INTEGER,
	projectname VARCHAR(256) COMMENT 'Jo is a lazy bastard',
	project_placeholder BOOL,
	updated_by_id INTEGER,
	created_by_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1)),
	FOREIGN KEY(project_id) REFERENCES `Project` (id),
	CHECK (project_placeholder IN (0, 1))
)


CREATE TABLE `Position` (
	code VARCHAR(256) COMMENT 'String(256) - The entity''s name. This is required on all entity types, and usually must be unique on a per project basis. Lower case is reccomended.',
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL DEFAULT '0',
	id INTEGER NOT NULL AUTO_INCREMENT,
	fm INTEGER,
	name_cached VARCHAR(256) COMMENT 'Inherited from Role.',
	name_override BOOL COMMENT 'Name is DIFFERENT from default name on Role',
	role_id INTEGER,
	rolename VARCHAR(256),
	role_placeholder BOOL,
	user_id INTEGER,
	username VARCHAR(256) COMMENT 'Debug column for user shortname/code. Do not use this in production',
	user_placeholder BOOL,
	department_id INTEGER,
	departmentname VARCHAR(256),
	department_placeholder BOOL,
	project_id INTEGER,
	projectname VARCHAR(256) COMMENT 'Jo is a lazy bastard',
	project_placeholder BOOL,
	tagstr VARCHAR(2048) COMMENT 'qshot only',
	start_date DATE COMMENT 'Qore: qa_positions.startdate',
	end_date DATE COMMENT 'Qore: qa_positions.enddate',
	comment VARCHAR(2048) COMMENT 'Qore: qa_positions.comment',
	status VARCHAR(128) COMMENT 'Qore: qa_positions.status',
	sync_status VARCHAR(2048) COMMENT 'Qore -> Qshot sync status',
	sync_date DATETIME COMMENT 'Qore -> Qshot sync status',
	workload INTEGER COMMENT 'Some Qore column - not sure',
	primary_position INTEGER COMMENT 'Some Qore column - not sure',
	employment_type VARCHAR(128) COMMENT 'Qore: qa_positions.qa_employment_type',
	`order` INTEGER COMMENT 'Some Qore column',
	location_override VARCHAR(256) COMMENT 'Position specific override of role.location',
	responsibility_override TEXT COMMENT 'Position specific override of role.responsibility',
	updated_by_id INTEGER,
	created_by_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1)),
	CHECK (name_override IN (0, 1)),
	FOREIGN KEY(role_id) REFERENCES `Role` (id),
	CHECK (role_placeholder IN (0, 1)),
	FOREIGN KEY(user_id) REFERENCES `User` (id),
	CHECK (user_placeholder IN (0, 1)),
	FOREIGN KEY(department_id) REFERENCES `Department` (id),
	CHECK (department_placeholder IN (0, 1)),
	FOREIGN KEY(project_id) REFERENCES `Project` (id),
	CHECK (project_placeholder IN (0, 1))
)


CREATE TABLE `Client` (
	id INTEGER NOT NULL AUTO_INCREMENT,
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL DEFAULT '0',
	code VARCHAR(128),
	contact VARCHAR(128),
	address VARCHAR(128),
	mail VARCHAR(128),
	phone VARCHAR(128),
	web VARCHAR(128),
	fm INTEGER,
	about TEXT,
	sync_date DATETIME,
	updated_by_id INTEGER,
	created_by_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1))
)


CREATE TABLE `Software` (
	id INTEGER NOT NULL AUTO_INCREMENT,
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL DEFAULT '0',
	fm INTEGER,
	code VARCHAR(128),
	type VARCHAR(128),
	cost_nok INTEGER,
	description VARCHAR(256),
	cost_per_tb INTEGER,
	url VARCHAR(128),
	sync_date DATETIME,
	sync_status VARCHAR(128),
	updated_by_id INTEGER,
	created_by_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1))
)

CREATE TABLE `UserService` (
	id INTEGER NOT NULL AUTO_INCREMENT,
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL DEFAULT '0',
	fm INTEGER,
	code VARCHAR(128),
	user_id INTEGER,
	username VARCHAR(256),
	service_id INTEGER,
	servicename VARCHAR(256),
	status VARCHAR(128),
	note VARCHAR(128),
	data VARCHAR(256),
	start_date DATE,
	end_date DATE,
	mail_support VARCHAR(256),
	mail_cc VARCHAR(256),
	mail_subject VARCHAR(256),
	mail_body VARCHAR(2000),
	meta VARCHAR(256),
	sync_date DATETIME,
	sync_status VARCHAR(128),
	updated_by_id INTEGER,
	created_by_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1)),
	FOREIGN KEY(user_id) REFERENCES `User` (id),
	FOREIGN KEY(service_id) REFERENCES `Service` (id)
)
CREATE TABLE `ProjectService` (
	id INTEGER NOT NULL AUTO_INCREMENT,
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL DEFAULT '0',
	fm INTEGER,
	code VARCHAR(128),
	project_id INTEGER,
	projectname VARCHAR(256),
	service_id INTEGER,
	servicename VARCHAR(256),
	status VARCHAR(128),
	groupname VARCHAR(128),
	note VARCHAR(128),
	mail_support VARCHAR(256),
	mail_subject VARCHAR(256),
	mail_body VARCHAR(2000),
	sync_date DATETIME,
	sync_status VARCHAR(128),
	updated_by_id INTEGER,
	created_by_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1)),
	FOREIGN KEY(project_id) REFERENCES `Project` (id),
	FOREIGN KEY(service_id) REFERENCES `Service` (id)
)
"""