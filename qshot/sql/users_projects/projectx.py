# -*- coding: utf-8-*-

from __future__ import print_function, division
import datetime as dt

import sqlalchemy
from sqlalchemy.orm import validates
from sqlalchemy import not_, or_, and_, or_
from sqlalchemy import Column, Unicode, Date, BigInteger, Integer, Float, String, Boolean

import qshot
from qshot.sql import base
from qshot.sql.schema import SCHEMA

class Project(base.EntityBase, base.DeclarativeBase, base.Thumbnail_mixin): # import order is important here
	__tablename__ =  'Project'

	# main data
	name         = Column(Unicode(256),   nullable=True)
	client       = Column(Unicode(256),   nullable=True) # move to separate table for clients?
	project_type = Column(String(32),     default='')
	technique    = Column(String(32),     default='')
	status       = Column(String(32),     default='')
	description  = Column(Unicode(2000))
	tag_str      = Column(Unicode(512),   default=u'') # this should be named tagstr!
	properties   = Column(Unicode(2048),  default=u'')
	fm           = Column(Integer,        nullable=True, doc='ID of corresponding entry in FileNaker')

	# production info
	start_date   = Column(Date) # default can't be '' because SqLite will fail
	due_date     = Column(Date) # default can't be '' because SqLite will fail
	year         = Column(Integer,         default=dt.datetime.now().year)
	agency       = Column(Unicode(256),    nullable=True) # move to separate tale or agencies?
	pitch        = Column(Boolean,         nullable=True)

	# tech
	resolution   = Column(String(32))
	fps          = Column(Integer,         nullable=True)

	# credits - deprecating most of these
	credits           = Column(Unicode(2345))                 # deprecate?
	crew_director     = Column(Unicode(64),   nullable=True)  # deprecate?
	crew_art_director = Column(Unicode(64),   nullable=True)  # deprecate?
	crew_producer     = Column(Unicode(64),   nullable=True)  # deprecate?
	crew_supervisor   = Column(Unicode(64),   nullable=True)  # deprecate?
	crew_production_manager = Column(Unicode(64))             # deprecate?

	# paths
	path_root           = Column(Unicode(256), default=u'',
									doc=("The project root folder. Equivalent to the PROJECTDIR environment variable."
										 " This should be the folder where the asset, footage, output, etc folders are located."
										 " This is set as the project's PROJEDTDIR variable."))
	path_unc            = Column(Unicode(256), default=u'',
									doc=("UNC equivalent to path_root. This is set"
										 " as the projects's PROJECTUNC environment variable"))

	path_movie          = Column(Unicode(256), default=u'')  # deprecate?
	path_online         = Column(Unicode(256), default=u'')  # deprecate?
	path_offline        = Column(Unicode(256), default=u'')  # deprecate?
	path_root_exists    = Column(Boolean, default=False)     # deprecate?
	path_movie_exists   = Column(Boolean, default=False)     # deprecate?

	#maya_version         = Column(String(16), default='')

	def __repr__(self):
		try:
			return "%s(name='%s', code='%s', id=%s)" \
					   % (self.__class__.__name__, self.name, self.code, self.id)
		except: # UnicodeEncode/Decode error - can't remember which
			return "%s(code='%s', id=%s)" \
					   % (self.__class__.__name__, self.code, self.id)

	@property
	def type(self): # deprecate
		print("Warning: Use 'project_type', not 'type'")
		return self.project_type

	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		return data

	@validates('path_root')
	def validate_path_root(self, key, value):
		if not value:
			return ''
		value = value.replace('\\','/')
		while value.endswith('/'): # strip trailing slash
			value = value[:-1]
		if value[1]==':': # upper case drive letter
			value = value[0].upper() + value[1:]
		return value

	@validates('projectunc')
	def validate_projectunc(self, key, value):
		if not value:
			return ''
		value = os.path.normpath(value).replace('\\','/')
		while value.endswith('/'): # strip trailing slash
			value = value[:-1]
		if value.startswith('//qfile02/'):
			value = value.replace('//qfile02/', '//qfile02.qvisten.no/')
		elif value.startswith('//storage01/'):
			value = value.replace('//storage01/', '//storage01.qvisten.no/')
		return value

	@validates('fps')
	def _validate_fps(self, key, value):
		return self._validate_int(value, set_zero_to_none=True)

	@validates('size')
	def _validate_size(self, key, value):
		return self._validate_int(value, set_zero_to_none=True)

	@validates('year')
	def _validate_year(self, key, value):
		return self._validate_int(value, set_zero_to_none=True)

	@validates('code')
	def _validate_code(self, key, value):
		"""Update ``projectname`` value on all entitities that are linked to this project"""
		if value=='default':
			raise qshot.exc.ArgumentError("A project's code cannot be 'default'")
		old_value = self.code
		if not self.id:
			if not value:
				raise qshot.exc.SchemaError('Project code is empty')
			if not self.name:
				self.name = value

		for col in sorted(SCHEMA['Project'].keys()):
			data = SCHEMA['Project'][col]
			if col in ('created_by','updated_by'):
				continue
			if data['type']=='RelationshipProperty':
				entities = [x for x in getattr(self, col) if x.projectname==old_value]
				if entities and hasattr(entities[0], 'projectname'):
					[setattr(x, 'projectname', value) for x in entities]
					print('Update projectname on %i %ss' \
					      % (len(entities), entities[0].entity_type.lower()))
		return value