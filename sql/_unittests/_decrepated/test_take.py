import os, sys

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.sql.model import Project, Shot, Take, TakeImseq
from qshot.sql.session import init, SESSION

shots = Shot.find()
#S = shots[0].__dict__
####prinxt shots[0].takes[0].imseq.path
####prinxt shots[1].takes[0].imseq.path
##takes = SESSION.query(Take).all()
##T = takes[0].__dict__
print 123

project = Project('filthy_monkey')
shot = Shot('abc', project)
SESSION.add(shot)
SESSION.commit()

for i in range(1,6):
	shot = Shot('s%i'%i, project=project)
	take1 = Take(code='t%i_1', project=project)
	take2 = Take(code='t%i_2', project=project)
	take3 = Take(code='t%i_3', project=project)
	shot.takes = [take1, take2, take3]

	take1.imseq = TakeImseq(path='s%i/t%i_1/imq'%(i,i))
	take2.imseq = TakeImseq(path='s%i/t%i_2/imq'%(i,i))
	take3.imseq = TakeImseq(path='s%i/t%i_2/imq'%(i,i))
	SESSION.add(shot)
SESSION.commit()
##
##
##
##x = 'x-'
##s1 = Shot(x+'shot1', _dont_set_project=True)
##_versions_s1 = dict(
##    s1_r_v1_o = Version(path='%s-shot1/v001/shot1_myRender.#.exr'%x, status='old',     step='render', code='s1_r_v1_o'),
##    s1_r_v2_o = Version(path='%s-shot1/v002/shot1_myRender.#.exr'%x, status='old',     step='render', code='s1_r_v2_o'),
##    s1_r_v3_c = Version(path='%s-shot1/v003/shot1_myRender.#.exr'%x, status='current', step='render', code='s1_r_v3_c'),
##    s1_c_v1_o = Version(path='%s-shot1/v001/shot1_myComp.#.exr'%x,   status='old',     step='comp',   code='s1_c_v1_o'),
##    s1_c_v2_o = Version(path='%s-shot1/v002/shot1_myComp.#.exr'%x,   status='old',     step='comp',   code='s1_c_v2_o'),
##    s1_c_v3_c = Version(path='%s-shot1/v003/shot1_myComp.#.exr'%x,   status='current', step='comp',   code='s1_c_v3_c'))
##s1.versions = _versions_s1.values()
##
##s2 = Shot(x+'shot2', _dont_set_project=True)
##_versions_s2 = dict(
##    s2_r_v1_o = Version(path='%s-shot2/v001/shot2_myRender.#.exr'%x, status='old',     step='render', code='s2_r_v1_o'),
##    s2_r_v2_o = Version(path='%s-shot2/v002/shot2_myRender.#.exr'%x, status='old',     step='render', code='s2_r_v2_o'),
##    s2_r_v3_c = Version(path='%s-shot2/v003/shot2_myRender.#.exr'%x, status='current', step='render', code='s2_r_v3_c'),
##    s2_c_v1_o = Version(path='%s-shot2/v001/shot2_myComp.#.exr'%x,   status='old',     step='comp',   code='s2_c_v1_o'),
##    s2_c_v2_o = Version(path='%s-shot2/v002/shot2_myComp.#.exr'%x,   status='old',     step='comp',   code='s2_c_v2_o'),
##    s2_c_v3_c = Version(path='%s-shot2/v003/shot2_myComp.#.exr'%x,   status='current', step='comp',   code='s2_c_v3_c'))
##s2.versions = _versions_s2.values()
##
##s3 = Shot(x+'shot2', _dont_set_project=True)
##_versions_s3 = dict(
##    s3_r_v1_o = Version(path='%s-shot3/v001/shot3_myRender.#.exr'%x, status='old',     step='render'),
##    s3_c_v1_o = Version(path='%s-shot3/v001/shot3_myComp.#.exr'%x,   status='old',     step='comp'),
##    s3_c_v2_c = Version(path='%s-shot3/v002/shot3_myComp.#.exr'%x,   status='current', step='comp'))
##s3.versions = _versions_s3.values()
##
##SESSION.add_all([s1, s2, s3])
##SESSION.commit()
##
##VERSIONS = _versions_s1
##VERSIONS.update(_versions_s2)
##VERSIONS.update(_versions_s3)
##del(_versions_s1, _versions_s2, _versions_s3)
##
##prinxt '\n\n\n'
##
##VERSIONS_1_2_all_all = Version.find([s1, s2])
##VERSIONS_1_2_all_current    = Version.find([s1, s2], '',       'current', key='code')
##VERSIONS_1_2_render_all     = Version.find([s1, s2], 'render',            key='code')
##VERSIONS_1_2_render_old     = Version.find([s1, s2], 'render', 'old',     key='code')
##VERSIONS_1_2_render_current = Version.find([s1, s2], 'render', 'current', key='code')
##VERSIONS_1_2_comp_all       = Version.find([s1, s2], 'comp',              key='code')
##VERSIONS_1_2_comp_old       = Version.find([s1, s2], 'comp',   'old',     key='code')
##VERSIONS_1_2_comp_current   = Version.find([s1, s2], 'comp',   'current', key='code')
##
##VERSIONS_3_all_all = Version.find([s3])
##VERSIONS_3_all_current    = Version.find(s3, '',       'current', key='code')
##VERSIONS_3_render_all     = Version.find(s3, 'render',            key='code')
##VERSIONS_3_render_old     = Version.find(s3, 'render', 'old',     key='code')
##VERSIONS_3_render_current = Version.find(s3, 'render', 'current', key='code')
##VERSIONS_3_comp_all       = Version.find(s3, 'comp',              key='code')
##VERSIONS_3_comp_old       = Version.find(s3, 'comp',   'old',     key='code')
##VERSIONS_3_comp_current   = Version.find(s3, 'comp',   'current', key='code')


1
