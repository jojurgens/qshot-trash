import sqlalchemy.orm
import qshot.sql.model as m
import qshot.api._base as base

def retire(entity_type, ids):
	table = n.TABLES[entity_type]
	if entity_type=='Asset':
		joinedload = ['tasks', 'notes']

##def retire(entity_type, entity_id):
##	has_tasks = False
##	has_assets = False
##	has_versions = False
##
##
##	#if entity_type == 'Asset':
##	columns = m.Asset.columns()
##	relatives = [k for k,v in m.Asset.columns().items() \
##                 if k not in ('created_by', 'updated_by')\
##                 if isinstance(v, sqlalchemy.orm.RelationshipProperty)]
##	['files', 'tasks', 'sequences', 'elements', 'tags', 'scenes', 'project', 'shots', 'notes']
##
##	entity_class = m.Asset
##	retire_linked = ['tasks', 'notes', 'files']
##	unlink = ['sequences', 'elements', 'tags', 'scenes', 'project', 'shots']
##	links = ['tasks', 'files', 'elements', 'notes', 'sequences',
##             'scenes', 'shots']
##
##	entity = entity_class.find_one(entity_class.id == entity_id,
##	                               joinedload = retire_linked + unlink)
##
##	for attr in retire_linked:
##		linked = getattr(entity, attr)
##		print attr, linked
##	print
##	for attr in unlink:
##		linked = getattr(entity, attr)
##		print attr, linked
##
##
##	entity.retired = True
##	entity.code = '%s %s' % (entity_id, entity.code)
##
##
##if __name__=='__main__':
##	retire('Asset', 3519)

