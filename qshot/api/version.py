from sqlalchemy.sql.expression import _BinaryExpression
import qshot
from qshot.api._base import m, sqh
import qshot.api.query as api_query
from qshot.config import default_projects

def find(conditions = None,
         project = None,
         sequences = None,
         linked = None,
         text_search = '',
         step = None,
         layer = None,
         status = None,
         joinedload = qshot.NO_VALUE_WHY,
         execute = False,
         extract = False,
         **binary_expressions):
	binary_expressions = list(binary_expressions)

	ARGS = locals().copy()
	for k, v in ARGS.items():
		if isinstance(v, _BinaryExpression):
			binary_expressions.append(v)
			ARGS[k] = -1

	#sequences = sequences or kwargs.pop('seqnames', [])
	if ARGS['project']==default_projects['no_project']['code']:
		ARGS['project'] = None
	queryset = api_query.QuerySet('Version',
	                              project     = ARGS['project'],
	                              conditions  = ARGS['conditions'],
	                              text_search = ARGS['text_search'],
	                              joinedload  = ARGS['joinedload'])
	q = queryset.query


	if linked:
		#['shot.Shot.status', 'is', 'ip']
		#join(Shot).filter( not if m2m

		# This is just way too hacky and makes quries much slower, so we'll fix it
		# soon enough. Get ALL matching shots when filtering by shot tasks
		# versions by that
		shots = api_query.QuerySet('Shot',
		                            project=project,
		                            sequences=sequences,
		                            linked=linked)
		#prinxt '\nSHOT QUERY',round(time.time()-tm, 4)
		shot_ids = [s.id for s in shots]

		q = q.filter(m.Version.shot_id.in_(shot_ids))

	elif sequences:
		sequences = [seq['id'] for seq in sequences]
		if len(sequences)==1:
			q = q.filter(m.Version.sequence_id == sequences[0])
		else:
			q = q.filter(m.Version.sequence_id.in_(sequences))

	if step:
		# just add to query for now, gotta do proper way
		if len(step) == 1:
			q = q.filter(m.Version.step==step[0])
		else:
			q = q.filter(m.Version.step.in_(step))

	if layer:
		layers_equal = []
		layers_like = []
		for lay in layer:
			if 	'*' in lay:
				layers_like.append(lay)
			else:
				layers_equal.append(lay)
		if layers_like and layers_equal:
			clauses = [m.Version.layer.in_(layers_equal)]
			for like in layers_like:
				clauses.append(m.Version.layer.like(like.replace('*','%')))
			q = q.filter(m.or_(*clauses))
		elif layers_like:
			clauses = [m.Version.layer.like(like.replace('*','%'))
			           for like in layers_like]
			q = q.filter(m.or_(*clauses))
		else:
			q = q.filter(m.Version.layer.in_(layer))

	if status:
		if status=='NOT PURGED':
			q = q.filter(m.Version.status.notin_(['purge','purged','omt']))
		else:
			# just add to query for now, gotta do proper way
			if len(status) == 1:
				q = q.filter(m.Version.status==status[0])
			else:
				q = q.filter(m.Version.status.in_(status))

##	if binary_expressions:
##		q = q.filter(*binary_expressions)

	queryset.query = q # some idiot commented out this line
##	print 'VERSION QUERY'
##	queryset.print_()
##	print '-'*80

	if ARGS['extract']:
		versions = queryset.all()
		return [v.extract() for v in versions]
	elif ARGS['execute']:
		return queryset.all()
	else:
		return queryset


##	#sqh.print_query(versions)
##	versions = [v.extract() for v in query.all()]
##	prinxt 'VERSION QUERY',round(time.time()-tm, 4)
##	tm = time.time()
##
##	for v in versions:
##		_add_version_data(v)
##	prinxt 'DO SHITBANG',round(time.time()-tm, 4),'\n'
##
##	if FLUSH:
##		SESSION.close()
##	return versions

def _add_version_data(v):
	from qshot.lib.qpath import pathstr
	import qshot.lib.helpers as h
	def table_row(k, v):
		return ('<tr><td><b><font color="#808080">%s:</font></b></td><td>'
		        '<font color=#C0C0C0>%s</font></td></tr>') % (k, v)

	if v['size']:
		v['size'] = 'yyyy'+pathstr.size_pretty('', v['size'])


	summary_frames = [
	            table_row('Size',       v['size']),
	            table_row('Length',     v['length']),
	            table_row('Missing',    v['missing_frameranges'] or 0),
	            #table_row('Equal Length',      ('no','yes')[v.equal_length]),
	            #table_row('Overshoot',         ('no','yes')[v.overshoot is True])
	    ]
	v['summary_frames'] = '<table>%s</table>' % '\n'.join(summary_frames)

	summary_dates = [
	            table_row('Age', h.time_ago(v['newest']).replace(' ago','')),
	            table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y')),
	            table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y')),

	##	        table_row('Oldest frame', '%s (%s)'\
	##	                  % (v.oldest.strftime('%b %d, %y'), h.time_ago(v.oldest))),
	##	        table_row('Newest frame', '%s (%s)'\
	##	                  % (v.newest.strftime('%b %d, %y'), h.time_ago(v.newest))),
	            #table_row('Days',  v.days),
	            table_row('Range', '%s days' % v['age_difference']),
	            ]
	v['summary_dates'] = '<table>%s</table>' % '\n'.join(summary_dates)
	return v

def duplicate_version(version, shot, commit=True):
	# Similar functions: api.duplicate.duplicate_version, api.version.duplicate_version
	# This function is used by C:\qvisten_pipeline\qshot-dev\qshot\editorial\modify_shots.py
	from qshot.api._base import resolve
	from qshot.sql.model import Version
	version = resolve('Version', version)
	shot    = resolve('Shot', shot)

	new_version = Version(version.code+'_duplicate')
	for c in Version.columns(relationships=False):
		if c not in Version._duplicate['exclude']:
			new_version[c] = version[c]

	new_version.code = version.code+'_duplicate'
	new_version.shot = shot
	new_version.project = shot.project
	new_version.sequence = shot.sequence

	if commit:
		new_version.commit()
	return new_version