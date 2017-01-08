import time
import qshot.api as api
from qshot import Path
api.find('Project', code='knerten4')

def api_shots():
	tm = time.time()
	shotlist = api.find('Shot', projectname='knerten4')
	shotlist.execute()
	print 'get %i shots in %s sec - execute: %s, init: %s' % (len(shotlist), round(time.time()-tm, 3),
		                                                      round(shotlist._timing['execute']['time_total'], 3),
		                                                      round(shotlist._timing['init entities'], 3))
	return shotlist

def api_takes():
	tm = time.time()
	takelist = api.find('Take', projectname='knerten4')
	takelist.execute()
	print 'get %i takes in %s sec - execute: %s, init: %s' % (len(takelist), round(time.time()-tm, 3),
		                                                      round(takelist._timing['execute']['time_total'], 3),
		                                                      round(takelist._timing['init entities'], 3))
	return takelist

def rename_shots(shotlist):
	for x in shotlist:
		t = x.title
		if t and 'ROALD' not in t:
			tits =  t[:8][:4] + t[:8][4:]
			x.setattr('title', tits)
	x.commit()

def rename_takes(takelist):
	for x in takelist:
		t = x.code
		if t and 'ROALD' not in t:
			tits =  t[:4] + t[-4:]
			print tits
			x.setattr('name', tits)
	x.commit()

def set_take_thumbnails():
	from qshot.sql.model import Take
	takes = Take.find(Take.projectname=='knerten4', joinedload=['files'])
	for t in takes:
		if len(t.files)>1:
			#print t.code, [x.code for x in t.files]
			files = sorted([(f.thumbnail['thumbnail_source_dimensions'][0], f) for f in t.files])
			t._thumbnail = files[0][1]._thumbnail
		elif t.files:
			t._thumbnail = t.files[-1]._thumbnail
		print t._thumbnail
	Take.commit()



def by_cut(entlist):
	boogers = {}
	for x in entlist:
		key = int(x.cut_in), int(x.cut_out)
		if key in boogers:
			print 'OVERLAP', x.entity_type, key, x
		else:
			boogers[key] = x
	return boogers


if __name__=='__main__':
	shotlist = api_shots()
	takelist = api_takes()
	#rename_shots(shotlist)
	#rename_takes(takelist)
	#set_take_thumbnails()


	shots_by_cut = by_cut(shotlist)
	takes_by_cut = by_cut(takelist)


	matches = dict((k,{}) for k in ('vfx_match', 'vfx_orphan', 'nofx_match', 'nofx_orphan'))

	for x in shotlist:
		x.__dict__['_TAKES'] = []
	for x in takelist:
		x.__dict__['_SHOTS'] = []

	for (shot_in, shot_out), shot in shots_by_cut.items():
		for (take_in, take_out), take in takes_by_cut.items():
			if take_in <= shot_in and take_out >= shot_out:
				#print 'FUICKMATCH', shot.code, take.code, (shot_in, shot_out), (take_in, take_out)
				shot._TAKES.append(take)
				take._SHOTS.append(shot)

	for s in shotlist:
		#if s._TAKES and 'vfx' in s.tagstr.lower():
		#	print 'match', len(s._TAKES), s.code, s.tagstr
		if s._TAKES:
			if 'vfx' in s.tagstr.lower():
				matches['vfx_match'][s.code] = s
			else:
				matches['nofx_match'][s.code] = s
		else:
			if 'vfx' in s.tagstr.lower():
				matches['vfx_orphan'][s.code] = s
			else:
				matches['nofx_orphan'][s.code] = s

	for k in ('vfx_match', 'vfx_orphan', 'nofx_match', 'nofx_orphan'):
		print k, len(matches[k])


	from qshot.sql.model import Shot,Take
	db_shots = Shot.find(Shot.projectname=='knerten4')
	db_takes = Take.find(Take.projectname=='knerten4')
	db_shots = dict((x.id,x) for x in db_shots)
	db_takes = dict((x.id,x) for x in db_takes)
	db_takes

	for s in shotlist:
		if s._TAKES:
			dbshot = db_shots[s.id]
			db_shottakes = [db_takes[t.id] for t in s._TAKES]
			print s.id, [t.id for t in s._TAKES], dbshot, db_shottakes
			dbshot.takes = db_shottakes
	Shot.commit()
