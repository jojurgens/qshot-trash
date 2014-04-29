import os, sys
from random import randint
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

from random import randint
import qshot.sql.api as api
import qshot.sql.model as m
import qshot.sql.config as config

# todo: More and better tests

def setup_versions():
	if config.UNITTEST_SQLITE:
		m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	project = m.Project('prj')
	x = 'x-'
	s1 = m.Shot(x+'shot1', project=project)
	_versions_s1 = dict(
		    s1_r_v1_o = m.Version(path_root='X:', path_base='%s-shot1/v001/shot1_myRender.#.exr'%x, status='old',     step='render', code='s1_r_v1_o', project=project),
		    s1_r_v2_o = m.Version(path_root='X:', path_base='%s-shot1/v002/shot1_myRender.#.exr'%x, status='old',     step='render', code='s1_r_v2_o', project=project),
		    s1_r_v3_c = m.Version(path_root='X:', path_base='%s-shot1/v003/shot1_myRender.#.exr'%x, status='current', step='render', code='s1_r_v3_c', project=project),
		    s1_c_v1_o = m.Version(path_root='X:', path_base='%s-shot1/v001/shot1_myComp.#.exr'%x,   status='old',     step='comp',   code='s1_c_v1_o', project=project),
		    s1_c_v2_o = m.Version(path_root='X:', path_base='%s-shot1/v002/shot1_myComp.#.exr'%x,   status='old',     step='comp',   code='s1_c_v2_o', project=project),
		    s1_c_v3_c = m.Version(path_root='X:', path_base='%s-shot1/v003/shot1_myComp.#.exr'%x,   status='current', step='comp',   code='s1_c_v3_c', project=project))
	s1.versions = _versions_s1.values()

	s2 = m.Shot(x+'shot2', project=project)# _dont_set_project=True)
	_versions_s2 = dict(
		    s2_r_v1_o = m.Version(path_root='X:', path_base='%s-shot2/v001/shot2_myRender.#.exr'%x, status='old',     step='render', code='s2_r_v1_o', project=project),
		    s2_r_v2_o = m.Version(path_root='X:', path_base='%s-shot2/v002/shot2_myRender.#.exr'%x, status='old',     step='render', code='s2_r_v2_o', project=project),
		    s2_r_v3_c = m.Version(path_root='X:', path_base='%s-shot2/v003/shot2_myRender.#.exr'%x, status='current', step='render', code='s2_r_v3_c', project=project),
		    s2_c_v1_o = m.Version(path_root='X:', path_base='%s-shot2/v001/shot2_myComp.#.exr'%x,   status='old',     step='comp',   code='s2_c_v1_o', project=project),
		    s2_c_v2_o = m.Version(path_root='X:', path_base='%s-shot2/v002/shot2_myComp.#.exr'%x,   status='old',     step='comp',   code='s2_c_v2_o', project=project),
		    s2_c_v3_c = m.Version(path_root='X:', path_base='%s-shot2/v003/shot2_myComp.#.exr'%x,   status='current', step='comp',   code='s2_c_v3_c', project=project))
	s2.versions = _versions_s2.values()

	s3 = m.Shot(x+'shot2', project=project)
	_versions_s3 = dict(
		    s3_r_v1_o = m.Version(path_root='X:', path_base='%s-shot3/v001/shot3_myRender.#.exr'%x, status='old',     step='render', project=project),
		    s3_c_v1_o = m.Version(path_root='X:', path_base='%s-shot3/v001/shot3_myComp.#.exr'%x,   status='old',     step='comp', project=project),
		    s3_c_v2_c = m.Version(path_root='X:', path_base='%s-shot3/v002/shot3_myComp.#.exr'%x,   status='current', step='comp', project=project))
	s3.versions = _versions_s3.values()

	project.session.add_all([s1, s2, s3])
	project.session.commit()

	return s1, s2, s3, _versions_s1, _versions_s2, _versions_s3


def test_versions():
	s1, s2, s3, _versions_s1, _versions_s2, _versions_s3 \
	    = setup_versions()


	_VERSIONS_DICT = dict((v.code, v) for v in m.Version.find())

	s_1_2_all_all = m.Version.fancy_find([s1, s2])
	assert len(s_1_2_all_all)==12
	assert not any([v in s_1_2_all_all for v in _versions_s3.values()])

	s_1_2_all_current    = m.Version.fancy_find([s1, s2], '',       'current', key='code')
	assert sorted(s_1_2_all_current.keys()) == ['s1_c_v3_c', 's1_r_v3_c', 's2_c_v3_c', 's2_r_v3_c']

	s_1_2_render_all     = m.Version.fancy_find([s1, s2], 'render',            key='code')
	assert sorted(s_1_2_render_all.keys()) == ['s1_r_v1_o', 's1_r_v2_o', 's1_r_v3_c', 's2_r_v1_o', 's2_r_v2_o', 's2_r_v3_c']


	s_1_2_render_old     = m.Version.fancy_find([s1, s2], 'render', 'old',     key='code')
	assert sorted(s_1_2_render_old.keys()) == ['s1_r_v1_o', 's1_r_v2_o', 's2_r_v1_o', 's2_r_v2_o']

	s_1_2_render_current = m.Version.fancy_find([s1, s2], 'render', 'current', key='code')
	assert sorted(s_1_2_render_current.keys()) == ['s1_r_v3_c', 's2_r_v3_c']

	s_1_2_comp_all       = m.Version.fancy_find([s1, s2], 'comp',              key='code')
	s_1_2_comp_old       = m.Version.fancy_find([s1, s2], 'comp',   'old',     key='code')
	s_1_2_comp_current   = m.Version.fancy_find([s1, s2], 'comp',   'current', key='code')

	s_3_all_all = m.Version.fancy_find([s3])
	s_3_all_current    = m.Version.fancy_find(s3, '',       'current', key='code')
	s_3_render_all     = m.Version.fancy_find(s3, 'render',            key='code')
	s_3_render_old     = m.Version.fancy_find(s3, 'render', 'old',     key='code')
	s_3_render_current = m.Version.fancy_find(s3, 'render', 'current', key='code')
	s_3_comp_all       = m.Version.fancy_find(s3, 'comp',              key='code')
	s_3_comp_old       = m.Version.fancy_find(s3, 'comp',   'old',     key='code')
	s_3_comp_current   = m.Version.fancy_find(s3, 'comp',   'current', key='code')


def test_media():
	if config.UNITTEST_SQLITE:
		m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	name = 'unittest_%s' % randint(10000, 99999)
	name = 'basj2'
	project = m.Project(name)
	for i in range(100):
		shot = m.Shot(name, project=project)
		for i in range(10):
			medias = [
				m.Media(name+'_render.jpg', type='proxy', project=project),
				m.Media(name+'_render.exr', type='fullres', project=project),
				m.Media(name+'_render.mov', type='movie', project=project),
				m.Media(name+'_render.mp4', type='movie_web', project=project)]

			version = m.Version(name+'_render',
				            project = project,
				            shots = [shot],
				            medias = medias)

		project.session.add(shot)
	project.session.commit()



if __name__=='__main__':
	test_versions()
	test_media()
