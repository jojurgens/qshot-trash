##import qshot.api
##qshot.api.RETURN_TYPE = 2
##
##from qshot.api.find import find, find_one
##seq = find_one('Sequence', projectname='knutsen', code='q025.0')
##seq
##
####
######from qshot.api.find import find, find_one
######asset = find_one('Asset', project='knutsen', code='knutsen')
######asset.path
######asset
####from qshot.sql.model_sqlite import Project, Asset, Sequence, Shot, Take, Version
######from qshot.sql.model import Project, Asset, Sequence, Shot, Take, Version
####
####def make_ass(project, code, subtype=None, description=None):
####	a = m.Asset(code,
####                    project=project,
####                    subtype=subtype,
####                    description=description)
####	a.add_to_session()
####	return a
####
####if __name__=='__main__':
####	project = Project('prj')
####	assets = [Asset('a1', project=project),
####	          Asset('a2', project=project),
####	          Asset('a3', project=project)]
####	seqs   = [Sequence('q1', project=project),
####	          Sequence('q2', project=project)]
####	shots  = [Shot('q1_s1', project=project, sequence=seqs[0]),
####	          Shot('q1_s2', project=project, sequence=seqs[0]),
####	          Shot('q1_s3', project=project, sequence=seqs[0]),
####	          Shot('q2_s1', project=project, sequence=seqs[1]),
####	          Shot('q2_s2', project=project, sequence=seqs[1])]
####	project.add_to_session()
####	project.commit()
####
####	assert project.id==1
####	assert [x.id for x in project.shots] == [1, 2, 3, 4, 5]
####	assert [x.id for x in project.assets] == [1, 2, 3]
####	assert [x.id for x in project.sequences] == [1, 2]
####
####	assets[0].shots = [shots[0], shots[1], shots[2]]
####	shots[3].assets =  [assets[1], assets[2]]
####
####	from qshot.api.find import find, find_one
####	assfind = find_one('Asset', id=assets[0].id)
####	ass_shots = assfind.fetch_shots()
####	x
####
####
######def run():
######	run_test(test_Api_Asset)
######
######if __name__=='__main__':
######	run()