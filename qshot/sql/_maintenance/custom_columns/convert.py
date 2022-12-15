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

def create_custcols(project, link_type, datatype, orig_colname,
						  column_code='', column_label='',
						  description='', tagstr='', category='',
						  schema_only=False, commit=True):
	table = TABLES[link_type]

	if datatype == 'str':
		value_clause = "{0} IS NOT NULL AND {0}!=''".format(orig_colname)
	elif datatype == 'bool':
		value_clause = "{0} IS NOT NULL AND {0}!=0".format(orig_colname)
	else:
		value_clause = "{0} IS NOT NULL".format(orig_colname)

	querystr = ('SELECT id, code, {orig_colname} FROM {link_type}'
				' WHERE {value_clause} AND project_id={project[id]}'
				' AND retired=0'.format(**locals()))
	rows = api.execute_query(querystr)

	if not rows:
		print('%s: Found NO shots - skipping' % code)
		return
	print('%s %s %s: Found %i shots: %s' % (link_type, project.code,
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


	schema = api.custom_columns.get_schema(project, link_type, column_code, datatype,
														#label = column_label,
														name = column_label,
														category = category or 'Custom Columns',
														tagstr = tagstr,
														description = description,
														create_missing = True,
														sqla_record = True,
														commit = False)
	records = []
	for row in rows:
		value_args = {
			'schema': schema,
			'entity': sqla_records[row['id']],
			#link_type.lower(): sqla_records[row['id']],
			'value': row[orig_colname],
			#'project': project,
			'resolved': True,
			'commit': False
		}
		col = api.custom_columns._set_custom_column_value(**value_args)
		#custcol = CustomColumn(**column_args)
		records.append(col)
	if commit:
		[rec.add_to_session() for rec in records]
		CustomColumn.commit()
	return schema, records

def find_projects_with_column(orig_colname, datatype):
	querystr = ("SELECT projectname AS code, project_id AS id, COUNT(id) AS count"
					" FROM Shot"
					" WHERE %s AND retired=0 AND project_id NOT IN (896, 906, 934, 935, 1130, 1162, 1178)"
					" GROUP BY project_id")
	shitquery = "SELECT projectname, id, code, {0} FROM Shot WHERE %s AND projectname='' AND retired=0".format(orig_colname)
	if datatype == 'Unicode':
		querystr  = querystr  % ("{0} IS NOT NULL AND {0}!=''".format(orig_colname))
		shitquery = shitquery % ("{0} IS NOT NULL AND {0}!=''".format(orig_colname))

	elif datatype == 'Boolean':
		querystr = querystr   % ("{0} IS NOT NULL AND {0}!=0".format(orig_colname))
		shitquery = shitquery % ("{0} IS NOT NULL AND {0}!=0".format(orig_colname))
	else:
		querystr  = querystr  % ("{0} IS NOT NULL".format(orig_colname))
		shitquery = shitquery % ("{0} IS NOT NULL".format(orig_colname))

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
			print('\n{name} ({type})'.format(**SCHEMA[colname]))
			print(' ',shitquery)
			for row in sorted(things[colname]['info'], key=lambda x: x['COUNT(id)']):
				print('\t{projectname:.<25}{COUNT(id):.>5}'.format(**row))
	return things

def do_it(link_type, datatype, orig_colname,
		  column_code='', column_label='',
		  category='', tagstr='', description='', projects=None):
	if not projects:
		_, __, projects = find_projects_with_column(orig_colname, datatype)

	column_code = column_code or orig_colname
	column_label = column_label or ' '.join([x.capitalize() for x in column_code.split('_')])

	result = []
	for project in projects:
		if not project['id']:
			qshot.RAISE_HELL('kmsjdksjdksjd')
		elif project['code'] in ('solan3_purgatory', 'solan2_animatic3', 'solan2_animatic4', 'solan2_animatic2',
										 'hakkebakke_purgatory', 'solan1_textless2', 'solan2_animatic35'):
			qshot.RAISE_HELL('4e2fg32g1qg')
		else:
			schema_code = api.custom_columns.get_column_name('Shot', project['code'], column_code)
			existing_schema = api.find('ColumnSchema', code=schema_code)
			if existing_schema:
				return
			project = api.resolve('Project', project['id'])
			schema, custcols = create_custcols(project, link_type, datatype,
														  orig_colname, column_code, column_label,
														  tagstr = tagstr,
														  category = category or 'Custom Columns',
														  description = description,
														  commit=False)
			result.append([schema, custcols])
	CustomColumn.commit()
# q026.0_s004.3
if __name__=='__main__':
	# sm_rig, take names
	##projects = Project.find(Project.code=='knerten4')
	###     link_type, datatype, orig_col,  code,        label,
	##do_it('Shot',   'str',     'sm_rig',  'take_name', '',
	##	  projects = Project.find(Project.code=='knerten4'),
	##	  #tagstr='Stop Motion',
	##	  description="Database column 'sm_rig' deprecated 2022-03-01")

	# TOTALLY DELETE:
	# sm_puppet_count, sched_setup_time, sm_shoot_comment, sched_setup_time, _color
	# comp_week, path_root, published, sched_anim, shortname, sm_anm_cuts, sm_anm_source
	# sm_breakdown_status

	#     link_type, datatype, orig_col,  code,        label,
	do_it('Shot',   'date',     'sched_date',  '', 'Scheduled Date',
		  tagstr='Stop Motion',
		  description="Database column 'sm_rig' deprecated 2018-08-01")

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
##	do_it('sm_passes', # should have diferent name on knerten?
##		  column_label='Passes',
##		  tagstr='Stop Motion',
##		  description='Very old database column')
##	do_it('sm_puppet',
##		  column_label='Puppet Info',
##		  tagstr='Stop Motion',
##		  description='Very old database column')