import time


if __name__=='__main__':
	import qshot.sql.model as m
	PROJECTNAME = 'solan'
	project = m.Project.find_one(m.Project.code==PROJECTNAME)
	seqs = m.Sequence.find(m.Sequence.project==project)
	step = 'comp'

	"/Project/code=pelle2"
	"/Sequence/project.code=pelle2"
	"/Shot/sequence.status=ip"
	"/Shot/tasks.step=comp&task.status=ip/assets=bunny"
	# nah
	"/Shot/project=pelle2"
	"/Shot/sequence=q001.0"

	[['tasks.Task.step','is','comp'],['tasks.Task.status','is','ip']]

	#seqnames = [q.code for q in seqs]
	timing = [0,0,0]
	for seq in seqs:
		seqnum = float(seq.code[1:])
		#shots = m.Shot.query().filter(m.Shot.sequence_id==seq.id)
		if seqnum == 1:
			continue
		# do shots query
		all_versions = []
		for s in seq.shots:
			all_versions.extend(s.versions)

####		seq.shots
##		all_versions2 = [[v for v in s.versions] for s in seq.shots]
##		all_versions2 = all_versions2 and all_versions2[0] or []
##		#session_query = m.Version.session.query

		print seq.code, '%i shots, %i versions' % (len(seq.shots), len(all_versions))


##		import time
##		tm = time.time()
##		v = m.Media.query().filter(m.Media.versions.any(m.Version.id.in_([v.id for v in all_versions]))).all()
##		t = time.time()-tm
##		timing[0] = timing[0] + t
##		print 'QUERY1: %i - %f (total: %f)' % (len(v), t, timing[0])
##
##		tm = time.time()
##		v = m.Media.query().join(m.Media.versions)\
##		    .filter(m.Version.id.in_([v.id for v in all_versions])).all()
##		t = time.time()-tm
##		timing[1] = timing[1] + t
##		print 'QUERY2: %i - %f (total: %f)' % (len(v), t, timing[1])


		# get through versions
		tm = time.time()
		v = m.Version.query().filter(m.Version.id.in_([v.id for v in all_versions])).all()
		medias = []#[[md for md in vv.media] for vv in v]
		for vv in v:
			medias.extend(vv.media)
		t = time.time()-tm
		timing[2] = timing[2] + t
		print 'QUERY3: %i - %f (total: %f)' % (len(medias), t, timing[2])

# QUERY1 total: 113.279000
# QUERY2 total: 23.070000
# QUERY3 total: 15.212999