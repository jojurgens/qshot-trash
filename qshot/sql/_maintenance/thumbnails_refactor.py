import qshot.sql.model as m
from qshot import Path
import datetime

ALL = []
THUMBS = {'Asset':{'total':0},
          'Shot':{'total':0},
          'Assetfile':{'total':0},
          'Take':{'total':0},
          'Sequence':{'total':0},
          'Version':{'total':0}}
for key, table in (('Asset',m.Asset), ('Assetfile',m.Assetfile),
                   ('Sequence',m.Sequence), ('Shot',m.Shot),
                   ('Take',m.Take), ('Version',m.Version)):
	entities = table.find(table._thumbnail != None, precommit=False)
	for e in entities:
		THUMBS[key].setdefault(e.projectname, {})
		THUMBS[key][e.projectname][(e.code, e.id)] = eval(e._thumbnail)
		THUMBS[key]['total'] +=1
		ALL.append((key, e.id, THUMBS))
THUMBS

