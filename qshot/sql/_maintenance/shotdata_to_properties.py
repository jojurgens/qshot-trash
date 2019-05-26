
SCHEMA = {
    'sm_anim': {'column_info': {'name': 'Animation Comments'},
                'default': u'',
                'length': 1000,
                'name': 'sm_anim',
                'type': 'Unicode'},
    'sm_camera': {'column_info': {'name': 'Camera Comments'},
                  'default': u'',
                  'length': 260,
                  'name': 'sm_camera',
                  'type': 'Unicode'},
    'sm_custom_light': {'column_info': {'name': 'Custom Light'},
                        'default': u'',
                        'length': 128,
                        'name': 'sm_custom_light',
                        'type': 'Unicode'},
    'sm_mattepaint': {'column_info': {'name': 'Mattepaint'},
                      'default': u'',
                      'length': 256,
                      'name': 'sm_mattepaint',
                      'type': 'Unicode'},
    'sm_moco': {'column_info': {'name': 'Moco'},
                'default': u'',
                'length': 200,
                'name': 'sm_moco',
                'type': 'Unicode'},
    'sm_notes': {'column_info': {'name': 'Breakdown Comments'},
                 'default': u'',
                 'length': 800,
                 'name': 'sm_notes',
                 'type': 'Unicode'},
    'sm_passes': {'column_info': {'name': 'Layers to shoot'},
                  'default': u'',
                  'length': 400,
                  'name': 'sm_passes',
                  'type': 'Unicode'},
    'sm_prop_anim': {'column_info': {'name': 'Prop Comments'},
                     'default': u'',
                     'length': 256,
                     'name': 'sm_prop_anim',
                     'type': 'Unicode'},
    'sm_prop_special': {'column_info': {'name': 'Special Props'},
                     'default': u'',
                     'length': 256,
                     'name': 'sm_prop_special',
                     'type': 'Unicode'},
    'sm_rig': {'column_info': {'name': 'Rig Comments'},
               'default': u'',
               'length': 1111,
               'name': 'sm_rig',
               'type': 'Unicode'},
    'sm_set': {'column_info': {'name': 'Set Comments'},
               'default': u'',
               'length': 512,
               'name': 'sm_set',
               'type': 'Unicode'},
    'sm_shoot_comment': {'column_info': {'name': 'Shoot Comments'},
                         'default': u'',
                         'length': 32,
                         'name': 'sm_shoot_comment',
                         'type': 'Unicode'},
    'sm_vfx': {'column_info': {'name': 'Vfx Comments'},
               'default': u'',
               'length': 1000,
               'name': 'sm_vfx',
               'type': 'Unicode'},


    'vfx_5k': {'default': False, 'name': 'vfx_5k', 'type': 'Boolean'},
    'vfx_backdrop': {'default': False,
                     'name': 'vfx_backdrop',
                     'type': 'Boolean'},
    'vfx_cg': {'default': False, 'name': 'vfx_cg', 'type': 'Boolean'},
    'vfx_chromakey': {'default': False,
                      'name': 'vfx_chromakey',
                      'type': 'Boolean'},
    'vfx_comp': {'default': False,
                 'name': 'vfx_comp',
                 'type': 'Boolean'},
    'vfx_deflicker': {'default': False,
                      'name': 'vfx_deflicker',
                      'type': 'Boolean'},
    'vfx_mattepainting': {'default': False,
                          'name': 'vfx_mattepainting',
                          'type': 'Boolean'},
    'vfx_prep': {'default': False,
                 'name': 'vfx_prep',
                 'type': 'Boolean'},
    'vfx_rigremoval': {'default': False,
                       'name': 'vfx_rigremoval',
                       'type': 'Boolean'},
    'vfx_roto': {'default': False,
                 'name': 'vfx_roto',
                 'type': 'Boolean'},
    'vfx_setextension': {'default': False,
                         'name': 'vfx_setextension',
                         'type': 'Boolean'},
    'vfx_tracking': {'default': False,
                     'name': 'vfx_tracking',
                     'type': 'Boolean'},

    'xsheet_audio_offset': {'name': 'xsheet_audio_offset',
                            'type': 'Integer'},
    'xsheet_created': {'name': 'xsheet_created', 'type': 'Date'},
##    }
##
##SCHEMA = {
####
####    #'comments':   {'name': 'comments', 'type': 'Unicode'}, NOTE!
####    #'screenplay': {'name': 'screenplay', 'type': 'Unicode'},NOTE!
##   #'shoot_week': {'name': 'shoot_week', 'type': 'Integer'}, used for Reel on Elias
##
##    }
##
##SCHEMA.update({
    'path_root':  {'name': 'path_root', 'type': 'Unicode'},
    'published':  {'name': 'published', 'type': 'Date'},
    'shortname': {'name': 'shortname', 'type': 'Unicode'},
    '_color': {'name': '_color', 'type': 'Unicode', 'column_info': {'name': 'Shot Display Color'}},
    'old_name': {'name': 'old_name', 'type': 'Unicode'},
    'comp_week': {'name': 'comp_week', 'type': 'Integer'},
    'lut': {'name': 'lut', 'type': 'Unicode'},
    'splitscreen': {'name': 'splitscreen', 'type': 'Unicode'},
    'sm_cheese': {'name': 'sm_cheese', 'type': 'Unicode'},
    'sm_puppet': {'name': 'sm_puppet', 'type': 'Unicode', 'column_info': {'name': 'Puppets'}},
    'sched_anim':  {'name': 'sched_anim', 'type': 'Unicode', 'column_info': {'name': 'Schedule Anim'}},
    'sched_date':  {'name': 'sched_date', 'type': 'Date', 'column_info': {'name': 'Schedule Date'}},
    'sched_unit':  {'name': 'sched_unit', 'type': 'Integer', 'column_info': {'name': 'Schedule Unit'}},
    'shoot_started':  {'name': 'shoot_started', 'type': 'Date'},
    'shoot_finished':  {'name': 'shoot_finished', 'type': 'Date'},
    'sm_anm_cuts':  {'name': 'sm_anm_cuts', 'type': 'Unicode', 'column_info': {'name': 'Anim Cuts'}},
    'sm_anm_source':  {'name': 'sm_anm_source', 'type': 'Unicode', 'column_info': {'name': 'Anim Source'}},
    'sm_breakdown_status':  {'name': 'sm_breakdown_status', 'type': 'Unicode'},
    'sm_puppet_count':  {'name': 'sm_puppet_count', 'type': 'Integer'},
####}
####
####SCHEMA = {
##    'path_root':  {'name': 'path_root', 'type': 'Unicode'},
##    'sm_match': {'name': 'sm_match', 'type': 'Unicode', 'column_info': {'name': 'Anim Source'}},
    }


#CREATE = [
#    {'default': False, 'code': 'vfx_5k', 'name': '5k', 'type': 'Boolean', 'project_id': }

import qshot
from  qshot.api import execute
import qshot.sql.events
from qshot.sql.model import Project, CustomColumn, ColumnSchema, Shot, and_
qshot.sql.events.NO_EVENTS2 = True

def property_schema(project, link_type, code, name, datatype,
                    description='', tags=None, create_missing=True, commit=True):
	ARGS = locals().copy();
	del ARGS['create_missing'], ARGS['commit'], ARGS['tags']
	ARGS['tagstr'] = (qshot.constants.TAG_SEPARATOR.join(tags)
	                  if isinstance(tags, (list, tuple)) else tags)

	records = ColumnSchema.find(ColumnSchema.link_type == link_type,
	                            ColumnSchema.project_id == project.id,
	                            ColumnSchema.code == code,
	                            precommit=False)

	if not records:
		if not create_missing:
			raise qshot.exc.NothingFoundError('CustomColumn %s not found')
		else:
			propschema = ColumnSchema(**ARGS)
			#if commit:
			propschema.add_to_session(commit=True)
	elif len(records) > 1:
		raise qshot.exc.FindOneError('Found more than one ColumnSchema matching filters')
	else:
		propschema = records[0]
	return propschema

def create_properties(project, column_schema, schema_only=False, commit=False):
	datatypes = {'Boolean': 'bool', 'Unicode': 'str', 'Date': 'date', 'Integer': 'int'}
	datatype = datatypes[column_schema['type']]
	propschemas = {}

	records = []
	#for vprop in vfx_properties:
	code = column_schema['name']
	name = column_schema.get('column_info',{}).get('name')
	if not name:
		name = ' '.join(map(str.capitalize, code.split('_')))

	querystr = ('SELECT id, {0} FROM Shot WHERE %s AND project_id={1}'
	            .format(code, project['id']))
	if datatype == 'str':
		querystr  = querystr % ("{0} IS NOT NULL AND {0}!=''".format(code))
	elif datatype == 'bool':
		querystr = querystr % "{0} IS NOT NULL AND {0}!=0".format(code)
	else:
		querystr = querystr  % "{0} IS NOT NULL".format(code)
	entities = execute(querystr)

	if not entities:
		print '%s: Found NO shots - skipping' % code
		return
	print '%s: Found %i shots' % (code, len(entities))
	#entities = Shot.find(Shot.id.in_([x['id'] for x in entities]), precommit=False)

	schema = property_schema(project, 'Shot', '%s/%s' % (project.code, code), name,
                             datatype = datatype,
                             #tags = 'stopmotion',
                             commit = commit)

	for e in entities:
		prop = CustomColumn(schema, e[colname], shot=e['id'], project=project)
		records.append(prop)
	if commit:
		[rec.add_to_session() for rec in records]
		CustomColumn.commit()
	return schema, records

def find_projects_with_column(column):
	from qshot.api.db import execute
	querystr = 'SELECT projectname, project_id, COUNT(id) FROM Shot WHERE %s GROUP BY project_id'
	shitquery = "SELECT projectname, id, code, {0} FROM Shot WHERE %s AND projectname=''".format(column['name'])
	if column['type'] == 'Unicode':
		querystr  = querystr  % ("{0} IS NOT NULL AND {0}!=''".format(column['name']))
		shitquery = shitquery % ("{0} IS NOT NULL AND {0}!=''".format(column['name']))
	elif column['type'] == 'Boolean':
		querystr = querystr   % ("{0} IS NOT NULL AND {0}!=0".format(column['name']))
		shitquery = shitquery % ("{0} IS NOT NULL AND {0}!=0".format(column['name']))
	else:
		querystr  = querystr  % ("{0} IS NOT NULL".format(column['name']))
		shitquery = shitquery % ("{0} IS NOT NULL".format(column['name']))

	result = execute(querystr)
	return querystr, shitquery, result

if __name__=='__main__':
	vaginas = {}
	for colname in sorted(SCHEMA.keys()):
		querystr, shitquery, result = find_projects_with_column(SCHEMA[colname])
		vaginas[colname] = {
		    'projectnames': [x['projectname'] for x in result],
		    'info': result,
		    'schema': SCHEMA[colname]}
		print '\n{name} ({type})'.format(**SCHEMA[colname])
		#print ' ',querystr
		print ' ',shitquery
		for row in sorted(vaginas[colname]['info'], key=lambda x: x['COUNT(id)']):
			print '\t{projectname:.<25}{COUNT(id):.>5}'.format(**row)
	vaginas

	def simplify(entities):
		return_list = True
		if not isinstance(entities, (list,tuple)):
			entities = [entities]
			return_list = False
		for e in entities:
			for k in ['retired', 'created_at', 'created_by_str', 'created_by_id',
			          'entity_type', '_HASH', 'tagstr', 'description','updated_at',
			          'updated_by','updated_by_id','updated_by_str',
			          'bool_value','asset','date_value','int_value','projectname']:
				e.pop(k, None)
		return entities if return_list else entities[0]

	#result = {}
	existing_properties = []# [x.code for x in ColumnSchema.find(precommit=False)]
	#for
	schemas = {}
	for colname in sorted(vaginas):
		entry = vaginas[colname]
		for projectname in entry['projectnames']:
			schema_code = '%s/%s' % (projectname, colname)
			if schema_code not in existing_properties:
				project = Project.find(Project.code==projectname, precommit=False)
				if not project:
					continue
				propschema, properties = create_properties(project[0],
				                                           entry['schema'], commit=True)

				entry.setdefault(schema_code, {})
				entry[schema_code]['property_schema'] \
				    = simplify(propschema.extract(simplified=True))
				entry[schema_code]['properties'] \
				    = simplify([x.extract(simplified=True) for x in properties])
				entry

				from qshot import Path
				import pprint
				log = Path(r'c:\qvisten_pipeline\qshot-dev\qshot\sql\_maintenance'
				           r'\properties\%s-%s.py' % (project[0].code, colname))
				log.write('COLUMN=%s' % pprint.pformat(entry[schema_code]))
	vaginas

	log = Path(r'c:\qvisten_pipeline\qshot-dev\qshot\sql\_maintenance'
               r'\properties\__VAGINAS.py')
	log.write('COLUMN=%s' % pprint.pformat(vaginas))
