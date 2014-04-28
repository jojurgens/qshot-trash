import sg_base as base
import qshot.lib.helpers as h
from qshot.lib.qpath import Path

SUPPORTED_ENTITY_TYPES = (
    'ApiUser Asset Attachment Cut Element Group HumanUser LocalStorage Note '
    'PhysicalAsset Performer Project Scene Sequence Slate Shot Status Step Task '
    'Version').split(' ')
#skip = 'Project Sequence Shot'.split(' ')


code = """
	def get_%(entity)s(self, code=None, fields=None, **kwargs):
		'''Returns a single ``%(ShotgunEntity)s`` with name ``code``. The %(entity)s must
        be linked to current project.'''
		return self.get_linked_entity('%(ShotgunEntity)s', code, fields, **kwargs)

	def get_%(entities)s(self, filters=None, fields=None, **kwargs):
		'''Returns ``%(ShotgunEntity)sList`` of %(entities)s linked to this project.'''
		return self.get_linked_entities('%(ShotgunEntity)s', '', 'project', filters, fields, **kwargs)
"""

from schema import Schema
SCHEMA = Schema()

def make_project_mixin():
	text = []
	for entity_type in SUPPORTED_ENTITY_TYPES:
		if 'project' in SCHEMA[entity_type].keys():
			text.append(code.replace('%(ShotgunEntity)s', entity_type)\
				.replace('%(entity)s', entity_type.lower())\
				.replace('%(entities)s', h.str_plural(entity_type.lower())))
	return '\n\nclass _ProjectLinkedMixin(object):\n%s' % ''.join(text)

def make_classes():
	text = []
	for entity_type in SUPPORTED_ENTITY_TYPES:

		txt_entity = '''
class %s(ShotgunEntity):
	type = '%s'
''' % (entity_type, entity_type)

		txt_entitylist = '''
class %sList(ShotgunEntityList):
	type = '%s'
	entity_class = %s
''' % (entity_type, entity_type, entity_type)

		for attr in ('shots', 'assets', 'tasks'):
			if attr in SCHEMA[entity_type]:
				txt_entitylist += '\tget_%s = shared.get_%s\n' % (attr,attr)

		if 'open_notes' in SCHEMA[entity_type]:
			txt_entitylist += '\tget_notes = shared.get_notes\n'
		text.extend((txt_entity, txt_entitylist))

	return ''.join(text)


entity_classes, entitylist_classes = [], []

for entity_type in SUPPORTED_ENTITY_TYPES:
	entity_classes.append("'%s': %s," % (entity_type,entity_type))
	entitylist_classes.append("'%s': %sList," % (entity_type,entity_type))

shitBangers = '''
CLASSES = {
	'entity': {\n\t\t%s\n\t\t},
	'entity_list': {\n\t\t%s\n\t\t}
}''' % (
         '\n\t\t'.join(entity_classes),
         '\n\t\t'.join(entitylist_classes))

def get_entity_class(entity_type, entitylist):
	if entitylist:
		classes = CLASSES['entity_list']
	else:
		classes = CLASSES['entity']

	if entity_type not in classes:
		raise NameError("No class exists for entity type '%s'" % entity_type)
	return classes[entity_type]


text = '''\
from entity_core_shotgun import ShotgunEntity, ShotgunEntityList
import entities_shared as shared
'''
text += make_project_mixin()
text += make_classes()
text += shitBangers

f = Path(Path(__file__).parent, 'entities_all.py')
f.write(text)

