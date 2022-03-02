from __future__ import absolute_import

import sys
sys.path.insert(0, '../')
import shot_columns
sys.path.pop(0)

import qshot
from qshot import api
from qshot.sql.model import TABLES, Project, CustomColumn, ColumnSchema, and_
qshot.sql.events.NO_EVENTS2 = True

##def create_column(project, link_type, code, name, datatype,
##				  description='', tags=None, create_missing=True, commit=True):
##	ARGS = locals().copy();
##	del ARGS['create_missing'], ARGS['commit'], ARGS['tags']
##	ARGS['tagstr'] = (qshot.constants.TAG_SEPARATOR.join(tags)
##	                  if isinstance(tags, (list, tuple)) else tags)
##
##	records = ColumnSchema.find(ColumnSchema.link_type == link_type,
##	                            ColumnSchema.project_id == project.id,
##	                            ColumnSchema.code == code,
##	                            precommit=False)
##
##	if not records:
##		if not create_missing:
##			raise qshot.exc.NothingFoundError('CustomColumn %s not found')
##		else:
##			(link_type, project, code, datatype='', name='',
##               default_value=None, default_visible=True, gui_visible=True,
##               create_missing=False, commit=COMMIT, **args):
##
##			propschema = api.custom_columns.get_schema(link_type, )
##			#if commit:
##			propschema.add_to_session(commit=True)
##	elif len(records) > 1:
##		raise qshot.exc.FindOneError('Found more than one ColumnSchema matching filters')
##	else:
##		propschema = records[0]
##	return propschema

def create_custcols(link_type, project, column_schema, schema_only=False,
					description='', tagstr='', column_label='', category='', commit=True):
	table = TABLES[link_type]
	datatypes = {'Boolean': 'bool', 'Unicode': 'str', 'Date': 'date', 'Integer': 'int'}
	datatype = datatypes[column_schema['type']]
	orig_colname = column_schema['name']

	schema = api.custom_columns.get_schema(link_type, project, orig_colname, datatype,
										   name = column_label,
										   category = category or 'Custom Columns',
										   tagstr = tagstr,
										   description = description,
										   label = column_label,
										   create_missing = True,
										   sqla_record = True,
										   commit = False)

	if datatype == 'str':
		value_clause = "{0} IS NOT NULL AND {0}!=''".format(orig_colname)
	elif datatype == 'bool':
		value_clause = "{0} IS NOT NULL AND {0}!=0".format(orig_colname)
	else:
		value_clause = "{0} IS NOT NULL".format(orig_colname)

	querystr = ('SELECT id, code, {orig_colname} FROM Shot'
				' WHERE {value_clause} AND project_id={project[id]}'
				' AND retired=0'.format(**locals()))
	rows = api.execute_query(querystr)

	if not rows:
		print( '%s: Found NO shots - skipping' % code)
		return
	print( '%s %s %s: Found %i shots: %s' % (link_type, project.code,
											 orig_colname, len(rows),
											 ', '.join([x['code'] for x in rows])))

	sqla_records = table.find(table.id.in_([x['id'] for x in rows]),
							  precommit=False)
	sqla_records = {x.id: x for x in sqla_records}

####	propschema = api.custom_columns.get_schema(link_type, )
##
##			(link_type, project, code, datatype='', name='',
##               default_value=None, default_visible=True, gui_visible=True,
##               create_missing=False, commit=COMMIT, **args):
	schema

	records = []
	for row in rows:
		column_args = {
			'schema': schema,
			link_type.lower(): sqla_records[row['id']],
			'value': row[orig_colname],
			'project': project,
		}
		custcol = CustomColumn(**column_args)
		records.append(custcol)
	if commit:
		[rec.add_to_session() for rec in records]
		CustomColumn.commit()
	return schema, records

def find_projects_with_column(column):
	querystr = 'SELECT projectname, project_id, COUNT(id) AS count FROM Shot WHERE %s AND retired=0 GROUP BY project_id'
	shitquery = "SELECT projectname, id, code, {0} FROM Shot WHERE %s AND projectname='' AND retired=0".format(column['name'])
	if column['type'] == 'Unicode':
		querystr  = querystr  % ("{0} IS NOT NULL AND {0}!=''".format(column['name']))
		shitquery = shitquery % ("{0} IS NOT NULL AND {0}!=''".format(column['name']))

	elif column['type'] == 'Boolean':
		querystr = querystr   % ("{0} IS NOT NULL AND {0}!=0".format(column['name']))
		shitquery = shitquery % ("{0} IS NOT NULL AND {0}!=0".format(column['name']))
	else:
		querystr  = querystr  % ("{0} IS NOT NULL".format(column['name']))
		shitquery = shitquery % ("{0} IS NOT NULL".format(column['name']))

	result = api.execute_query(querystr)
	return querystr, shitquery, result

def find_all(colnames, echo=False):
	things = {}
	for colname in sorted(colnames):
		querystr, shitquery, result = find_projects_with_column(SCHEMA[colname])
		things[colname] = {
		    'projectnames': [x['projectname'] for x in result],
		    'info': result,
		    'schema': SCHEMA[colname]}
		if echo:
			print '\n{name} ({type})'.format(**SCHEMA[colname])
			print ' ',shitquery
			for row in sorted(things[colname]['info'], key=lambda x: x['COUNT(id)']):
				print '\t{projectname:.<25}{COUNT(id):.>5}'.format(**row)
	return things

def do_it(column_code, column_label='', category='', tagstr='', description=''):
	existiong_cust_colums = api.custom_columns.ColumnSchema.get
	colschema = shot_columns.COLUMNS[column_code]
	_, __, projects_w_column = find_projects_with_column(colschema)

	result = []
	for projectentry in projects_w_column:
		if not projectentry['project_id']:
			projectentry
		elif projectentry['projectname'] in ('solan3_purgatory', 'solan2_animatic3', 'solan2_animatic4', 'solan2_animatic2',
											 'hakkebakke_purgatory', 'solan1_textless2', 'solan2_animatic35'):
			continue
		else:
			schema_code = api.custom_columns.get_column_name('Shot', projectentry['projectname'], column_code)
			existing_schema = api.find('ColumnSchema', code=schema_code)
			if existing_schema:
				return
			project = api.resolve('Project', projectentry['project_id'])
			schema, custcols = create_custcols('Shot', project,
											   column_schema = shot_columns.COLUMNS[column_code],
											   tagstr=tagstr, category=category,
											   description = description,
											   column_label = column_label,
											   commit=False)
			result.append([schema, custcols])
	CustomColumn.commit()

if __name__=='__main__':
	# sm_puppet_count, sched_setup_time, sm_shoot_comment, sched_setup_time, _color
	# comp_week, path_root, published, sched_anim, shortname, sm_anm_cuts, sm_anm_source
	# sm_breakdown_status

##	do_it('sched_date',
##		  column_label='Scheduled Date',
##		  tagstr='Stop Motion',
##		  description='Very old database column')
##	do_it('shoot_finished',
##		  column_label='Shoot Finished',
##		  tagstr='Stop Motion',
##		  description='Very old database column')
##	do_it('shoot_started',
##		  column_label='Shoot Started',
##		  tagstr='Stop Motion',
##		  description='Very old database column')



	#do_it('sm_custom_light',
	#	  column_label='Custom Light',
	#	  tagstr='Stop Motion',
	#	  description='Database column deprecated 2020-08-06')
	#do_it('sm_prop_anim',
	#	  column_label='Props',
	#	  tagstr='Stop Motion',
	#	  description='Database column deprecated 2020-08-06')
	#do_it('sm_prop_special',
	#	  column_label='Props Special',
	#	  tagstr='Stop Motion',
	#	  description='Very old database column')
	#do_it('lut',
	#	  column_label='LUT',
	#	  tagstr='Stop Motion',
	#	  description='Very old database column')
	#do_it('sched_unit',
	#	  column_label='Scheduled Unit',
	#	  tagstr='Stop Motion',
	#	  description='Very old database column')
	#do_it('sm_cheese',
	#	  column_label='Cheese',
	#	  tagstr='Stop Motion',
	#	  description='Who has the Cheese')
	do_it('sm_passes', # should have diferent name on knerten?
		  column_label='Passes',
		  tagstr='Stop Motion',
		  description='Very old database column')
	do_it('sm_puppet',
		  column_label='Puppet Info',
		  tagstr='Stop Motion',
		  description='Very old database column')