__all__ = ['TABLE', 'add_master_version_to_shot', 'create', 'find',
           'get_next_shotnumber', 'shot_searchstring']

import time
import qshot
import qshot.config as CONFIG
import qshot.api._base as base
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
import qshot.api.query as api_query
import qshot.config_tasks as config_tasks

ENTITY_TYPE = 'Shot'
TABLE = m.Shot

from qshot.loggers import register_logger, get_logname
__debug = register_logger(get_logname(__file__)).debug
__critical = register_logger(get_logname(__file__)).critical



"""
S:\pipeline\external\python\site-packages\sqlalchemy\sql\expression.py:1921:
SAWarning: The IN-predicate on "Version.shot_id" was invoked with an empty
sequence. This results in a contradiction, which nonetheless can be expensive
to evaluate. Consider alternative strategies for improved performance.

  return self._in_impl(operators.in_op, operators.notin_op, other)
"""
def find(*args, **kwargs): # i hink qshot calls reader.find_shots most of the time
	import qshot.api.find as api_find
	return api_find.find('Shot', *args, **kwargs)
##	if kwargs.get('api2'):
##		import qshot.api.find as api_find
##		return api_find.find('Shot', *args, **kwargs)
##	else:
##		return _find(*args, **kwargs)


def create(code = '',
           project = None,
           sequence = None,
           assert_unique = True,
           commit = True,
           **kwargs):

	args = kwargs.copy()
	args['code'] = code

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_entity('Project', project)
	sequence = base.resolve_entity('Sequence', sequence, project)
	args['project'] = project
	args['sequence'] = sequence

	if assert_unique:
		if not project or project.id is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise Exception('Cannot check uniqueness of asset name when no project '
						    'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = sqh.execute(
			"SELECT id, code from Shot where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise base.UniqueNameError("A Shot named '%s' already exists in project '%s'"
						               % (code, project.code))

	ARGS = {}
	columns = m.Shot.columns()
	for k, v in args.items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Shot(**ARGS)
	ENTITY.add_to_session()

	if commit:
		ENTITY.commit()

	return ENTITY

##if __name__=='__main__':
##	create('q666.0_s000.0', 'kongsberg_uae', 'q666.0', title='TestRenders')

def _find(conditions = None,  # args to queryset
          #dates      = None,
          text_search = '',
          columns    = None,
          group_by   = None,
          order_by   = None,
          joinedload = None,
          exclude_omitted = True,

          # simple clauses
          id         = -1,
          code       = -1,
          project    = -1,

          # relational clauses
          asset      = -1,
          #asset_id   = -1,

          # shot specific clauses
          master_versions = '',

          #caller = '',

          # what to return
          return_query = True,
          extract = False,

          *expressions,
          **kwargs
          ):
	print 'DEPRECATED: api.shot.find'
	expressions = list(expressions)
	initial_args = locals().copy()
	id
	ARGS = {}
	for k, v in initial_args.items():
		if k == 'kwargs':
			continue
		elif v == -1:
			'no_value break'
			continue
		elif v == qshot.NO_VALUE: # 2014-06-22 exclude -1 args immediately
			continue
		elif isinstance(v, _BinaryExpression):
			expressions.append(v)
			ARGS[k] = -1
		else:
			ARGS[k] = v
	ARGS.update(kwargs)

	QUERY_ARGS = {}
	for k in ('conditions', 'text_search', 'columns', 'group_by', 'order_by',
		      'exclude_omitted', 'joinedload', 'expressions'):
		QUERY_ARGS[k] = ARGS.pop(k)

	"""
	del(conditions, dates, columns, group_by, order_by, joinedload,
	    exclude_omitted, id, code, project, asset, shot, expressions,
	    step, status, usernames, start_date, due_date, duration, link_type)
	"""


	if ENTITY_TYPE == 'Task':
		# TASK SPECIFIC sanity check
		if ARGS['asset'] != -1 and ARGS['link_type'] not in ('Asset',-1, None,''):
			raise ValueError("Cannot filter by asset when 'link_type' is set to '%s'" % link_type)
		if ARGS['shot'] != -1 and ARGS['link_type'] not in ('Shot',-1, None,''):
			raise ValueError("Cannot filter by shot when 'link_type' is set to '%s'" % link_type)

		# Resolve links. This may fire off separate queries, so lots of optimisation
		# to do here. We should cache the entities, and use id if that is whats passed.
		if isinstance(ARGS['asset'], (int,long)):
			QUERY_ARGS['expressions'].append(
				TABLE.asset_id == ARGS['asset'])
		elif isinstance(ARGS['shot'], (int,long)):
			QUERY_ARGS['expressions'].append(
				TABLE.shot_id == ARGS['shot'])

##	if ARGS['project']  == ----1:
##		ARGS['project'] = None
##	if ARGS['project']:
##		ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
##		"""
##		something really isnt working here:
##		DOESNT WORK:
##		   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##		WORKS:
##		   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##		"""
##		QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##

# resolve link args. Need big refactor here
#	resolved_shit
##	if ENTITY_TYPE == 'Task':
##		for k in ('shot', 'asset'):
##			if ARGS[k] not in (-1,'',None):
##				ARGS[k] = base.resolve_entity(k.capitalize(), ARGS[k], project=ARGS['project'])
##				QUERY_ARGS['expressions'].append(getattr(TABLE, k+'_id') == ARGS[k].id)

#!!! this is already implemented on queryset
##def add_project(self, project):
##	import qshot.api.scratch
##	clause = qshot.api.scratch.make_project_clause(self.table, project)

	if 1:# ENTITY_TYPE == 'Task':
		for k, v in ARGS.items():
			if v != -1:
				if k == 'project':
					ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
					"""
					something really isnt working here:
					DOESNT WORK:
					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
					WORKS:
					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
					"""
					QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)

					ARGS['project'] = base.resolve_entity('Project', ARGS['project'])

				elif k in TABLE.columns()\
					 and not (ENTITY_TYPE == 'Task' and k in ('asset', 'shot', 'project')):
					QUERY_ARGS['expressions'].append(getattr(TABLE, k) == ARGS.pop(k))

					#QUERY_ARGS[k] = ARGS.pop(k)

##		if k not in ('conditions', 'caller', 'text_search', 'dates', 'columns',
##		             'group_by', 'order_by', 'exclude_omitted', 'joinedload',
##		             'extract', 'execute', 'magic', 'expressions', 'kwargs'):
##			if v != -1:
##				kwargs[k] = v

	# --------------------------------------------------------------------------
	queryset = api_query.QuerySet(ENTITY_TYPE, **QUERY_ARGS)
	q = queryset.query
	# --------------------------------------------------------------------------
	if ENTITY_TYPE == 'Task' and ARGS['dates']:
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		date_query = api_query.DateQuery(q, ARGS['dates'])
		date_query.print_()
		q = date_query.query

	queryset.query = q

	if ENTITY_TYPE=='Shot' and master_versions:
		assert isinstance(master_versions, basestring)
		shots = q.all()
		add_master_version_to_shot(shots, master_versions, inject=True)
		if extract:
			return [s.extract() for s in shots]
		return shots

	if return_query:
		return queryset
	elif extract:
		return [rec.extract() for rec in query]
	else:
		return queryset.all()


def add_master_version_to_shot(shots, step, inject=False, precommit=True):
	import qshot.api.version as api_version
	tm = time.time()
	ids = [s['id'] for s in shots]
	versions = m.Version.find(m.Version.shot_id.in_(ids),
		                      m.Version.step==step,
		                      m.Version.master==True,
	                          precommit=precommit)
	print 'VERSION QUERY',round(time.time()-tm, 4)
	#versions = [v.extract() for v in versions]
	versions = map(api_version._add_version_data, versions)
#	for v in version:
	#versions = [v.extract() for v in versions]
##	if not versions:
##		for s in shots:
##			s['version_latest'] = None
##			s['versions'] = []
##	else:
	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in shots:
		versions[s['id']] = versions_by_shot_id.get(s['id'])
		if inject:
			s['version_latest'] = versions[s['id']]
##		version =  versions_by_shot_id.get(s['id'])
##		if not version:
##			s['version_latest'] = None
##			s['versions'] = []
##		else:
##			version = version.extract()
##			version = _add_version_data(version)
##			s['version_latest'] = version
##			s['versions'] = []

	return versions

def _check_records(records):
	if not records:
		return {}
	elif isinstance(user_records, (list, tuple)):
		return dict((x.id, x) for x in records)
	elif isinstance(records, dict):
		return records
	else:
		raise TypeError("'records' must be dict or list")


def copy_shotdata(source_shot, target_shot,
                  vfx = False,
                  tags_only = False,
                  copy_tasks = None,
                  copy_notes = True,
                  copy_asset_assignments = True,
                  copy_versions=True,
                  columns=None):
##	from qshot.sql.schema import SCHEMA
##	import itertools
	source_shot = base.resolve('Shot', source_shot)
	target_shot = base.resolve('Shot', target_shot)

	skip_columns = ['_thumbnail','code','created_at','created_by_id','created_by_str',
	                'cut_duration','cut_in','cut_order','cut_out', 'edit_in','edit_out',
	                'id','project_id','projectname','retired','shortname','seqname',
	                'sequence_id','sm_prop_anim','sm_puppet_count',
	                'title','updated_at','updated_by_id','updated_by_str',
	                'xsheet_audio_offset','xsheet_created',

	                'audio',
	                'audio_created',
	                'audio_offset',
	                'comp_week',
	                'cut_data',
	                'dialogue',
	                'dialogue_english',
	                'has_dialogue',
	                'location',
	                'path_root',
	                'play_in',
	                'play_out',
	                'rotate',
	                'scene_id',
	                'scenename',
	                'sched_anim',
	                'sched_date',
	                'sched_dop',
	                'sched_light_time',
	                'sched_setup_time',
	                'sched_unit',
	                'screenplay',
	                'sec_per_day',
	                'shoot_finished',
	                'shoot_started',
	                'shoot_week',
	                'status',
	                ]
	columns = ['description',
	           'assets',
	           'shotgroup_id',
	           'sm_anim',
	           'sm_camera',
	           'sm_moco',
	           'sm_notes',
	           'sm_passes',
	           'sm_rig',
	           'sm_set',
	           'tagstr',
	           'time_of_day',]
	if vfx:
		columns = ['vfx_5k',
		           'sm_mattepaint',
		           'vfx_backdrop',
		           'vfx_cg',
		           'vfx_chromakey',
		           'vfx_comp',
		           'vfx_deflicker',
		           'vfx_mattepainting',
		           'vfx_prep',
		           'vfx_rigremoval',
		           'vfx_roto',
		           'vfx_setextension',
		           'sm_vfx',
		           'vfx_tracking']
	if tags_only:
		# Free surprise gift for Angel
		columns = ['tagstr']

	for col in columns:
		if not target_shot[col]:# and source_shot[col] not in (None,''):
			qshot.PRINT("%s.%s = '%s'" % (target_shot, col, source_shot[col]),
			            "%s.%s" % (target_shot, col))
			#print("%s.%s" % (target_shot, col)), target_shot[col]
			setattr(target_shot, col, source_shot[col])

	shot_info = 'Shot info copied from %s' % source_shot.code
	if shot_info not in target_shot.sm_notes:
		if target_shot.sm_notes:
			target_shot.sm_notes += '\n\nShot info copied from %s' % source_shot.code
		else:
			target_shot.sm_notes = 'Shot info copied from %s' % source_shot.code

	target_shot.commit()

	if source_shot.notes:
		for note in source_shot.notes:
			new_note = m.Note()
			for col in ['_thumbnail',
			            'attachment',
			            'author',
			            'closed',
			            'code',
			            'content',
			            'created_at',
			            'created_by_id',
			            'created_by_str',
			            'linked_entity_type',
			            'project_id',
			            'projectname',
			            'retired',
			            'status',
			            'step',
			            'subject',
			            'type',
			            'updated_at',
			            'updated_by_id',
			            'updated_by_str']:
				new_note[col] = note[col]
			new_note.link_code = target_shot.code
			new_note.shots = [target_shot]
			new_note.add_to_session()
			new_note.commit()


##	return
####	version = base.resolve('Version', version)
####	first, last = shots[0], shots[-1]
##
##	#version = sorted(shots[inherit_version_index].versions, key=lambda x: x.mewest)
##
##	new_shot = m.Shot(code,
##	                  project   = first.project,
##	                  sequence  = first.sequence,
##	                  cut_in    = first.cut_in,
##	                  cut_out   = last.cut_out,
##	                  edit_in   = first.edit_in,
##	                  edit_out  = last.edit_out,
##	                  cut_order = first.cut_order,
##	                  _thumbnail = version._thumbnail)
##	assets = []
##	for s in shots:
##		assets.extend(s.assets)
##	#assets = list(itertools.chain([list(x.assets) for x in shots]))
##	new_shot.assets = list(set(assets))
##
##	new_version = m.Version(code + version.code[13:],
##	                        name = version.name,
##	                        shot = new_shot,
##	                        project = new_shot.project,
##	                        sequence = new_shot.sequence,
##	                        source_in = new_shot.cut_in,
##	                        source_out = new_shot.cut_out,
##	                        _thumbnail = version._thumbnail)
##	version_exclude = ['_thumbnail', 'code','created_at', 'created_by_id',
##	                   'created_by_str', 'project_id', 'projectname', 'retired',
##	                   'sequence_id', 'shot_id', 'shotname', 'source_in', 'source_out',
##	                   'seqname', 'take_id', 'updated_at', 'updated_by_id', 'updated_by_str']
##
##	for k in ['_errors', '_filetypes', '_id_passes', '_metadata', '_render_passes',
##	          'age_difference', 'audio', 'audio_offset', 'comment', 'current', 'days',
##	          'equal_length', 'layer', 'length', 'master', 'missing_frameranges',
##	          'movie_path', 'name', 'newest', 'oldest', 'overshoot', 'path_base',
##	          'path_root', 'rotate', 'size', 'status', 'step', ]:
##		if k not in version_exclude:
##			setattr(new_version, k, getattr(version, k))
##
##	new_shot.add_to_session()
##	new_shot.commit()


import re
from fnmatch import fnmatch

class _ShotNameMatch(object):
	"""Produces a string that can be used with ``fnmatch`` or in SQL queries to
	match shot names *if replacing * with %). This *only* works with Qvisten's
	shot naming conventions (*q001.0_s001.0* etc).

	This is a private class that is accessed through ``shot_searchstring()``.
	We just use a class to keep the code clean and make unit testing easier."""
	def __init__(self, searchtext):
		self.searchtext = searchtext
		self.searchtext_cleaned = self._clean_searchtext(searchtext)
		try:
			self.seq, self.shot = self._split_seq_shot(self.searchtext_cleaned)
			self.wildcard_text = self._wildcard_text(self.seq, self.shot)
		except:
			self.wildcard_text = None

	@classmethod
	def _clean_searchtext(cls, searchtext):
		"""Standardizes the input string for easier matching."""
		if '*' in searchtext: # auto replace ' ' with '_'?
			return searchtext.strip()
		result = searchtext.strip().lower()
		result = re.sub(' +',' ',result)
		result = re.sub('_+',' ',result)

		# only use space as separator here
		result = result.replace('_',' ')

		# add wildcards front and back?
##		if '*' in result and not any([result.startswith(x) for x in ('*','q','s')]):
##			result = '*'+result

		# always put q first, unless only searching for shot or if we have a wildcard first
		if not any([result.startswith(x) for x in ('q','s')]):
			result = 'q'+result

		# insert s before shot number
		if 's' not in result:
			result = result.replace(' ', ' s').replace('_', '_s')
		elif 's' in result and ' s' not in result:
			result = result.replace('s', ' s')

		for x, y in [('qq', 'q'), ('ss','s')]:
			if x in result: # if statement here so we can put breakpoint
				result = result.replace(x, y)

		# remove extra spaces
		result = re.sub(' +',' ',result)

		return result.strip()

	@classmethod
	def _split_seq_shot(self, searchtext):
		if '*' in searchtext:
			return [searchtext, '']
		seq, shot = '', ''
		searchtext = re.sub(' +',' ',searchtext) # just to be on the safe side
		splat = searchtext.strip().split(' ')

		if not splat:
			print ValueError('Parse error - cleaned search text is empty')
		elif len(splat)>2:
			print ValueError('Too many spaces in search text')

		if splat[0].startswith('q'):
			if len(splat)==1:
				seq, shot = splat[0], ''
			else:
				seq, shot = splat
		elif splat[0].startswith('s'):
			seq, shot = '', splat[0]
		elif len(splat):
			seq, shot = splat[0], ''
		else:
			seq, shot = splat

		if seq.startswith('q'):
			seq = seq[1:]
		if shot.startswith('s'):
			shot = shot[1:]

		# strip leading zeroes
		if not all([x in ('0','*') for x in seq]):
			while (seq and seq[0]=='0'):
				seq = seq[1:]
		if not all([x in ('0','*') for x in shot]):
			while (shot and shot[0]=='0'):
				shot = shot[1:]

		# no trailing dots
		if seq.endswith('.'):
			seq = seq[:-1]
		if shot.endswith('.'):
			shot = shot[:-1]

		return [seq, shot]


	@classmethod
	def _wildcard_text(self, seq, shot):
		if '*' in seq and not shot:
			if not seq.startswith('q') and not seq.startswith('q'):
				seq = '*' + seq
			if not seq[-2]=='.' and not seq.endswith('*'):
				seq += '*'
			return seq
		def pad_num(text):
			if '*' in text:
				return text
			if '.' in text:
				num1,num2 = text.split('.')
				return '%03d.%s' % (int(num1), num2)
			else:
				return '%03d*' % int(text)

		def wildcard(prefix, text):
			text = prefix+text
			if '.' not in text and not text.endswith('*'):
				text = text + '.*'
			return text

		if seq:
			if '*' in seq:
				seq = wildcard('q', seq)
			else:
				seq = 'q'+pad_num(seq)
		if shot:
			if '*' in shot:
				shot = wildcard('s', shot)
			else:
				shot = 's'+pad_num(shot)

		if seq and shot:
			return '%s_%s' % (seq, shot)
		elif seq:
			return seq if seq.endswith('*') else seq+'*'
		elif shot:
			return shot if shot.startswith('*') else '*'+shot
		else:
			return ''

def shot_searchstring(text):
	return _ShotNameMatch(text).wildcard_text

def get_neighbours(shot, versions=False):
	"""Return the shot before and after given shot"""
	if isinstance(shot, (int,long)):
		shot = base.resolve('Shot', shot)
	import qshot.reader2 as rd
	shots = rd.find_shots(fancyfilters=[['project_id','is',shot['project_id']],
	                                    ['sequence_id','is',shot['sequence_id']]],
	                       joinedload=['versions'])

	current_shot = [s for s in shots if s['id']==shot['id']]
	idx = shots.index(current_shot[0])
	if len(shots)==1:
		return (None,None)
	elif len(shots)==2:
		return (None, shots[1]) if idx==0 else (shots[0],None)
	elif idx==0:
		return (None, shots[1])
	elif idx==len(shots)-1:
		return shots[-2], None
	else:
		return shots[idx-1], shots[idx+1]





def link_shots(parent, children, commit=True):
	"""Set up a parent/child relationship between shots"""
	parent = base.resolve('Shot', parent)
	children = base.resolve('Shot', children)

	# INVESTIGATE: Got an SqlAlchemyError setting `child.parent` instead of
	#`parent.children`: Collection was loaded during event handling.
	parent.children.extend(children)

	for s in [parent] + children:
		activity = 	m.Activity('link_shots_%s_%s' % (parent.id, '_'.join(map(str, [x.id for x in children]))),
		                        group = 'link_shots',
		                        #_thumbnail = versions.get(shot['id'], ''),
		                        name = 'Link Shots',
		                        text = 'Linked shots %s, %s' % (parent.code, ', '.join([x.code for x in children])),
		                        data = {'parent': parent.ID,
		                                'children': [c.ID for c in children]},
		                        entity_type = 'Shot',
		                        entity_code = s['code'],
		                        entity_id   = s['id'],
		                        project_id  = s['project_id'],
		                        projectname = s['projectname'],
		                        shot_code   = s['code'],
		                        shotname    = s['code'],
		                        shot_id     = s['id'],)
		activity.add_to_session()

	if commit:
		parent.commit()


##if __name__=='__main__':
##	link_shots(20056, [20059, 20060])

def create_subshots(parent, childnames, copy_animatic=True):
	"""Create shots that are parented to main shots"""
	# TODO: Copy tasks
	childnames = [c.strip() for c in childnames if c]
	if not childnames:
		raise qshot.ArgumentError("No subshots specified")
	if len(childnames) != len(set(childnames)):
		raise qshot.ArgumentError("Duplicate subshot names")

	import qconfig.naming as nam
	for c in childnames:
		if not nam.is_shotname(c):
			raise qshot.ArgumentError("'%s' is not a legal shot name" % c)
		if c.endswith('a'):
			raise qshot.ArgumentError("Subshot names can't end with 'a'")


	import qshot.api.duplicate as api_duplicate
	parent = base.resolve('Shot', parent)

	children = []
	for childname in childnames:
		dupe = api_duplicate.DuplicateShot(parent, code=childname)
		dupe.execute(add_comment=False)
		children.append(dupe)
		if copy_animatic:
			versions = dupe.duplicate_versions(steps='animatic', master=True)
			if not versions:
				dupe.duplicate_versions(steps='animatic', master=False)
	parent.commit()

	# Project specific hack to make this work on Solan 3
	if parent.projectname=='solan3':
		import qshot.api.task as api_task
		for step in ('animatic', 'xsheet', 'shoot', 'editorial', 'denoise',
		             'cleanup', 'geotrack', 'vfx', 'vfx_3d', 'vfx_sim', 'comp', 'textless'):
			for child in children:
				status = 'omt' if step in ('animatic','editorial','xsheet') else 'wtg'
				api_task.create(child.duplicate, step=step, status=status, commit=False)

	child_ids =  '_'.join(map(str, [c.duplicate.id for c in children]))
	child_names = ', '.join([c.duplicate.code for c in children])

	# Investigate - seems model.Entity.init_on_load() isnt called when creating new records
	[c.duplicate._set_id() for c in children] # This
	child_hashes = [c.duplicate.ID for c in children]

	activity = 	m.Activity('duplicate_shot_%s_%s' % (parent.id, child_ids),
	                        group = 'duplicate_shot',
	                        name = 'Duplicate Shot',
	                        text = 'Duplicated shot %s as %s' % (parent.code, child_names),
	                        data = {'parent': parent.ID,
	                                'children': child_hashes})
	activity._set_stupid_shotdata(parent)
	activity.add_to_session()

	link_shots(parent, [c.duplicate for c in children])

	for child in children:
		s = child.duplicate
		activity = 	m.Activity('duplicate_shot_%s_%s' % (parent.id, s.id),
                              group = 'duplicate_shot',
                              name = 'Duplicate Shots',
                              text = 'Duplicated shot %s. New shot: %s' % (parent.code, s.code),
                              data = {'parent': parent.ID,
		                              'shot': s.ID,
                                      'children': child_hashes})
		activity._set_stupid_shotdata(s)
		activity.add_to_session()

	parent.commit()
	return children

##if __name__=='__main__':
##	create_subshots(26515, ['q007.0_s001.0b','q007.0_s001.0c'], True)

def is_subshot(shotname):
	"""Cheap hack that just checks if shot is correctly named, and if last character is a-z"""
	import string
	import qconfig.naming as nam
	return nam.is_shotname(shotname) and shotname[-1] in list(string.ascii_letters)

def _subshot_ugly_xsheet_hack(paths):
	from qshot import Path
	paths['xsheet'] = Path(paths['xsheet'].parent[:-1], paths['xsheet'].name)
	return paths

def push_priority_to_shots(sequences, tasks=True):
	##import qshot.sql.events
	##qshot.sql.events.NO_EVENTS2 = True
	assert all([x['entity_type']=='Sequence' for x in sequences])
	sequences = base.resolve_entities2('Sequence', sequences, joinedload=['shots'])
	for seq in sequences:
		for s in seq.shots:
			s.priority = seq.production_order
			if tasks:
				for t in s.tasks:
					t.priority = seq.production_order
	sequences[0].commit()
	## qshot.sql.events.NO_EVENTS2 = False


if __name__=='__main__':
	def _test_get_neighbours(shot, expect):
		before, after = get_neighbours(shot)
		if expect[0]:
			assert before['id']==expect[0]
		else:
			assert before is None
		if expect[1]:
			assert after['id']==expect[1]
		else:
			assert after is None
	_test_get_neighbours(28439, (None, 28440))
	_test_get_neighbours(28440, (28439, 28441))
	_test_get_neighbours(32802, (32801, 28465))
	_test_get_neighbours(28465, (32802, None))
	_test_get_neighbours(26453, (None, None))
	_test_get_neighbours(27929, (None, 27930))
	_test_get_neighbours(27930, (27929, None))


# 21 s01*
# 21 1* - not 10 11 2
# 6.5
TESTDATA = [
    ['1*1'     ,  '1*1'      ,  [    '1*1',   ''],   '*1*1*'        ,['q100.0_s001.0'],
                                                                     ['q001.0_s001.0', 'q001.0_s010.0']],
    ['q1*s1'   ,  'q1*s1'    ,  [  'q1*s1',   ''],   '*1*1*'        ,['q100.0_s001.0'],
                                                                     ['q001.0_s001.0', 'q001.0_s010.0']],
    ['00*'     ,  '00*'      ,  [    '00*',   ''],   'q00*'         , None, None],
    ['00*01*'  ,  '00*01*'   ,  [ '00*01*',   ''],   'q*01*'        , None, None],
    ['00*s01*' ,  '00*s01*'  ,  ['00*s01*',   ''],   'q00*_s1*'     , None, None],
    ['s*1.1'   ,  's*1.1'    ,  [  's*1.1',   ''],   '*s*1.1'       , None, None],
    ['q1*s*1'  ,  'q1*s*1'   ,  [ 'q1*s*1',   ''],   'q1*_s*1.*'    , None, None],
    ['q1*s1'   ,  'q1*s1'    ,  [  'q1*s1',   ''],   'q1*_s001*'    , None, None],
    ['q*1 1'   ,  'q*1 1'    ,  [  'q*1 1',   ''],   'q*1.*_s001*'  , None, None],

    ['s001'    ,  's001'     ,  [     '',    '1'],   '*s001*'       , ['q001.0_s001.0','q001.0_s001.1','q002.0_s001.0'],
                                                                      ['q001.0','q001.0_s002.0']],
    ['s1'      ,  's1'       ,  [     '',    '1'],   '*s001*'       , None, None],
    ['q1s1'    ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['q1.1s1'  ,  'q1.1 s1'  ,  [  '1.1',    '1'],   'q001.1_s001*' , None, None],
    ['q1 1'    ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['q1 s1'   ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['q1_s1'   ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    [' q1 s1 ' ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['q1_s1 '  ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['q1__s1 ' ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['q1_001'  ,  'q1 s001'  ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['q01 s01' ,  'q01 s01'  ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['q1.2s1'  ,  'q1.2 s1'  ,  [  '1.2',    '1'],   'q001.2_s001*' , None, None],
    ['q1.2 1'  ,  'q1.2 s1'  ,  [  '1.2',    '1'],   'q001.2_s001*' , None, None],
    ['q1.2 1.1',  'q1.2 s1.1',  [  '1.2',  '1.1'],   'q001.2_s001.1', None, None],
    ['q1 1'    ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['1 1'     ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['1 s1'    ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
    ['1'       ,  'q1'       ,  [    '1',     ''],   'q001*'        , None, None],

    ['q'       ,  'q'        ,  [     '',     ''],   ''             , None, None],
    ['s'       ,  's'        ,  [     '',     ''],   ''             , None, None],

    ['q1. 1.'   ,  'q1. s1.' ,  [    '1',    '1'],   'q001*_s001*'  , None, None],

    ['6.5 1'   ,  'q6.5 s1'  ,  [  '6.5',    '1'],   'q006.5_s001*'  , None, None],
]



def test_clean_searchtext():
	for i, (pattern, expect_cleaned, [expect_seq, expect_shot],
	        expect_wildcardstring,  _match, _dontmatch) in enumerate(TESTDATA):

		cleaned  =  _ShotNameMatch._clean_searchtext(pattern)

		if  expect_cleaned != cleaned:
			# Do it again, in case we want to set a breakpoint here
			_ShotNameMatch._clean_searchtext(pattern)
			raise AssertionError("%i: Passed '%s' - expected cleaned string %s; got '%s'"
			                     % (i, pattern, expect_cleaned, cleaned))
	print 'test_clean_searchtext() - all tests passed'


def test_split_seq_shot():
	for i, (pattern, expect_cleaned, [expect_seq, expect_shot],
	        expect_wildcardstring,  _match, _dontmatch) in enumerate(TESTDATA):

		cleaned = _ShotNameMatch._clean_searchtext(pattern)
		seq, shot =  _ShotNameMatch._split_seq_shot(cleaned)

		if  [expect_seq, expect_shot] != [seq, shot]:
			# Do it again, in case we want to set a breakpoint here
			_ShotNameMatch._split_seq_shot(cleaned)
			raise AssertionError("%i: Passed '%s' - expected seq/shot %s; got '%s'"
			                     % (i, pattern, [expect_seq, expect_shot], [seq, shot]))
	print 'test_split_seq_shot() - all tests passed'


def test_wildcard_text(print_=False):
	for (pattern, expect_cleaned, [expect_seq, expect_shot],
	     expect_wildcardstring,  _match, _dontmatch) in TESTDATA:

		cleaned = _ShotNameMatch._clean_searchtext(pattern)
		seq, shot =  _ShotNameMatch._split_seq_shot(cleaned)
		wildcardstring = _ShotNameMatch._wildcard_text(seq, shot)

		if print_:
			def ljust(x):
				return ("'%s'" % x).ljust(13)
			def rjust(x):
				return ("'%s'" % x).rjust(9)

##			print "%s%s" % (pattern.ljust(10,'.'), wildcardstring)

			print "%s%s[%s, %s] '%s' - %s" % (ljust(pattern), ljust(cleaned),
				                         rjust(seq), rjust(shot),
				                         wildcardstring, fnmatch('q001.1_s001.0', wildcardstring))

##		if  expect_wildcardstring != wildcardstring:
##			_ShotNameMatch._wildcard_text(seq, shot)
##			raise AssertionError("Passed '%s' - expected wildcard string %s; got '%s' - %s"
##			                     % (pattern, expect_wildcardstring, wildcardstring,
##			                        (expect_wildcardstring != wildcardstring)))

##		if _match:
##			for match in _match:
##				assert fnmatch(match, wildcardstring)
##		if _dontmatch:
##			for dontmatch in _dontmatch:
##				assert not fnmatch(dontmatch, wildcardstring)
	print 'test_wildcard_text() - all tests passed'




def get_next_shotnumber(shots, insert_after=None):
	"""
	Given a list of shot names, returns the next available shot number -
	assuming the shots are named *s001, s002* etc, or *s001.0, s002.0* etc"""
##		if insert_after:
##			shotnames = sorted(self.shots_by_name)
####			next_num = self.get_next_shotnumber(insert_after)
####			next_name = self.shotname(next_num)
####			#if next_name in self.shots_by_name:
####			next_name = insert_after
####			abc = dict(zip(range(26), list('abcdefghijklmnopqrstuvwxyz')))
####			for i in range(add):
####				new_names.append(next_name + abc[i])
##
##		else:

##	def get_insert_shotnums(num_shots, insert_after, insert_before):
##		import qconfig.naming as nm
##		start = nm.shotnum(insert_after) + 1
##		end = nm.shotnum(insert_before) - 1
##		if not insert_after:
##			shotnum = nm.shotnum(shots[-1])
##			shotnum = int(str(shotnum).split('.')[0]) + 1
##			return
	if not shots:
		return 1
	import qconfig.naming as qname
	if not insert_after:
		shotnum = qname.shotnum(shots[-1])
		shotnum = int(str(shotnum).split('.')[0]) + 1
		return shotnum
	raise NotImplementedError('insert_after')

####	test_clean_searchtext()
####	test_split_seq_shot()
##	test_wildcard_text(True)



##def apply_audio(shots, audiopath):
##	#raise NotImplementedError('audio')
##	shots = base.resolve('Shot', shots)
##	audio_offset = 0#shots[0].edit_in
##	for s in shots:
##		s.audio = audiopath
##		s.audio_offset = audio_offset#s.edit_in - audio_initial_offset
##		audio_offset += s.cut_duration
##	shots[0].commit()

##def apply_audio(shots, audiopath):
##	#raise NotImplementedError('audio')
##	shots = base.resolve('Shot', shots)
##	audio_offset = 0#shots[0].edit_in
##	for s in shots:
##		s.audio = audiopath
##		s.audio_offset = audio_offset#s.edit_in - audio_initial_offset
##		audio_offset += s.cut_duration
##	shots[0].commit()

##
##def apply_audio(shots, audiopath):
##	#raise NotImplementedError('audio')
##	shots = base.resolve('Shot', shots)
##	audio_offset = 0#shots[0].edit_in
##	for s in shots:
##		s.audio = audiopath % s.code
##		s.audio_offset = 0
##		#audio_offset += s.cut_duration
##	shots[0].commit()
"""
if __name__=='__main__':
	shots = m.Shot.find(m.Shot.projectname=='elias',
		                m.Shot.seqname=='q003.0')
	for s in shots:
		s.audio = r'N:/elias/footage/q003.0/audio/%s_v001.wav' % s.code
		s.audio_offset = 0
	m.Shot.commit()
"""

"""
if __name__=='__main__':
	shots = m.Shot.find(m.Shot.projectname=='hakkebakke',
		                m.Shot.audio.like('%[%'))
	for s in shots:
		print s, '\n\t',s.audio
		s.audio = s.audio.replace('[Vo|VoMu]', 'VoMu')
		print '\t',s.audio,'\n'
	m.Shot.commit()
"""