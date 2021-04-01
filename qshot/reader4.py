from __future__ import division
from __future__ import print_function
import time
import qshot
qshot._QGRID_ENTITY = False

import qshot.sql.model as m
import qshot.sql.helpers as sqh
from qshot import api
import qshot.sql.schema as sch
#from sqlalchemy.orm import undefer_group, defer, load_only
from qshot.api.cache import ProjectCache

def find_2018(entity_type, relatives=False, defer=None, return_query=False,
              execute=False, *args, **kwargs):
	# Used by reader4.find_gallery()
	# Use api.find to compile the query, but without executing it
	entitylist = api._gui_find(entity_type, *args, **kwargs)

	# Get the query, so that we can modify it
	query = entitylist._queryset.query

	if defer:
		# We can save a tiny bit of time when fetching lots of data by deferring
		# columns we can live without it. But it isn't really worth the hassle
		from sqlalchemy.orm import defer as _defer
		for k in defer:
			query = query.options(_defer(k))

	if relatives:
		query, rel_columns = _add_relatives(entity_type, query, relatives)

	if return_query:
		if execute:
			return query.all()
		else:
			return query
	else:
		entitylist._queryset.query = query

		if execute:
			result = entitylist.execute()
			for ent in result: # ent=result[0]
				#if qshot._QGRID_ENTITY: fix later
				ent['entity_type'] = entity_type
				ent['project'] = ProjectCache.get(ent['project_id'])
				ent['link'] = None
				for rel in rel_columns:
					id_column = ent[rel['labels']['id']]
					if id_column:
						data = {qshot.constants.HASH_TYPE: rel['other_table_name']}
						for key, label in rel['labels'].items():
							data[key] = ent.pop(label)
						ent[rel['target_column']] = data

						if (entity_type=='Assetfile'
						    and rel['target_column'] != 'task'):
							# Gallery specific hack. We'll assume that each entity
							# is connected to a Seq, Shot or Asset (or Candidate).
							# Links to tasks are in addition to the main link and
							# not used on the link column
							ent['link'] = data
					else:
						ent[rel['target_column']] = None
	return entitylist

def _add_relatives(entity_type, query, columns=None):
	if not columns:
		# Make sure we only join m2o columns - meaning this is on the many side of
		# a one to many relationship (Shot.sequences is m2o, for example, whereas
		# Sequence.shots is o2m)
		columns = [entry for entry in sch.SCHEMA[entity_type].values()
		           if entry.get('relationship') and entry['relationship_type']=='m2o']
	else:
		columns = [entry for entry in sch.SCHEMA[entity_type].values()
		           if entry.get('name') in columns]

	relatives = []
	for col in columns:
		pjoin = col['relationship']['primaryjoin']
		#this_table, this_col = pjoin[0]
		#other_table, other_col = pjoin[1]
		other_table_name = pjoin[1][0]
		if other_table_name not in ('Project','User','Candidate','Take'):
			this_table = m.TABLES[entity_type]
			other_table = m.TABLES[other_table_name]

			query = query.add_columns(getattr(other_table, 'id').label('%s.id' % other_table_name),
				                      getattr(other_table, 'code').label('%s.code' % other_table_name))

			this_side = getattr(this_table, col['name'])
			query = query.outerjoin(this_side)
			relatives.append({'target_column': col['name'],
			                  'other_table_name': other_table_name,
			                  'labels': {'id': '%s.id' % other_table_name,
			                             'code': '%s.code' % other_table_name}})
			# Hack
			if other_table_name=='Asset':
				query = query.add_columns(m.Asset.type.label('Asset.asset_type'))
				relatives[-1]['labels']['asset_type'] = 'Asset.asset_type'
			if other_table_name=='Task':
				query = query.add_columns(m.Task.status.label('Task.status'))
				relatives[-1]['labels']['status'] = 'Task.status'

	return query, relatives

def find_gallery(**filters):
	result = find_2018(entity_type='Assetfile',  execute=True,
	                   relatives = ['shot', 'asset', 'sequence', 'task'],
	                  **filters)
	return result

def __find_2018_w_properties(entity_type, relatives=True, **kwargs):
	# Use api.find to compile the query, but without executing it
	entitylist = api._fnd(entity_type, **kwargs)

	# Get the query, so that we can modify it
	query = entitylist._queryset.query

	if not relatives:
		return entitylist

	proptable = m.CustomColumn
	rel_columns = [proptable.code,
	               proptable.id,
	               proptable.schema_id,
	               proptable.value]
	rel_columns = [x.label('properties__'+x.name) for x in rel_columns]

	new_query = query.add_columns(*rel_columns).outerjoin(proptable)
	entitylist._queryset.query = new_query
	result = entitylist.execute_raw()

	def map_value(propty):
		if propty['datatype']=='int':
			propty['value'] = int(propty['value'])
		elif propty['datatype']=='float':
			propty['value'] = float(propty['value'])
		elif propty['datatype']=='bool':
			propty['value'] = propty['value']=='True'
		elif propty['datatype'] in ('date','datetime'):
			raise NotImplementedError('date/daatetime')
		return proptymerged

	for ent in result:
		if ent['id'] not in merged:
			merged[ent['id']] = ent

		entry = merged[ent['id']]
		entry.setdefault('_properties', [])
		entry.setdefault('properties', {})

		propty = {}
		for rel_attr in rel_columns:
			main_attr, child_attr = rel_attr.name.split('__')
			propty[child_attr] = ent.pop(rel_attr.name)

		propty = map_value(propty)
		entry['_properties'].append(propty)
		entry['properties'][str(propty['code'])] = propty['value']

	return result


# .............................................................................

def _speedtest(iterations=5):
	"""
	5 iterations on home machine (local db): ::

	  SqlA:     0.47 sec avg, 2.35 total
	  SqlA def: 0.37 sec avg, 1.86 total
	  SqlA rel: 0.45 sec avg, 2.27 total
	  Api:      0.30 sec avg, 1.51 total
	  Api def:  0.23 sec avg, 1.15 total
	  Api rel:  0.27 sec avg, 1.36 total

	5 iterations on Stasjon109 (db on network): ::

	  SqlA:     0.43 sec avg, 2.14 total
	  SqlA def: 0.34 sec avg, 1.70 total
	  SqlA rel: 0.40 sec avg, 2.02 total
	  Api:      0.29 sec avg, 1.43 total
	  Api def:  0.24 sec avg, 1.18 total
	  Api rel:  0.28 sec avg, 1.41 total

	"""
	from qshot.reader_4 import find_gallery
	defer = ('data','_thumbnail2','file_created', 'asset_id', 'shot_id', 'sequence_id',
	         'task_id', 'take_id', 'retired', 'projectname', 'updated_by_id', 'link_code',
	         'link_type','frame','created_by_id')
	total = 0
	for i in range(iterations):
		tm = time.time()
		query = find_gallery(project_id=999, defer=None, relatives=False, return_query=True)
		result_sqla = query.all()
		total += time.time()-tm
	print('SqlA:     {0:.2f} sec avg, {1:.2f} total'.format(total/iterations, total))

	total = 0
	for i in range(iterations):
		tm = time.time()
		query = find_gallery(project_id=999, defer=defer, relatives=False, return_query=True)
		query.all()
		total += time.time()-tm
	print('SqlA def: {0:.2f} sec avg, {1:.2f} total'.format(total/iterations, total))

	total = 0
	for i in range(iterations):
		tm = time.time()
		query = find_gallery(project_id=999, defer=None, relatives=True, return_query=True)
		query.all()
		total += time.time()-tm
	print('SqlA rel: {0:.2f} sec avg, {1:.2f} total'.format(total/iterations, total))

	total = 0
	for i in range(iterations):
		tm = time.time()
		q_api = find_gallery(project_id=999, defer=None, relatives=False, return_query=False)
		q_api.execute()
		total += time.time()-tm
	print('Api:      {0:.2f} sec avg, {1:.2f} total'.format(total/iterations, total))

	total = 0
	for i in range(iterations):
		tm = time.time()
		q_api = find_gallery(project_id=999, defer=defer, relatives=False, return_query=False)
		q_api.execute()
		total += time.time()-tm
	print('Api def:  {0:.2f} sec avg, {1:.2f} total'.format(total/iterations,  total))

	total = 0
	for i in range(iterations):
		tm = time.time()
		q_api = find_gallery(project_id=999, defer=None, relatives=True, return_query=False)
		result_api_rel = q_api.execute()
		total += time.time()-tm
	print('Api rel:  {0:.2f} sec avg, {1:.2f} total'.format(total/iterations,  total))

if __name__=='__main__':
	#_speedtest(5)
	galle = fetch_gallery(project_id=999, relatives=True, execute=True)
	galle