import os, sys, time

import qshot.loggers
from _dependencies.dicts import sdict

import sg_base as base
import sg_data as data
import schema
_schema = schema.Schema(schema.SCHEMA)

_PROJECT_KEYS = ['code', 'id', 'sg_root', 'sg_shortname', 'sg_status', 'sg_type']

ENTITY_TYPES = ['Shot', 'Take']


import UserDict
class Session(UserDict.UserDict):
	__shared_state__ = dict([(typ, {}) for typ in ENTITY_TYPES])
	def __init__(self):
		self.data = self.__shared_state__

	def clear(self):
		for typ in ENTITY_TYPES:
			self[typ].clear()

class EntityCore(object):
	'''Basic entity list functionality. This does not include any Shotgun or
	database functionality, so it can be used as base for standalone Entity
	classes.'''
	__session__ = Session()
	__schemas__ = _schema
	__version__ = '1.5.2'
	__persistent__ = True

	__pending__ = {}
	__pending_new__ = {}
	__pending_thumbnails__ = []

	_schema_strict = True

	ask_code = 0
	ask_id = 0

	def __new__(cls, data=None, **kwargs):
		if not hasattr(cls, '__schemas__') and not hasattr(cls, '__schema__'):
			cls._set_schema()

		# Entity type is derived from classname - eg Asset, AssetList = Asset
		if not hasattr(cls, 'type'):
			cls.type = cls.__name__.replace('List', '')
			if cls.type=='Seq':
				cls.type = 'Sequence'

		if not data: # empty entity
			return object.__new__(cls)

		if cls.__persistent__:
			# If this is an entity, not an entitylist, look for any existing copy
			# of this entity (entity_type/id) in session.
			# Return that if any found, instead of making a new one
			entities = cls.__session__[cls.type]
			if isinstance(data, dict) and data.get('id') in entities:
				return cls.__session__[cls.type][data['id']]

		return object.__new__(cls) # didnt exist in session; return new

	def __init__(self):
		#if self.__persistent__:
		if self.type == 'Seq':
			self.__class__.type = 'Sequence'
			print "self.__class__.type = 'Sequence' wtf"
		self.__dict__['schema'] = self.__schemas__[self.type]

	def setattr(self, key, value):
		self.__dict__[key] = value

	@classmethod
	def new_session(cls):
		cls.__session__.clear()
		if hasattr(cls, '__pending__'):
			cls.__pending__.clear()
			cls.__pending_new__.clear()
			t = cls.__pending_thumbnails__
			[t.pop() for z in xrange(len(t))] # preserve reference
		return cls.__session__



	@classmethod
	def _get_entity_object(cls, sg_entity_data):
		'''Takes a Shotgun entity and returns the corresponding sg_model Entity object.
		If Entity object is from session cache, updates it with the Shotgun data.
		For example

		1. We have previosuly fetched a bunch of sequences, so we have a cached
		   list of sequences stored in session - for example...

		      {'code': 'seq1, 'id': 29, 'title': 'Opening Credits'},
				 {'code': 'seq2, 'id': 30, 'title': 'Rabbit Happy'}},
			     {'code': 'seq3, 'id': 31, 'title': 'Squirrels planning evil'}}]

		2. We perform a Shotgun query for certain sequences, specifying that we
		  want to return the 'title' and 'status' fields. In this particular case,
		  the result of the query is three sequences: ::

			 {'code': 'seq2, 'id': 30, 'title': 'Rabbit Dancing with Joy', 'status': 'ip'}}
			 {'code': 'seq3, 'id': 31, 'title': 'Squirrels planning evil', 'status': 'cmpt'}}
			 {'code': 'seq4, 'id': 32, 'title': 'Rabbit eating', 'status': 'cmpt'}}

			Notice that in this example, the title field on seq2 has changed since
			we made our original query

		3. Once we got the Shotgun result, we look in session for
		   existing entries for the sequences that were returned. In this case,
		   we'll find that seq 2 and 3 already exists in the session, while seq4
		   does not.

		4. We apply the returned Shotgun data to the corresponding sequences in
		   session, so that it is up to date with the latest result from Shotgun
		  (at least for the fields we requested). ::

			{'code': 'seq2, 'id': 30, 'title': 'Rabbit Dancing with Joy', 'status': 'ip'}}
			{'code': 'seq3, 'id': 31, 'title': 'Squirrels planning evil', 'status': 'cmpt'}}
			{'code': 'seq4, 'id': 32, 'title': 'Squirrels planning evil', 'status': 'cmpt'}}

		5. If any of the returned sequences are not in session (in this case, seq4),
		   we'll create Sequence instances of them and add those to session.

		6. Finally, we'll return a ``SeqList`` containing the Sequence objects
		   for those sequences that were returned from Shotgun.
		'''
		entity_type = sg_entity_data['type']

		if cls.__persistent__:
			# look for an entity of this type with this id in session
			session_entity = cls.__session__[sg_entity_data['type']].get(sg_entity_data['id'])

			if session_entity:
				# This entity has already been requested previously in current session,
				# so it has been stored in __session__. Update the existing, session session_entity
				# with whatever data we just got from Shotgun.
				cls._update_data(session_entity, sg_entity_data)

				return session_entity

		# not persistent, or the entity wasn't found among the ones in session.
		# Most likely, it has not been included in previous search results - or
		# it has just been created in Shotgun/database.

		# which Entity class to use (Project, Asset, Seq etc)
		entity_class = cls._get_entity_class(entity_type, False)

		# instance the entity
		entity = entity_class(sg_entity_data)

		if cls.__persistent__:
			# add to session
			cls.__session__[entity_type][sg_entity_data['id']] = entity

		return entity


	@classmethod
	def _get_entity_class(cls, entity_type, entitylist):
		return cls.entity_class


class EntityList(EntityCore):
	__name_equals_code__ = True

	def __init__(self, data=None):
		EntityCore.__init__(self)
		self.set_list(data)


	def set_list(self, data):
		self.__dict__.update({'data': [], 'named': {}})
		if not data:
			#self.__dict__['data'] = []
			return

		for i, d in enumerate(data):
			if not isinstance(d, Entity):
				data[i] = self._get_entity_object(d)

##		if not all([isinstance(d, Entity) for d in data]):
##			raise TypeError('Expected entity')
		self.__dict__['data'] = list(data)

		if 'code' in self.schema:
			self.__dict__['named'] = sdict(dict([(e['code'], e) for e in data]))

	set_data = set_list


	def __getattr__(self, key):
		if key in dir(self.entity_class):
			typ = self.type
			raise AttributeError("'%s' is a method or property on the %s class; not on this class (%sList)"\
			                     % (key, self.type,self.type))
		elif key in self.named:
			return self.named[key]

		raise AttributeError(key)

	def __getitem__(self, key):
		if isinstance(key, int):
			return self.data[key]
		if key in self.__dict__:
			return self.__dict__[key]
		return self.__getattr__(key)

	def __iter__(self):
		'''Makes EntityList iterable.
		This is the same as ``for e in self.data``
		'''
		return iter(self.data)

	def __repr__(self):
		return str([e.__repr__() for e in self.data])

	def get(self, arg, default=None):
		#if isinstance(code, list):
		#	code.extend([['id','is',e.id] for e in self.data])
		#	return self.find(code, filter_operator='any')

		# Note: We ask directly for code and id here instead of going through
		# Data.__getattr)). Huge difference in speed if there are many calls to
		# here (from 2 sec to 0.2 sec, for example)
		# TODO: Assert that entity has code
		if isinstance(arg, basestring):
			entities = [e for e in self.data if e.data.__dict__['code']==arg]
		elif isinstance(arg, int):
			entities = [e for e in self.data if e.data.__dict__['id']==arg]
		elif isinstance(arg, dict) \
		     and 'id' in arg and arg.get('type')==self.type:
			entities = [e for e in self.data if e.data.__dict__['id']==arg['id']]
		else:
			raise TypeError(str(type(arg)))

		if not entities:
			return default
		if len(entities)>1:
			raise Exception('Found more than one matching entity: ' +\
			                ', '.join([repr(e) for e in entities]))
		return entities[0]

	def extract(self, deepcopy=False, pickleable=False):
		if deepcopy:
			# need a good reasomn forthis, man
			print 'EntityList.extract > deepcopy'
		return [e.extract(deepcopy=deepcopy, pickleable=pickleable) for e in self]

	def names(self):#, include_pending=False):
		names = [e.data.__dict__['code'] for e in self.data]
		#if include_pending:
		#	pending = self.get_pending_new()#.get('new', {}).get(self.type, {})
		#	names.extend([e.code for e in pending.data])#pending.names())
		return sorted(map(unicode, names), key=unicode.lower)

	def sorted(self, key):
		'''Returns list of entities sorted (case insensitively) by given key'''
		key = self.schema.key(key, True)
		if not self.has_fetched(key):
			self.fetch(key)

		slist = []
		for e in self.data:
			if isinstance(e[key], basestring):
				slist.append((e[key].lower(), e))
			else:
				slist.append((e[key], e))

		#data = [(str(e[key]).lower(), e) for e in self.data]]
		sort_list = sorted([d for d in slist])
		return [e[1] for e in sort_list]

	def first(self, key=''):
		return key and self.sorted(key)[-1] or self.data[-1]

	def last(self, key=''):
		return key and self.sorted(key)[-1] or self.data[-1]


	# -----------------------------------------------------------------------------------------------
	# -----------------------------------------------------------------------------------------------
	# -----------------------------------------------------------------------------------------------

	# list like methods (adapted from UserList)

	def __contains__(self, item):  # name in e, id in e, entity in e
		# silly billy
		if isinstance(item, basestring):
			return any([e.code==item for e in self.data])
		elif isinstance(item, int):
			return any([e.id==item for e in self.data])
		elif isinstance(item, Entity):
			return any([e is item for e in self.data])
		raise TypeError('Can only do contains comparisions on code, id or entity object')



	#def __repr__(self): return repr(self.data)
	def __lt__(self, other): return self.data <  self.__cast(other)
	def __le__(self, other): return self.data <= self.__cast(other)
	def __eq__(self, other): return self.data == self.__cast(other)
	def __ne__(self, other): return self.data != self.__cast(other)
	def __gt__(self, other): return self.data >  self.__cast(other)
	def __ge__(self, other): return self.data >= self.__cast(other)
	def __cast(self, other):
		if isinstance(other, self.__class__): return other.data
		else: return other
	def __cmp__(self, other):
		return cmp(self.data, self.__cast(other))
	__hash__ = None # Mutable sequence, so not hashable
	def __len__(self):
		return len(self.data)

	def __setitem__(self, i, item): # hmmm
		self.data[i] = item
	def __delitem__(self, i): del self.data[i]
	def __getslice__(self, i, j):
		i = max(i, 0); j = max(j, 0)
		return self.__class__(self.data[i:j])
	def __setslice__(self, i, j, other):
		i = max(i, 0); j = max(j, 0)
		if isinstance(other, self.__class__):
			self.data[i:j] = other.data
		elif isinstance(other, type(self.data)):
			self.data[i:j] = other
		else:
			self.data[i:j] = list(other)
	def __delslice__(self, i, j):
		i = max(i, 0); j = max(j, 0)
		del self.data[i:j]
	def __add__(self, other):
		if isinstance(other, self.__class__):
			return self.__class__(self.data + other.data)
		elif isinstance(other, type(self.data)):
			return self.__class__(self.data + other)
		else:
			return self.__class__(self.data + list(other))
	def __radd__(self, other):
		if isinstance(other, self.__class__):
			return self.__class__(other.data + self.data)
		elif isinstance(other, type(self.data)):
			return self.__class__(other + self.data)
		else:
			return self.__class__(list(other) + self.data)
	def __iadd__(self, other):
		if isinstance(other, self.__class__):
			self.data += other.data
		elif isinstance(other, type(self.data)):
			self.data += other
		else:
			self.data += list(other)
		return self

	# makes no sense:
##	def __mul__(self, n):
##		return self.__class__(self.data*n)
##	__rmul__ = __mul__
##	def __imul__(self, n):
##		self.data *= n
##		return self

	def append(self, item): self.data.append(item)
	def insert(self, i, item): self.data.insert(i, item)
	def pop(self, i=-1): return self.data.pop(i)
	def remove(self, item): self.data.remove(item)
	def count(self, item): return self.data.count(item)
	def index(self, item, *args): return self.data.index(item, *args)
	def reverse(self): self.data.reverse()
	def sort(self, *args, **kwds): self.data.sort(*args, **kwds)
	def extend(self, other):
		if isinstance(other, self.__class__):
			self.data.extend(other.data)
		else:
			self.data.extend(other)


class Entity(EntityCore):
	__data_class__ = data.Data
	_schema_strict = True

	__logname = 'sg_model.entity_core.Entity'
	__debug = qshot.loggers.register_logger(__logname).debug
	__warn = qshot.loggers.register_logger(__logname).warn

	def __init__(self, data=None, *args, **kwargs):
		#self.__debug('call super')
		EntityCore.__init__(self)
		#def _set_shared(self):
		#self.__debug('set _shared dict')
		self.__dict__.setdefault('_shared', {})
		c = self.__class__
		self._shared.update({
		    'session':c.__session__,
		    'schemas':c.__schemas__
		})

		if self.type=='Seq':
			# temp hack wtf (solan seq)
			self.__class__.type = 'Sequence'
			print "self.__class__.type = 'Sequence'"
		#self.__debug('set self.new, self.schema')
		self.__dict__.update({
		    'new': False, # well, sir, if not id in data
		    'schema': self.__schemas__[self.type],
		})


		#self.__debug('call set_data()')
		self._set_data(data, **kwargs)

		#self.__debug('set ID, _id, _code')
		self.__dict__.update({
		    'ID': {'type': self.type, 'id': self.data.id},
		    '_id': self.data.id,
		    '_code': self.data.get('code', self.data.get('name')) # is there as method for this?
		})

		# Add this entity to the session
		#self.__debug('add entity to session')
		if self.__persistent__:
			self.__session__[self.type][self.data.id] = self

	def __setattr__(self, key, value):
		self.data.setattr(key, value, secret_argument=123)
	setdata = __setattr__

	def __getattr__(self, key):
		return self.data.__getattr__(key)

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		return self.data.__getattr__(key)

	def __setitem__(self, key, value):
		if key in self.__dict__:
			self.__dict__[key] = value
		else:
			return self.data.setattr(key, value, secret_argument=2210)

	def __contains__(self, k):
		if k in vars(self):
			return True
		if k in vars(self.data):
			return True
		return False

##	def __iter__(self):
##		return iter(self.data)
##
##	def items(self):
##		return self.data.items
##
##	def values(self):
##		return self.data.values
##
##	def keys(self):
##		return self.data.keys

	def __repr__(self):
		try:
			if 'code' in self.schema:
				return "%s(code='%s', id=%s)" % (self.type, self._code, self._id)
			else:
				return "%s(id=%s)" % (self.type, self.id)
		except:
			# now what the fuck
			# seqs = pp.get_seqs()
			# repr(seqs)
			# ends up here!
			return str([repr(e) for e in self.data])

	def _set_data(self, data, **kwargs):
		#self.__debug('')
		if isinstance(data, basestring):
			'''If first argument is a string, eg Asset('chair').
			We'll assume user wants to create a new entity of that name.
			Todo: Which entities do *not* have names but may take a single argument as well?
			'''
			if 'code' in self.schema:
				data = {'code': data} # only add code here; rest is added below
				if self.type=='Project':
					# Project has *both* `code` and `name`. Any others?
					data['name'] = data['code']
			else:
				# some etypes, like Task, do not have code. Very annoying
				raise SchemaError('Cannot pass string when creating entity of type '+self.type)
		elif isinstance(data, dict) and kwargs:
			raise ValueError('Cannot pass data as dict *and* keyword arghuments at the same time')

		'''
		User may pass entity data as dict, or as arbitrary arguments.
		The following gives the same result: ::

		  Asset({'code': 'chair', 'asset_type': 'prop'})
		  Asset(code = 'chair', asset_type = 'prop'})
		  Asset('chair', asset_type = 'prop')
		'''
		if data:
			for k,v in kwargs.items():
				data[k] = v
		else:
			data = kwargs

		''' When creating new entities, no id exists yet,
		so use Python object's memory adress'''
		if 'id' not in data:
			data['id'] = id(self)
			self.__dict__['new'] = True
			self.__pending_new__[id(self)] = self

		if not isinstance(data, dict):
			raise TypeError(("'data' argument is of wrong type. "
			                 "Expected dict; got %s" % base.typestr(data)))

		# ----------------------------------------------------------------------
		'''Instance the data class, which holds all Shotgun/database data. We do not set data yet, that is done below by Data.setattr so that we can run validification on it'''
		#self.__debug('instance data class')
		self.__dict__['data'] = self.__data_class__(
		        data = {},
		        type = self.type,
		        schema = self.schema,
		        new = self.new,
		        daddy = self,
		        strict = self._schema_strict
		    )

		if self.new: # move this whole thing to Data.__init__?
			for k, v in data.items():
				# Set each attr on data. If id, bypass validation
				self.data.setattr(k, v, vetted=(k=='id'), secret_argument=238)
		else:
			# data is straight out of shotgun, so no need for validating.
			# TODO: What about other data sources then Shotgun
			self.data._set_data(data)


	def update(self, data):
		#self.__debug('')
		for k, v in data.items():
			self.data.setattr(k, v, secret_argument=644)
		if 'code' in data.keys():
			self.setattr('_code', data['code'])

	#def __hasattr__(self, key):
	#	return key in self.__dict__

	def extract(self, deepcopy=False, pickleable=False):
		data = self.data.extract(deepcopy=deepcopy, pickleable=pickleable)
		if 'takes' in self.__dict__ and self.takes: # SOLAN HACK!
			data['takes'] = [t.extract() for t in self.takes]
		return data
