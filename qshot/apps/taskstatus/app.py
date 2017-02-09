import time

import MySQLdb
import MySQLdb.cursors
import database_config
from qshot import sdict
DEFAULT_IGNORE = {'elias': {'Shot': ['q501.0', 'q504.0', 'q505.0', 'q666.6', 'q701.0',
                                     'q901.0', 'q902.0', 'q903.0', 'xAnimatic 1']
                            }
                  }

class EntityData(sdict):
	pass

def shotcount(entity_type, projectname, total_frames=None, ignore=None, ignore_types=None):
	# sqlalchemy fucks this up cause of SELECT... FROM Shot, Task
	tm = time.time()
	if entity_type=='Asset':
		#query, result, all_records = _asset_query(ignore, ignore_types, projectname)
		query = AssetQuery(projectname)
	else:
		query = ShotQuery(projectname)
	print 'shotcount query: %s sec, x entities', round(time.time()-tm, 3)

	shots_and_steps, all_known_steps, row = {}, [], None
	for row in result:
		shots_and_steps.setdefault(row['code'], {'shot': row, 'steps': []})
		#if row['step'] not in ('FIST','FUCK'):
		shots_and_steps[row['code']]['steps'].append(row['step'])
		all_known_steps.append(row['step'])
	del(row)
	all_known_steps = list(set(all_known_steps))

	fake_records = []
	shot, default_step, tiss = None, None, None
	for shot in sorted(shots_and_steps.keys()):
		shot_steps = shots_and_steps[shot]
		if len(shot_steps['steps']) != len(all_known_steps):
			for default_step in all_known_steps:
				if default_step not in shot_steps['steps']:
					tiss =  shot_steps['shot'].copy()
					tiss['step'] = default_step
					tiss['status'] = 'wtg'
					fake_records.append(tiss)
	del(shot, default_step)
	result.extend(fake_records)

	data = {}
	shots = {}
	found_tasks_on = []
	tmx = time.time()
	for row in result:
		row['id'] = int(row['id'])
		step, status = row['step'].lower(), row['status']
		if not status:
			status = 'wtg'
		data.setdefault(step, {})
		data[step].setdefault(status, {'entities':[], 'frames':0})
		data[step][status]['entities'].append(row)
		if entity_type=='Shot' and row['cut_duration']:
			row['cut_duration'] = int(row['cut_duration'])
			data[step][status]['frames'] += row['cut_duration']
		found_tasks_on.append((step, row['id']))
		shots[row['code']] = row
	print 'shotcount A', round(time.time()-tmx, 3)


##	tm_tits = time.time()
##
	total_shots = len(all_records)
##
##	tm_total = 0
##	time_A = 0
##	time_B = 0
##	loops_A = 0
##	loops_B = 0
##	DID_THE_DOODLE = {}
##	for step, stepdata in data.items():
##		DID_THE_DOODLE.setdefault(step, [])
##		loops_A += 1
##		if 'wtg' not in stepdata:
##			stepdata['wtg'] = {'entities':[], 'frames':0}
##		for s in all_records:
##			loops_B += 1
##			tm_B = time.time()
##			if (step, s['id']) not in found_tasks_on:
##				stepdata['wtg']['entities'].append(s)
##				DID_THE_DOODLE[step].append(s)
##				if entity_type == 'Shot':
##					if s['cut_duration']:
##						stepdata['wtg']['frames'] += s['cut_duration']
##			time_B += time.time()-tm_B
##	#print 'shotcount A', round(time.time()-tm_tits, 3), '- %i iterations'%loops_B
##	print 'shotcount B', round(time_B, 3), '- %i iterations'%loops_B
##	print 'len(found_tasks_on)', len(found_tasks_on)
####	print 'X:',Y
####	print 'Y:',Y
##	tmx = time.time()

	if entity_type=='Shot':
		if not total_frames:
			total_frames = sum([s['cut_duration']
			                    for s in all_records if s['cut_duration']])
		counts = {}
		for step, by_status in data.items():
			frames = sum([x['frames'] for x in by_status.values()])
			counts[step] = frames
			for status, entry in by_status.items():
				entry['percent'] =  round((100.0 * float(entry['frames'])/float(total_frames)), 2)
				seqs = [s['seqname'] for s in entry['entities']]
				entry['sequences'] = sorted(set(seqs))
		print 'shotcount C', round(time.time()-tmx, 3)

	elif entity_type=='Asset':
		counts = {}
		for step, by_status in data.items():
			#frames = sum([x['frames'] for x in by_status.values()])
			#counts[step] = frames
			for status, entry in by_status.items():
				entry['percent'] =  round((100.0 * len(entry['entities'])/total_shots), 2)
				types = {}
				for e in entry['entities']:
					types.setdefault(e['type'], [])
					types[e['type']].append(e)
				entry['asset_types'] = types

	if entity_type=='Shot':
		result = EntityData(data = data,
		                    looks_correct = all([c==counts.values()[0] for c in counts.values()]),
		                    total_shotfuckers = total_shots,
		                    total_framefuckers = total_frames)
	elif entity_type=='Asset':
		result = EntityData(data = data,
		                    total_shotfuckers = total_shots,
		                    total_framefuckers = 22)

	print 'shotcount total', round(time.time()-tm, 3)
	return result


class _Query(object):
	def __init__(self, projectname, ignore=None, lazy=False):
		self.projectname = projectname
		self.ignore = ignore
		self.querystr_main, self.querystr_all = self.get_queries(projectname, ignore)
		if not lazy:
			self.execute()

	def execute(self):
		self.entities_all = self._execute_query(self.querystr_all)
		self.entities     = self._execute_query(self.querystr_main)


	def _execute_query(self, querystr):
		db = MySQLdb.connect(host = database_config.mysql_hostname,
	                         port = database_config.mysql_port,
	                         user = database_config.mysql_user,
	                         passwd = database_config.mysql_password,
	                         db = 'qshot4', # GODDAMN IDIOT - was using qshot3 db for shot count in TaskWindow
	                         cursorclass=MySQLdb.cursors.DictCursor)
		cursor = db.cursor()
		cursor.execute(querystr)
		result = cursor.fetchall()
		cursor.close()
		return list(result)


class ShotQuery(_Query):
	def get_queries(self, projectname, ignore=None):
		self.projectname = projectname
		self.ignore = ignore
		querystr_main = """
		    SELECT Shot.id, Shot.code, Shot.seqname, Shot.cut_duration, Task.step, Task.status
	               FROM Shot
	               LEFT OUTER JOIN Task ON Shot.id = Task.shot_id
	               WHERE Shot.retired = 0
	                   AND Shot.status != 'omt'
	                   AND Task.retired = 0
	                   AND Task.projectname = '%s'
	                   AND Task.link_type = 'Shot'
	                   AND Task.step NOT IN ('animatic','convert','editorial','stbrd_1','edit_1')
	                   GROUP BY Shot.id, Task.step, Task.status
	                   ORDER BY Shot.code, Task.step"""
		ignorestring = ''
		if ignore:
			ignores =  "', '".join(ignore)
			ignorestring += " AND Shot.seqname NOT IN ('%s') " % ignores
			querystr_main = self.querystr_main.replace('retired = 0', 'retired = 0 '+ignorestring)

		querystr_all = ("SELECT id, seqname, cut_duration from Shot where retired=0 " +\
			                   ignorestring +\
			                   "AND projectname='%s' ")% projectname
		return querystr_main % projectname, querystr_all



def _asset_query(ignore, ignore_types, projectname):
	query = """SELECT Asset.id, Asset.type, Asset.code, Task.step, Task.status
	           FROM Asset
	           LEFT OUTER JOIN Task ON Asset.id = Task.Asset_id
	           WHERE Asset.retired = 0
	               AND Task.retired = 0
	               AND Task.projectname = '%s'
	               AND Task.link_type = 'Asset'
	               GROUP BY Asset.id, Task.step, Task.status
	               ORDER BY Asset.code, Task.step"""

	ignorestring = ''
	if ignore:
		ignores =  "', '".join(ignore)
		ignorestring += " AND Asset.code NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignorestring)

	ignoretypesstring = ''
	if ignore_types:
		ignores =  "', '".join(ignore_types)
		ignoretypesstring += " AND Asset.type NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignoretypesstring)

	all_records = execute_query(("SELECT id, type from Asset where retired=0 "+\
	                             ignorestring + ignoretypesstring+\
	                             "AND projectname='%s' ")% projectname)

	result = execute_query(query  % projectname)
	return query, result, all_records


def _combo__get_entities(entity_type, projectname, ignore_asset_types):
	if entity_type=='Shot':
		entities = execute_query(('SELECT code FROM Sequence where projectname="%s" '
		                          'AND retired=0 '
		                          'ORDER BY code') % projectname)
	else:
		if ignore_asset_types:
			entities = execute_query(('SELECT type FROM Asset where projectname="%s" '
			                          'AND retired=0 GROUP BY type ORDER BY type') % projectname)
		else:
			entities = execute_query(('SELECT code FROM Asset where projectname="%s" '
			                          'AND retired=0 ORDER BY code') % projectname)
	return entities



def READER_getShotRowCode(status, step, status_config, step_config):
	"""
	The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
	this is just a cheap hack to ensure correct sorting, since Qshot is
	stupid and always defaults to sorting by the code value
	"""
	code = ''
	if step in (None,'-1') and status in (None,'-1'):
		code = '00_00'
	elif step in (None,'-1', ''):
		code = '00_%02d' % status_config[status]['weight']
	elif status in (None,'-1', ''):
		code = '%02d_00' % step_config[step]['weight']
	else:
		try:
			code = '%02d_%02d' % (step_config[step]['weight'],
		                          status_config[status]['weight'])
		except KeyError:
			try:
				code = '%02d_666' % step_config[step]['weight']
			except:
				code = '666_666'
	return code


def READER_seqnum(seq):
	"""Hacky way of reducing seqname to int or float - eg q016.5 > 16.5"""
	if not seq or 'kill' in seq.lower() or 'delete' in seq.lower():
		return ''
	if seq=='08_a-team':
		return '8'
	if seq=='09_tree_trunk':
		return '9'
	if not seq.endswith('.0'):
		try:
			seq = float(seq[1:])
		except:
			print 'FAIL', seq
	else:
		seq = int(seq[1:4])
	return str(seq)


if __name__=='__main__':
	piss = shotcount('Shot', 'elias')
	piss