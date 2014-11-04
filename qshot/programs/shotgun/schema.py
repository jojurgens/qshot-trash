import os, time
import pprint
from qshot import Path
from qshot.lib.dicts import sdict
from qshot.programs.shotgun.api import Shotgun

_cachedir = Path(__file__).parent / 'cache/'
_cachefile = _cachedir + 'schema.py'
_relation_operators = None


ignore = {
    'all': [
        'addressings_cc',
        'thumbnail',
        'filmstrip_image',
        'addressings_cc',# whta the hell is this good for anyway
        'image',
        'task_template',
        'type',
        'open_notes',

        'image'
        ],
    'Project': [
        'color',
        'current_user_favorite',
        'last_accessed_by_current_user',
        'layout_project',
        'sg_batch_last_run',
        'sg_batch_last_run_by',
        'sg_event_triggers_last_sync',
        'sg_last_event_id',
        'sg_query_length_frames',
        ],
    'Asset':[
        'assets',#
        'elements',#
        'blendshapes',
        'shoot_days',
        'mocap_takes',
        'parents',
        'sg_category',
        'sg_folder',
        'sg_pelle1',
        'sg_shot_count',
        'elements'#
        ],
    'Sequence': [
        'cuts',
        'sg_folder',
        'sg_previewfile',
        'sg_previewfiles',
        'sg_previews',
        'sg_folder', 'sg_previewfile', 'sg_previewfiles', 'sg_previews',
        'sg_query_length',
        ],
    'Shot': [
        'cut_in', 'cut_out', 'cut_duration', 'head_in', 'tail_out', 'tail_duration',
        'cut_sg_shot_cuts',
        'mocap_take_ranges',
        'parent_shots',
        'dialogue_eng',
        'dialogue_nor',
        'elements',
        'directory',
        'launches',
        'sg_end_frame',
        'sg_slate',
        ],
    'HumanUser': [
        'sg_coffee', 'email_all_deliveries', 'email_all_notes', 'email_all_tasks',
        'email_all_tickets', 'email_all_versions', 'email_deliveries', 'email_notes',
        'email_tasks', 'email_tickets', 'email_version_link_cc', 'email_versions',
        'file_access', 'locked_until', 'password_change_next_login', 'password_strength'],

    'Task': [
        # Task dependency stuff
        'dependency_violation',
        'downstream_tasks',
        'upstream_tasks',

        # gantt stuff
        'pinned',
        'color',

        # custom fields
        'sg_weight',

        'addressings_cc',
        'inventory_date',
        'milestone',
        'notes',
        'open_notes_count',
        'sg_description',
        'sg_high_priority',
        'sg_shots',
        'task_template',
        'template_task',
        'tag_list',

        #scheduling
        'duration',
        'time_logs_sum',
        'time_percent_of_est',
        'time_vs_est',
        'est_in_mins',

        'sg_test_file',
        'sg_testfolder',
        'sibling_tasks'
    ],
    'Version': [
        'sg_sequence_link', # aj aj aj
        'sg_task', # aj aj aj
        'sg_version_entity_status', # aj aj aj


        'sg_department',
        'sg_directory', 'sg_file', 'sg_folder',
        'sg_frames_aspect_ration',
        'sg_frames_have_slate',
        'sg_movie_aspect_ratio',
        'sg_movie_has_slate',
        'sg_uploaded_movie', 'sg_uploaded_movie_frame_rate',
        'sg_uploaded_movie_mp4', 'sg_uploaded_movie_webm',
        'sg_uploaded_movie_transcoding_status'
        ],

    'Slate': [
        #'sg_sequence', # aj aja aj


        'sg_shoot_day',
        'sg_clapper',
        'sg_scene',
        'sg_height',
        'sg_height_end',
        'sg_blender',
        'sg_sql_id',
        'sg_distance_to_cg',
        'sg_angle_mid',
        'sg_distance_to_cg_mid',
        'sg_field_of_view',
        'sg_data',
        'sg_hdri',
        'sg_shoot',
        'sg_angle_start',
        'sg_audio',
        'sg_height_mid',
        'sg_angle_end'
    ]
}

class SchemaError(Exception):
	pass

class Schema(sdict):
	__shared_state__ = {}

	def __init__(self, data):
		if not self.__shared_state__:
			schema = {}
			for typ, entity in data.items():#cache.schema.SCHEMA.items():
				schema[typ] = EntitySchema(typ)
				schema[typ].entity_type = typ
				for attr, data in entity.items():
##					# Restore entries with default values. These are ommitted from cache
##					# to reduce file size
##					for key, default in (('default_value', None), ('editable', True),
##					                     ('mandatory', False), ('valid_types', None)):
##						if key not in data:
##							data[key] = default

					#setattr(schema[typ], attr, Column(data, typ))
					schema[typ][attr] = Column(data, typ)

			sdict.__init__(self, schema)
			self.__shared_state__ = self.__dict__
		else:
			self.__dict__ = self.__shared_state__

##	def is_entity(self):
##		'''True if field is an Entity link.'''
##		return self.data_type in ('entity', 'multi_entity')

	def have_key(self, key):
		'''Return list of schemas that have given key.'''
		return [typ for typ in self.keys() if key in self[typ]]

	def have_notes(self):
		return self.Note.note_links.valid_types

	def have_tags(self):
		return self.have_key('tag_list')

	def have_tasks(self):
		return self.Task.entity.valid_types

	def have_versions(self):
		return self.Version.entity.valid_types


class ShotgunSchema(Schema):
	def __init__(self, cache=True, strict=True):
		data = get_schema(cache)
		data['Tag'] = {
		    'code': {"data_type": 'text',"entity_type": 'Tag',"mandatory": True,"name": 'Code'},
		    'created_at': {"data_type": 'date_time',"editable": False,"entity_type": 'Tag',"name": 'Date Created'},
		    'id': {"data_type": 'number',"editable": False,"entity_type": 'Tag',"name": 'Id'},
		    'created_by': {"data_type": 'entity',"entity_type": 'Tag',"name": 'User',"valid_types": ['HumanUser', 'ApiUser']}
		}
		Schema.__init__(self, data)

class EntitySchema(sdict):

	def __init__(self, entity_type, data=None):
		if data:
			sdict.__init__(self, data)
		self.entity_type = entity_type


	def __getitem__(self, key):
		if key in vars(self):
			return vars(self)[key]
		raise AttributeError(key)


	def main(self):
		fields = dict([(k, self[k]) for k in self.keys(all=False)])
		return self.__class__(self.entity_type, fields)


	def keys(self, all=True):
		keys = [k for k in sorted(self.__dict__.keys()) if k != 'entity_type']
		if self.entity_type in ('Shot', 'Element'):
			keys = [k for k in keys \
			        if k not in ('cut_in', 'cut_out', 'cut_duration', 'head_in',
			                     'tail_in', 'tail_out', 'tail_duration')\
			        and not k.startswith('smart_')]
		if not all:
			keys = [k for k in keys if not k.endswith('_count')]
			keys = [k for k in keys \
		            if not (k in ignore['all']
		                    or k in ignore.get(self.entity_type, {}))]
		return keys


	def key(self, key, strict=False, very_strict=False, sg=True):
		'''Checks given key against the schema. Automatically converts keys that
		have the ``sg_`` prefix. If ``strict`` (default), raises exception if key does
		not exist in schema.'''
		if self.entity_type=='Project'\
		   and key in ('project_type', 'sg_project_type'):
			# A couple of standard fields are named differently on certain entities.
			raise SchemaError(key + ' is not a field on Project. Use sg_type')

		typical_errors = {
		    'status': 'status_list',
		    'name': 'code',
		    'first_name': 'firstname',
		    'last_name': 'lastname'
		}

		if key not in vars(self) and 'sg_'+key not in vars(self)\
		   and key.replace('sg_','') in typical_errors:
			raise SchemaError("'%s' is not a valid key. Use '%s'"\
			                  % (key, typical_errors[key.replace('sg_','')]))

		if sg and self.entity_type=='Shot'\
		   and key in ('cut_in', 'cut_out', 'cut_duration', 'head_in', 'tail_out'):
			# Shot has several fields that are identically named except for sg_
			# cut_in, cut_out, cut_duration, head_in, tail_out
			# The ones without sg are not visible in Shotgun and probably some
			# old deprecated trash the Shotgun people have forgotten about
			if very_strict:
				raise SchemaError("Key '%s' is not allowed. Use 'sg_%s'" % (key, key))
			return 'sg_' + key

##MAPPING = {
##    'status': 'status_list'
##}

##		# Not sure about this - should we allow replacing certain wrong
##		# keys with the correct ones
##		# This should be limited to fairly obvious cases where it's easy
##		# to forget the exact name of the key - eg status>status_list
##		# todo: allow mapping option
##		if key in MAPPING and self.schema_has_key(MAPPING[key]):
##			print "WARNING: '%s' is not a valid key. Using '%s'"\
##		           % (key, MAPPING[key])
##			key = MAPPING[key]


		if key in vars(self):
			return key
		elif 'sg_'+key in self:
			if very_strict:
				raise SchemaError("Key '%s' is not allowed. Use 'sg_%s'" % (key, key))
			return 'sg_'+key
		elif strict:
			raise SchemaError(key)
		return None

class Column(sdict):
	def __init__(self, data, entity_type):
		super(Column, self).__init__(data)
		self.entity_type = entity_type
		if isinstance(self.data_type, dict):
			# shotgun only
			self.operators = _relation_operators.get(self.data_type['value'])
##	def is_multi_link(self):
##		'''True if multi_entity - ie field can have links to several entities
##		of the same type; for example Sequence > Shots.
##		'''
##		return self.data_type == 'multi_entity'

	def is_entity(self):
		'''True if this field can be linked to entities (single or multiple)'''
		return self.data_type in ('entity', 'multi_entity')

	#def operators(self):
	#	return _relation_operators[self.entity_type]

##	def is_moo(self):
##		'''True if this field can be linked to entities (single or multiple)'''
##		return self.data_type in ('entity', 'multi_entity') \
##		       and len(self.valid_types)>1
##	def is_one_to_many(self):
##	def is_many_to_many(self):
##	def is_many_to_one(self):
##  shit heads linking to this one


def relation_operators():
	'''Returns dict of 'relation' comparison operators grouped by data type.

	https://github.com/shotgunsoftware/python-api/wiki/Reference%3A-Filter-Syntax
	::
	   Operator                    Arguments
	   --------                    ---------
	   'is'                        [field_value] | None
	   'is_not'                    [field_value] | None
	   'less_than'                 [field_value] | None
	   'greater_than'              [field_value] | None
	   'contains'                  [field_value] | None
	   'not_contains'              [field_value] | None
	   'starts_with'               [string]
	   'ends_with'                 [string]
	   'between'                   [[field_value] | None, [field_value] | None]
	   'not_between'               [[field_value] | None, [field_value] | None]
	   'in_last'                   [[int], 'HOUR' | 'DAY' | 'WEEK' | 'MONTH' | 'YEAR']
	                                      # note that brackets are not literal (eg. ['start_date', 'in_last', 1, 'DAY'])
	   'in_next'                   [[int], 'HOUR' | 'DAY' | 'WEEK' | 'MONTH' | 'YEAR']
	                                      # note that brackets are not literal (eg. ['start_date', 'in_next', 1, 'DAY'])
	   'in'                        [[field_value] | None, ...] # Array of field values
	   'type_is'                   [string] | None             # Shotgun entity type
	   'type_is_not'               [string] | None             # Shotgun entity type
	   'in_calendar_day'           [int]                       # Offset (e.g. 0 = today, 1 = tomorrow,
	                                                           # -1 = yesterday)
	   'in_calendar_week'          [int]                       # Offset (e.g. 0 = this week, 1 = next week,
	                                                           # -1 = last week)
	   'in_calendar_month'         [int]                       # Offset (e.g. 0 = this month, 1 = next month,
	                                                           # -1 = last month)
	   'name_contains'             [string]
	   'name_not_contains'         [string]
	   'name_starts_with'          [string]
	   'name_ends_with'            [string]
	'''

	relations = {
		'addressing':        """is
		                        is_not
		                        contains
		                        not_contains
		                        in
		                        type_is
		                        type_is_not
		                        name_contains
		                        name_not_contains
		                        name_starts_with
		                        name_ends_with""",

		'checkbox':          """is
		                        is_not""",

		'currency':          """is
		                        is_not
		                        less_than
		                        greater_than
		                        between
		                        not_between
		                        in""",

		'date':              """is
		                        is_not
		                        less_than
		                        greater_than
		                        between
		                        not_between
		                        in_last
		                        in_next
		                        in
		                        in_calendar_day
		                        in_calendar_week
		                        in_calendar_month""",

		'date_time':         """is
		                        is_not
		                        less_than
		                        greater_than
		                        between
		                        not_between
		                        in_last
		                        in_next
		                        in
		                        in_calendar_day
		                        in_calendar_week
		                        in_calendar_month""",

		'duration':          """is
		                        is_not
		                        less_than
		                        greater_than
		                        between
		                        not_between
		                        in""",

		'entity':            """is
		                        is_not
		                        in
		                        type_is
		                        type_is_not
		                        name_contains
		                        name_not_contains
		                        name_starts_with
		                        name_ends_with""",


		'float':            """is
		                        is_not
		                        less_than
		                        greater_than
		                        between
		                        not_between
		                        in""",

		#image - Filtering by this data type not supported


		'list':              """is
		                        is_not""",

		# Note:  when used on multi_entity, 'is' functions as
		# you would expect 'contains' to function
		'multi_entity':      """is
		                        is_not
		                        in
		                        type_is
		                        type_is_not
		                        name_contains
		                        name_not_contains
		                        name_starts_with
		                        name_ends_with""",


		'number':            """is
		                        is_not
		                        less_than
		                        greater_than
		                        between
		                        not_between
		                        in""",

		#password - Filtering by this data type field not supported

		'percent':            """is
		                        is_not
		                        less_than
		                        greater_than
		                        between
		                        not_between
		                        in""",

		#serializable                ** Filtering by this data type field not supported

		'status_list':       """is
		                        is_not""",

		# summary - Filtering by this data type field not supported

		# system_task_type - deprecated in favor of Pipeline Steps which are treated as entity fields

		# Note:  when 'is' is used on tag_list, this functions as
		# you would expect 'contains' to function
		'tag_list':          """is
		                        is_not
		                        in
		                        name_contains
		                        name_not_contains
		                        name_starts_with
		                        name_ends_with""",


		'text':              """is
		                        is_not
		                        contains
		                        not_contains
		                        starts_with
		                        ends_with""",


		'timecode':          """is
		                        is_not
		                        less_than
		                        greater_than
		                        between
		                        not_between
		                        in"""

		# url  (*) Filtering by this data type field is not supported
	}
	for k, v in relations.items():
		relations[k] = [x.strip() for x in v.split('\n')]
	del(k, v, x)
	return relations

_relation_operators = relation_operators()

# ------------------------------------------------------------------------------

def get_schema(cache=True):
	cachefile = Path(_cachedir, 'schema_shotgun.pcl')
	if not cache or not cachefile.exists():
		# write the complete Shotgun schema to a pickle file
		sg_schema = Shotgun().schema_read()
		cachefile.write(sg_schema, pickle=True)

		# write the essential data to a Python file.
		# This is the one that is used as cache
		schema_reduced = schema_reduce(sg_schema)
		_cachefile.write('SCHEMA = %s' % pprint.pformat(schema_reduced))

		connections = {}
		for typ, entity in sg_schema.items():
			if typ.endswith('Connection'):
				connections[typ] = entity
		conn = Path(_cachedir, 'schema_shotgun_connections.py')
		conn.write('CONNECTIONS = %s' % pprint.pformat(connections))

	# import cache/schema.py and return contents
	#import cache.schema
	try:
		return cachefile.read(pickle=True)
	except:
		return get_schema(cache=False) # psiibility for infinite loop here

def schema_reduce(sg_schema):
	'''Strips a Shotgun schema down to only the essential data'''
	sg_schema.pop('_id', None) # MongoDb
	schema = {}
	for typ, entity in sg_schema.items():
		if typ.endswith('Connection'):
			continue
		schema[typ] = {}
		for attr, data in entity.items():
			if attr.startswith('step_'):
				continue

			schema[typ][attr] = {}

	##		if data['entity_type']['value'] != typ:
	##				print typ, attr, data['entity_type']['value']
	##		if data['description']['value']:
	##				print typ, attr, data['description']['value']


			#del(data['entity_type'], data['description'])

			for k, v in data.items():

				if k == 'entity_type':
					#print typ, attr, v['value']
					if typ != v['value']:
						raise ValueError('This wasnt supposed to happen')
					continue

				if k=='description':
					continue
				if k=='properties':
						#if vv['value'] != 'none':
						#	print typ, attr, vv['value']
					for kk, vv in data['properties'].items():
						if kk != 'summary_default':
							schema[typ][attr][kk] = vv['value']
				else:
					schema[typ][attr][k] = v['value']

			# Remove entries with default values, to reduce size of cache file
			# These are added back in when Schema in instanced
			data = schema[typ][attr]
			for key, default in (('default_value', None), ('editable', True),
	                             ('mandatory', False), ('valid_types', None)):
				if key in data and data[key] == default:
					del(data[key])

	return schema

##if __name__=='__main__':
##	skjema = ShotgunSchema()
##	Project = skjema.Project.main()
##	Asset = skjema.Asset.main()
##	Sequence = skjema.Sequence.main()
##	Shot = skjema.Shot.main()
##	Task = skjema.Task.main()
##	Version = skjema.Version.main()



if __name__=='__main__':
	schema = ShotgunSchema()
	tm = time.time()
	schema_data = get_schema(cache=False)
	print 'import py', round(time.time()-tm)