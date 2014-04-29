from qshot.sql.model import Thumbnail, Project, User, Asset, Assetfile, Sequence, Shot, Task, Version


##projects = Project.find(Project._thumbnail!=None)
##users = User.find(User._thumbnail!=None)
##assets = Asset.find(Asset._thumbnail!=None)
##assetfiles = Assetfile.find(Assetfile._thumbnail!=None)
##seqs = Sequence.find(Sequence._thumbnail!=None)
##shots = Shot.find(Shot._thumbnail!=None)
##tasks = Task.find(Task._thumbnail!=None)
##versions = Version.find(Task._thumbnail!=None)

##keys = {}
##for table in (Project, User, Asset, Assetfile, Sequence, Shot, Task, Version):
##	typ = table.__tablename__
##	entities = table.find(table._thumbnail!=None)
##	prinxt typ.ljust(10), entities[0].thumbnail.keys()
##	keys[typ] = entities[0].thumbnail.keys()
##keys


ents = Shot.find(Shot._thumbnail!=None)

for e in ents:
	data = e['thumbnail']
	if 'Version' in data['thumbnail_path']:
		continue
	print e.thumbnail['thumbnail_path']
	ARGS = dict(
	    code = '%s/%s' % (e.projectname, e.code),
	    t_path = data['thumbnail_path'],
	    t_sizes = data['thumbnail_sizes'],
	)
	ARGS

