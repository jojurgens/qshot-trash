##import time
##import datetime
##from qshot import Path
##from qshot.sql.model import Shot, Version
####THUMBS = {}
####version_thumbs = Version.find(Version._thumbnail!=None)
####for v in version_thumbs:
####	thumb = eval(v._thumbnail)
####	THUMBS[v.code] = thumb
####	thumb['VERSION'] = v
####error = [t for t in THUMBS.values() if t.get('errors')]
####no_filmstrip = [t for t in THUMBS.values() if not t['filmstrip_path']]
####no_thumbnail = [t for t in THUMBS.values() if not t['thumbnail_path']]
####no_nothing = [t for t in THUMBS.values() \
####              if not t['thumbnail_path'] and not t['filmstrip_path']]
####no_one_thing = [t for t in THUMBS.values() \
####                if (not t['thumbnail_path'] or not  t['filmstrip_path'])\
####                and not (not t['thumbnail_path'] and not  t['filmstrip_path'])]
####
######tm = time.time()
######version_thumbs2 = Version.query(Version._thumbnail).filter(Version._thumbnail!=None).all()
######prinxt round(time.time()-tm, 4)
####
####
####for version, thumb in no_nothing:
####	version._thumbnail=None
####	version.shot._thumbnail = None
####Version.commit()
##
##"""
##shots = Shot.find(Shot.projectname=='hydro_seeds', Shot._thumbnail!=None, joinedload=['versions','tasks'])
##THINGS = []
##for s in shots:
##	versions_by_step, tasks_by_step = {},{}
##	for v in s.versions:
##		step = v.step
##		versions_by_step.setdefault(step, [])
##		versions_by_step[step].append(v)
##	for step, versions in versions_by_step.items():
##		versions_by_step[step] = sorted(versions, key=lambda x: x.master)
##
##	for t in s.tasks:
##		step_version = versions_by_step.get(t.step)
##		if step_version:
##			t._thumbnail = step_version[-1]._thumbnail
##	THINGS.append([s, versions_by_step, tasks_by_step])
##"""
##
##
##
##shots = Shot.find(Shot.projectname=='hydro_seeds', Shot._thumbnail!=None, joinedload=['versions','tasks'])
##THINGS = []
##for s in shots:
##	versions_by_step, tasks_by_step = {},{}
##	for v in s.versions:
##		step = v.step
##		versions_by_step.setdefault(step, [])
##		versions_by_step[step].append(v)
##	for step, versions in versions_by_step.items():
##		versions_by_step[step] = sorted(versions, key=lambda x: x.master)
##
##	for t in s.tasks:
##		step_version = versions_by_step.get(t.step)
##		if step_version:
##			t._thumbnail = step_version[-1]._thumbnail
##	THINGS.append([s, versions_by_step, tasks_by_step])
##
##
##
##shots
##
##