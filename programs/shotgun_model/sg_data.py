import os
import datetime as dt
import copy

try:
	from qshot.lib.dicts import sdict, odict
except:
	from _dependencies.dicts import sdict, odict

import sg_base as base
from sg_base import ArgumentError, SchemaError


class Data(sdict):
	__pending__ = {}

	'''Shared between all objects. Contains all pending database updates that
	have not been submitted yet.'''

	def __init__(self, data, schema, daddy, type, new=False, strict=True):
		data = data.copy()
		data['_schema'] = schema
		data['_type'] = type
		data['_daddy'] = daddy
		data['_new'] = new
		data['_strict'] = strict
		data['_private'] = data.keys()
		data['_private'].append('_private')
		self.__dict__.update(data)


	def __getattr__(self, key):
		if key in self.__dict__.keys():
			return self.__dict__[key]
		if 'sg_'+key in self.__dict__:
			return self.__dict__['sg_'+key]
		if key=='code':
			return self._get_code()
		if key == 'sg_custom_data':
			return self.custom_data
		if not key in self._schema.keys():
			raise AttributeError(key)
		self._daddy.fetch(key)
		return self.__dict__[key]

	def __setattr__(self, key, value):
		if key=='code':
			self._set_code(value)
		else:
			self.setattr(key, value, secret_argument=3612)

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		else:
			return self.__getattr__(key)

	def __setitem__(self, key, value):
		if key in self.__dict__:
			self.__dict__[key] = value
		else:
			self.setattr(key, value, secret_argument=1352)

	def __repr__(self):
		return unicode(self.extract_data(deepcopy=False))

	def _set_data(self, data):
		self.__dict__.update(data)


	def keys(self, public=True):
		'''Similar to ``dict.keys()``. Returns all *public* dict keys - usually
		database fields that have been fetched, but also any arbitray fields if
		that is allowed.

		To get *all* keys, call with ``public=False``.

		To get all database fields, use ``Data._schema.keys()``'''
		keys = super(Data, self).keys()
		if public:
			return [k for k in keys if k not in self._private]
		return keys


	def setattr(self, key, value, vetted=False, new=False, rollback=False, **kwargs):
		'''Sets the value of a field and adds it to list of pending changes. You
		can undo any changes before committing by calling |rollback|.

		If the value being set is the same as the current value, nothing is done.
		The change is not added to the list of pending changes, and so is not
		included when comitting to Shotgun.

##		Special methods exist for setting a number of fields, such as
##		|Data.set_code| and |Data.set_local_path|. When the user tries to set these
##		by calling this method, the value is passed on to the relevant method
##		for vetting. NO NO NO, properties bitch

		:param key: ``str``
		    The field to set.
		:param value: ``mixed``
		    The value to set.
		:param bool vetted: Bypass any data verification. Internal use only.
		'''

		# We do not allow setting attrs directly on Data objects, so all setter
		# functions pass an extra argument to verify that setattr has been
		# called internally.
		# For example,  ``Shot.description = 'abc'`` will work, whereas
		# ``Shot.data.description = 'abc'`` will fail
		if len(kwargs)>1 or kwargs and 'secret_argument' not in kwargs:
			raise Exception("setattr() got an unexpected keyword argument. '%s'" \
						    % [kw for kw in kwargs if kw!='secret_argument'])
		elif 'secret_argument' not in kwargs:
			raise Exception('field values must be set directly on the entity object')
		__key_x__ = key

		# Normally, attempting to set none-schema attrs on Data will fail.
		# If user sets _schema_strict to False on any Entity class, we won't raise
		# when user adds arbitrary attrs. When submitting to Shotgun, any attrs
		# that don't exist in schema are ignored.
		if not self.schema_has_key(key):
			if self._strict:
				raise SchemaError("'%s' is not a valid key"%key)
			else:
				# arbitrary data, no point doing any further checks below
				self._do_setattr(key, value)
				return

		key = self.key(key,
		               strict=self._strict,
		               sg=self._strict)
		field_schema = self._schema.get(key)

		# read only attrs
		if not vetted and self._strict \
		   and key in ['id', 'updated_at', 'created_at', 'updated_by', 'updated_at']:
			raise SchemaError, "The field '%s' can't be changed." % key # look, ma: Old code! todo: Schema.protected

		if field_schema: # if not strict, we may have entries that don't exist in schema
			if field_schema.data_type=='entity':
				value = self.resolve_entity(value)
			elif field_schema.data_type=='multi_entity':
				# if is none3
				value = [self.resolve_entity(e) for e in value]

		if not vetted and value is not None and key != 'sg_custom_data':
			# misc checking, convert entity to dict, when setting entity and
			# multi_entity fields
			# _type_check does simple auto conversion of number strings to number, and
			# numbers to strings. It raises TypeError in case of, well, type errors
			verified, value = self._type_check(key, value)
			if not verified:
				return False

		# special handling for certain data types
		if self._schema[key]['data_type'] == 'url' and not vetted:
			raise NotImplemented('set_local_path')
			value = self.set_local_path(key, value, verify_only=True)
			if value is False: # it can be None
				# Value already set; do nothing
				return value # huh?

		# if field has already been fetched, check if new value is actually
		# the same. If so, we won't bother. Note that this only happens if the field
		# already has been fetched, user is responsible for doing that.
		if key in vars(self):
			if self._is_same_value(key, vars(self)[key], value):
				return

		if key in ('custom_data', 'sg_custom_data') and isinstance(value, (dict)):
			value = unicode(value) # need setter for this

		# all good, set the value
		self._do_setattr(key, value)


	def _do_setattr(self, key, value):
		'''
		When the user updates data on an entity, it is written to the entity's data
		dict immediately. The change is *not* made in the database, however, until
		the user calls ``commit``. Until that is done, all modified entity keys are
		kept in the ``__pending__`` dict (persistent on all ``ShotgunEntity`` objects).

		``pending`` is keyed by ``(type, id)`` - ie ``('Shot', 678)``. It holds the
		original value and the updated one. If the user makes multiple changes to an
		attribute before committing, the original value remains whatever it was
		before any changes were made. If the user calls |rollback|, the key is
		reverted to the original value.

		When the user commits the data for an entity, the corresponding entry in
		``pending`` is removed, so only outstanding commits are showing.
		NOT TRUE! Everything is committed at the same time.
		'''
		if not self._new:
			ID = (self._type, self.id)
			pending = self._daddy.__pending__ # no no no
			pending.setdefault(ID, {})

			if key in pending[ID] and value == pending[ID][key]['value']:
				# user has *previously* changed the value to something else
				# but is now resetting it to the original value, so just remove
				# the entry from pending
				del(pending[ID][key])

			elif key not in pending[ID]:
				pending[ID][key] = {'value': value}
				# If field has been fetched from Shotgun, store it so that we
				# can roll back to the original value
				if key in vars(self):
					pending[ID][key]['orig_value'] = getattr(self, key) # if schema blah blahblah
				else:
					# todo: rollback ought to check that we *have* the original value
					# what to do if not?
					pass

			else:
				pending[ID][key]['value'] =  value

		self.__dict__[key] = value


	def key(self, key, strict=True, sg=True):
		'''Checks given key against the schema. Automatically converts keys that
		have the ``sg_`` prefix. If ``strict`` (default), raises exception if key does
		not exist in schema.'''
		schema_key = self._schema.key(key, strict=self._strict, sg=sg)
		if schema_key:
			return schema_key
		return key


	def schema_has_key(self, key):
		schema_key = self._schema.key(key, strict=self._strict)
		return schema_key is not None


	def resolve_entity(self, value):
		'''Takes an entity or entity.ID and returns entity.ID'''
		from entity_core_shotgun import ShotgunEntity  # avoid circular import
		if isinstance(value, ShotgunEntity):
			# If value is an ShotgunEntity instance, we'll use the ID attribute.
			# This is a dict of the entity's type and id, which is what
			# Shotgun uses
			return value.ID
		elif isinstance(value, dict):
			if isinstance(value.get('id'), int)\
			   and isinstance(value.get('type'), basestring):
				return value
			else:
				raise TypeError('Incorrect ShotgunEntity dict')
		else:
			# if multi entity and got single
			raise TypeError(str(value))


	def _is_same_value(self, key, current_value, new_value): # todo: entity, dict in general
		#current_value = vars(self)[key]
		column = self._schema[key]

		if current_value == new_value\
		   or (current_value in ([],(),None) and new_value in ([],(),None))\
		   or (current_value in ('',None) and new_value in ('', None)):
			return True

		if column.data_type == 'date_time':
			# hmm, not sure how this one works, with sg timezone and all
			if str(current_value).split('+')[0] == str(new_value):
				return True
			if isinstance(current_value, dt.datetime) \
			   and isinstance(new_value, dt.datetime):
				if current_value.strftime('%Y-%m-%d %H.%M.%S')\
				   == new_value.strftime('%Y-%m-%d %H.%M.%S'):
					return True

		if column.data_type == 'entity':
			if isinstance(current_value, dict):
				if current_value['type']==new_value['type']\
				   and current_value['id']==new_value['id']:
					return True

		if column.data_type == 'multi_entity':
			current_values = sorted([(e['type'],e['id']) for e in current_value])
			new_values = sorted([(e['type'],e['id']) for e in new_value])
			if current_values == new_values:
				return True

		if key.endswith('custom_data') and self.custom_data == new_value:
			return True

		return False

	def rollback(self):
		pending = self._daddy.__pending__.get((self._type, self.id))
		if pending:
			for key, data in pending.items():
				self.setattr(key, data.get('orig_value'),
				             vetted=True, secret_argument=2921)
				del(pending[key])


##	def entity_check(self, key, value):
##		from entity_core_shotgun import ShotgunEntity, EntityList # avoid circular import
##
##		entityies = 'entities'
##		data_type = self._schema[key].data_type
##
##		def error_message(entity):
##			if isinstance(entity, ShotgunEntity) and entity.new:
##				return ('Cannot assign %(type)s to %(self.attr)s on %(self)s; %(self.type)s has not been saved yet'\
##				        % {'type': entity.type,
##				           'self.attr': '%s.%s' % (self._type, key),
##				           'self': repr(self._daddy),
##				           'self.type': self._type})
##
##			return 'Adding entities is crapshitted'
##
##		data_type = self._schema[key].data_type
##
##		if self._new:
##			raise Exception(('Cannot assign entities to %(self)s; it has not been saved yet'\
##				        % {'type': self._type,
##				           #'self.ID': '%s.%s' % (self._type, key),
##				           'self': repr(self._daddy),
##				           'self.type': self._type}))
##		raise Exception("No, can't do. Sorry")
##
####		elif data_type == 'entity':
####			if value.new:
####			raise Exception(error_message(value))
####
####		elif isinstance(value, (EntityList, list)) and value.new:
####			for ent in value:
####				error_message(value)
####
####		else:
####			if data_type == 'entity':
####				self.__dict__[k] = v
####		raise Exception('a')
##	1

#def _handle_typecheck_errors()


	def _type_check(self, key, value, errors='strict'):
		correct = False
		message = "Field '"+key+"' requires %s; got %s"

		if not self._strict and not self.schema_has_key(key):
			# key doesnt exist in schema; accept any data type since strict is off
			return True, value

		data_type = self._schema[key]['data_type']

		# text
		if data_type=='text' and not isinstance(value, basestring):
			# If number and we expect a str, just convert to string. Don't be anal
			if isinstance(value, (int, float, long)):
				value = str(value)
				correct=True
			else:
				message = message % ('string', data_type)

		#number
		elif data_type=='number' and not isinstance(value, (int, float, long)):
			# Same thing, other way around
			if isinstance(value, basestring)\
		       and all([(x.isdigit() or x=='.') for x in value]):
				# Just convert number strings to proper numbers
				value = '.' in value and float(value) or int (value)
				#value = float(value) if '.' in value
				correct=True
			else:
				message = message % ('int/float', value)

		#list
		elif data_type in ('list', 'status_list'):
			valid_values = self._schema[key]['valid_values']
			valid_values.extend(['', None]) # todo: test this setting ''/none
			if value in valid_values:
				correct=True
			else:
				message = ("Field '"+key+"' can only have values %s; got '%s'" \
				           % (str(valid_values), value))

		# entity
		elif data_type == 'entity' and isinstance(value, dict):
			# TODO: Make sure that ID is always correct
			#value = value.ID
			correct = True

		elif data_type == 'multi_entity':
			if not isinstance(value, list) and value is not None:
				# If user has passed single entity, we *could* set value as list
				# with that entity as only member. But keep things clean for now
				raise TypeError('multi_entity fields require lists; got %s' % str(type(value)))

			if all([isinstance(e, dict) for e in value]):
				correct = True

		elif data_type=='url' and not isinstance(value, (dict, sdict, basestring)):
			message = message % ('dict or string', data_type(value))

		else:
			correct = True # happy happy

		if not correct and value is not None:
			if errors=='strict':
				raise TypeError(message)
			elif errors=='warn':
				print message
			return False

		return True, value

	"""
	def set_local_path(self, field, value, name=None, verify_only=False):
		'''
		Builds the dict for a file path entry, using Shotgun's LocalFileStorage syntax.

		``name`` is the Shotgun display name. Uses ``os.path.basename`` if None
		(default).::

		  version.data.set_local_path(
		                        'movie_link',
		                        '/Users/kp/Movies/testing/test_movie_002.mov',
								'Better Movie')

		  Result: {'uploaded_movie': {
		                    'local_path': '/Users/kp/Movies/testing/test_movie_002.mov',
				            'name': 'Better Movie'}

		Note that this only verifies that the data is correctly formatted and not
		set already. If the file doesn't exist on disk, the value is still set.
		This will result in an error when submitting to Shotgun.

		* TODO: Check against LocalStorage settings
		* TODO: Check if a LocalStorage with this path exists already, maybe use
				that if so, so we don't get multiple LocalStorage entries
		* TODO: Some way of cleaning out orphan LocalStorage entries; ie if it
		        WAS connected to a ShotgunEntity but no longer is, kill it
		* TODO: fix upper/lowercase issues (???)
		'''
		if value in (None, ''):
			return None

		# Value may be passed as string or dict. Cast to strings and delete value;
		# we'll cast back to dict soon enough.
		if isinstance(value, basestring):
			local_path = unicode(value)
			name = name or os.path.basename(local_path)
		else:
			local_path = unicode(value['local_path'])
			if name and value.get('name'):
				raise ValueError("Cannot pass name in 'value' dict and as 'name' argument at the same time.")
			name = unicode(value.get('name', os.path.basename(local_path)))
		del(value)

		if os.name=='nt' and local_path[0].isalpha():
			# Windows drive letters ALWAYS upper case (make sure you use the same
			# when defining local storage in Shotgun preferences). Todo: Maybe allow both
			# neg neg neg
			#local_path = local_path[0].upper() + local_path[1:]
			local_path = local_path.capitalize().replace('/','\\')

		if field in self.__dict__:
			current_value = self[field]
			if current_value and local_path == self[field]['local_path']\
			   and name == self[field]['name']:
				# Do nothing if passed value/name maches what's in db already
				# Normally this is is checked by __getattr__, but since we're dealing
				# with a dict here, we'll do it here
				return False

		value = {'local_path': local_path, 'name': name}
		if not verify_only:
			return self.set_value(field, value, vetted=True)
		return value
	"""


	@property
	def custom_data(self):
		if not 'sg_custom_data' in self._schema:
			return {}
		if not 'sg_custom_data' in self.__dict__:
			self._daddy.fetch('sg_custom_data')
		data = self.__dict__['sg_custom_data']
		if not data:
			return {}
		return eval(data)


	def _get_code(self):
		if hasattr(self, 'code'):
			return self.code

		elif hasattr(self, 'name'):
			return self.name

		elif self.type=='HumanUser':
			return self.login

		elif self.type=='ApiUser':
			if self.lastname:
				return self.firstname+'_'+self.lastname
			else:
				return self.firstname

		elif hasattr(self, 'name'):
			return self.name

		else:
			return self.id

	def _set_code(self, value, key='code'):
		'''Sets item's code/name. This value has to be unique on a per project
		basis. Raises ``UniqueFieldError`` if not.
		'''
		return self.setattr('code', value, secret_argument=292)

		daddy = self.__parent__
		if key not in daddy.schema():
			raise SchemaError(key)

		# Assert that no pending new entities of current type have same code
		for (typ, ID), pending in self._pending_new.items():
			if typ == daddy.type and value == pending['entity'].data['code']:
				# found a pending entity with the same code as we're setting
				# This is either the *same* entity, or we have a name clash
				if not pending['entity'] is daddy:
					# entities = [pend['entity'] for pend in daddy.main._pending_new.values()]
					# entities_ID = [pend['entity'].ID for pend in daddy.main._pending_new.values()]
					print id(pending['entity']), id(daddy)
					raise UniqueFieldError(("A new %s with the code '%s' has been created "+\
						                    "but not committed.") % (typ, value))

		# Get all existing codes from database, to ensure that no existing
		# entity has this code. This'll have to be extracted to a separate
		# method in a more proper place at some point
		if '_codes' not in daddy.main:
			daddy.main.setattr('_codes', {})
		if self.type not in daddy.main._codes: # todo: get codes from main.objects?
			codes = daddy._db_find(self.type, fields=['code'], omitted=True)
			codes = daddy.main._codes[self.type] = [e['code'] for e in  codes]
		else:
			codes = daddy.main._codes[self.type] = [e['code'] for e in codes]

		if value in codes:
			# Yeah, okay. If we've CHANGED the entity's code and are rolling back,
			# this will produce an error, becaus it looks as if we're trying to
			# make a new entity with an existing name, while we are just trying to
			# reset the name to the original one
			pending = self.__parent__.main._pending
			if (self.type, self.id) in pending\
			   and pending[(self.type, self.id)].get('code', {}).get('orig_value') == value:
					pass # good to go
			else:
				raise UniqueFieldError("A %s with the code '%s' already exists." % (self.type, value))

		self.set_value('code', value, strict=True, vetted=True)

	def extract(self, deepcopy=True, pickleable=False):#, skip_linkfields=False):
		'''Extracts the attributes in the Data object that are actual database
		fields, not just behind the scenes stuff (ie is defined in Schema)'''
		#self.__dict__['KUKER'] = []
		def make_pickleable(x):
			'''Converts any non standard data types to string, and strips tzinfo
			from datetime objects.'''
			if isinstance(x, (basestring, int, float, bool)) or x is None:
				return x
			elif isinstance(x, (list, tuple)):
				if isinstance(x, tuple):
					x = list(x)
				for i, y in enumerate(x):
					x[i] = make_pickleable(y)
			elif isinstance(x, (dict, sdict, odict)):
				for k, v in x.items():
					x[k] = make_pickleable(v)
			elif isinstance(x, dt.datetime):
				x = x.replace(tzinfo=None)
			else:
				#self.KUKER.append(x)
				x = str(x)
			return x

		data = {}
		for k, v in self.items():
			if k[0] != '_':
				#if skip_linkfields and self._schema[k].is_entity():
				#	continue
				if pickleable:
					data[k] = make_pickleable(v)
				else:
					data[k] = v

		if self._new:
			del(data['id'])

		if deepcopy:
			data = copy.deepcopy(data)

		return data
	extract_data = extract # fails renaming func