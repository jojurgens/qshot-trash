SCHEMA = {
    'sm_anim': {'column_info': {'name': 'Animation notes'},
                'default': u'',
                'length': 1000,
                'name': 'sm_anim',
                'type': 'Unicode'},
    'sm_camera': {'column_info': {'name': 'Camera notes'},
                  'default': u'',
                  'length': 260,
                  'name': 'sm_camera',
                  'type': 'Unicode'},
    'sm_custom_light': {'default': u'',
                        'length': 128,
                        'name': 'sm_custom_light',
                        'type': 'Unicode'},
    'sm_mattepaint': {'default': u'',
                      'length': 256,
                      'name': 'sm_mattepaint',
                      'type': 'Unicode'},
    'sm_moco': {'column_info': {'name': 'Moco'},
                'default': u'',
                'length': 200,
                'name': 'sm_moco',
                'type': 'Unicode'},
    'sm_notes': {'default': u'',
                 'length': 800,
                 'name': 'sm_notes',
                 'type': 'Unicode'},
    'sm_passes': {'column_info': {'name': 'Layers to shoot'},
                  'default': u'',
                  'length': 400,
                  'name': 'sm_passes',
                  'type': 'Unicode'},
    'sm_prop_anim': {'default': u'',
                     'length': 256,
                     'name': 'sm_prop_anim',
                     'type': 'Unicode'},
    'sm_rig': {'column_info': {'name': 'Rig notes'},
               'default': u'',
               'length': 1111,
               'name': 'sm_rig',
               'type': 'Unicode'},
    'sm_set': {'column_info': {'name': 'Set notes'},
               'default': u'',
               'length': 512,
               'name': 'sm_set',
               'type': 'Unicode'},
    'sm_shoot_comment': {'default': u'',
                         'length': 32,
                         'name': 'sm_shoot_comment',
                         'type': 'Unicode'},
    'sm_vfx': {'column_info': {'name': 'Vfx notes'},
               'default': u'',
               'length': 1000,
               'name': 'sm_vfx',
               'type': 'Unicode'},
    'status': {'default': '',
               'length': 64,
               'name': 'status',
               'type': 'String'},
##    'vfx_5k': {'default': False, 'name': 'vfx_5k', 'type': 'Boolean'},
##    'vfx_backdrop': {'default': False,
##                     'name': 'vfx_backdrop',
##                     'type': 'Boolean'},
##    'vfx_cg': {'default': False, 'name': 'vfx_cg', 'type': 'Boolean'},
##    'vfx_chromakey': {'default': False,
##                      'name': 'vfx_chromakey',
##                      'type': 'Boolean'},
##    'vfx_comp': {'default': False,
##                 'name': 'vfx_comp',
##                 'type': 'Boolean'},
##    'vfx_deflicker': {'default': False,
##                      'name': 'vfx_deflicker',
##                      'type': 'Boolean'},
##    'vfx_mattepainting': {'default': False,
##                          'name': 'vfx_mattepainting',
##                          'type': 'Boolean'},
##    'vfx_prep': {'default': False,
##                 'name': 'vfx_prep',
##                 'type': 'Boolean'},
##    'vfx_rigremoval': {'default': False,
##                       'name': 'vfx_rigremoval',
##                       'type': 'Boolean'},
##    'vfx_roto': {'default': False,
##                 'name': 'vfx_roto',
##                 'type': 'Boolean'},
##    'vfx_setextension': {'default': False,
##                         'name': 'vfx_setextension',
##                         'type': 'Boolean'},
##    'vfx_tracking': {'default': False,
##                     'name': 'vfx_tracking',
##                     'type': 'Boolean'},

    'xsheet_audio_offset': {'name': 'xsheet_audio_offset',
                            'type': 'Integer'},
    'xsheet_created': {'name': 'xsheet_created', 'type': 'Date'}
    }

#CREATE = [
#    {'default': False, 'code': 'vfx_5k', 'name': '5k', 'type': 'Boolean', 'project_id': }

import qshot
from qshot.sql.model import Project, Property, PropertySchema, Shot

##class PropertySchemaCache(object):
##	__shared_state = {}
##	def __init__(self):
##		self.__dict__ = self.__shared_state
##		if not self.__shared_state:
##			data = PropertySchema.find()
##			self.data = data
##

##class SchemaEntry(object):
##	def __init__(self, code, name, datatype='', description='', default=None):
##		# check if it exists, ho hey
##		#self.code, name, datatype='', description='', default
##		exists = False
##		if not exists:
##			record = PropertySchema(code, name, datatype, description, default)

def property_schema(project, entity_type, code, name, datatype,
                    description='', tags=None, create_missing=True, commit=True):
	ARGS = locals().copy();
	del ARGS['create_missing'], ARGS['commit']

	records = PropertySchema.find_by(entity_type=entity_type,
	                                 project_id=project.id, code=code)

	if not records:
		if not create_missing:
			raise qshot.NothingFoundError('Property %s not found')
		else:
			if isinstance(tags, (list, tuple)):
				tags = '#'.join(tags)
			propschema = PropertySchema(**ARGS)
			if commit:
				propschema.add_to_session(commit=True)

	elif len(records) > 1:
		raise qshot.FindOneError('Found more than one PropertySchema matching filters')
	else:
		propschema = records[0]
	return propschema



def create_bool_properties(project, columns):

	#for projectname in ('solan','solan2','solan3','hakkebakke'):
	#project = Project.find_one(Project.code==projectname)
	propschemas = {}

	records = []
	for vprop in vfx_properties:
		schema = property_schema(project, 'Shot', vprop,
			                     name = vprop.replace('_', ' ').capitalize(),
			                     datatype = 'bool',
			                     tags = 'stopmotion',
			                     commit = False)
		records.append(schema)

		col = getattr(Shot, vprop)
		shots = Shot.find(col==True, precommit=False)
		print '%s: Found %i shots' % (vprop, len(shots)), col

		for s in shots:
			prop = Property(s, schema, True)
			records.append(prop)
	propschema

if __name__=='__main__':
	create_bool_properties(['vfx_5k', 'vfx_backdrop', 'vfx_cg', 'vfx_chromakey', 'vfx_comp',
	                        'vfx_deflicker', 'vfx_mattepainting', 'vfx_prep', 'vfx_rigremoval',
	                        'vfx_roto', 'vfx_setextension', 'vfx_tracking']

	)