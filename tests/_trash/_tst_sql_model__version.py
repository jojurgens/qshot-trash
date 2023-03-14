import unittest
import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot.sql.model_sqlite as m
from qshot.lib.qdebug.helpers import assert_raises, run_test

sys.path.insert(0, os.path.dirname(__file__))
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

def setup_versions():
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
	s1.versions = list(_versions_s1.values())

	s2 = m.Shot(x+'shot2', project=project)# _dont_set_project=True)
	_versions_s2 = dict(
		    s2_r_v1_o = m.Version(path_root='X:', path_base='%s-shot2/v001/shot2_myRender.#.exr'%x, status='old',     step='render', code='s2_r_v1_o', project=project),
		    s2_r_v2_o = m.Version(path_root='X:', path_base='%s-shot2/v002/shot2_myRender.#.exr'%x, status='old',     step='render', code='s2_r_v2_o', project=project),
		    s2_r_v3_c = m.Version(path_root='X:', path_base='%s-shot2/v003/shot2_myRender.#.exr'%x, status='current', step='render', code='s2_r_v3_c', project=project),
		    s2_c_v1_o = m.Version(path_root='X:', path_base='%s-shot2/v001/shot2_myComp.#.exr'%x,   status='old',     step='comp',   code='s2_c_v1_o', project=project),
		    s2_c_v2_o = m.Version(path_root='X:', path_base='%s-shot2/v002/shot2_myComp.#.exr'%x,   status='old',     step='comp',   code='s2_c_v2_o', project=project),
		    s2_c_v3_c = m.Version(path_root='X:', path_base='%s-shot2/v003/shot2_myComp.#.exr'%x,   status='current', step='comp',   code='s2_c_v3_c', project=project))
	s2.versions = list(_versions_s2.values())

	s3 = m.Shot(x+'shot2', project=project)
	_versions_s3 = dict(
		    s3_r_v1_o = m.Version(path_root='X:', path_base='%s-shot3/v001/shot3_myRender.#.exr'%x, status='old',     step='render', code='s3_r_v1_o', project=project),
		    s3_c_v1_o = m.Version(path_root='X:', path_base='%s-shot3/v001/shot3_myComp.#.exr'%x,   status='old',     step='comp',   code='s3_c_v1_o',  project=project),
		    s3_c_v2_c = m.Version(path_root='X:', path_base='%s-shot3/v002/shot3_myComp.#.exr'%x,   status='current', step='comp',   code='s3_c_v2_c', project=project))
	s3.versions = list(_versions_s3.values())

	project.session.add_all([s1, s2, s3])
	project.session.commit()

	return s1, s2, s3, _versions_s1, _versions_s2, _versions_s3

class test_Model_Version(unittest.TestCase):


	def test_versions_fancyfind(self):
		return
##		s1, s2, s3, _versions_s1, _versions_s2, _versions_s3 \
##			= setup_versions()
##
##		_VERSIONS_DICT = dict((v.code, v) for v in
##		                      m.Version.find(m.Version.project_id==s1.project_id))
##
##		s_1_2_all_all = m.Version.fancy_find([s1, s2])
##		assert len(s_1_2_all_all)==12
##		assert not any([v in s_1_2_all_all for v in _versions_s3.values()])
##
##		s_1_2_all_current    = m.Version.fancy_find([s1, s2], '',       'current', key='code')
##		assert sorted(s_1_2_all_current.keys()) == ['s1_c_v3_c', 's1_r_v3_c', 's2_c_v3_c', 's2_r_v3_c']
##
##		s_1_2_render_all     = m.Version.fancy_find([s1, s2], 'render',            key='code')
##		assert sorted(s_1_2_render_all.keys()) == ['s1_r_v1_o', 's1_r_v2_o', 's1_r_v3_c', 's2_r_v1_o', 's2_r_v2_o', 's2_r_v3_c']
##
##
##		s_1_2_render_old     = m.Version.fancy_find([s1, s2], 'render', 'old',     key='code')
##		assert sorted(s_1_2_render_old.keys()) == ['s1_r_v1_o', 's1_r_v2_o', 's2_r_v1_o', 's2_r_v2_o']
##
##		s_1_2_render_current = m.Version.fancy_find([s1, s2], 'render', 'current', key='code')
##		assert sorted(s_1_2_render_current.keys()) == ['s1_r_v3_c', 's2_r_v3_c']
##
##		s_1_2_comp_all       = m.Version.fancy_find([s1, s2], 'comp',              key='code')
##		s_1_2_comp_old       = m.Version.fancy_find([s1, s2], 'comp',   'old',     key='code')
##		s_1_2_comp_current   = m.Version.fancy_find([s1, s2], 'comp',   'current', key='code')
##
##		s_3_all_all = m.Version.fancy_find([s3])
##		s_3_all_current    = m.Version.fancy_find(s3, '',       'current', key='code')
##		s_3_render_all     = m.Version.fancy_find(s3, 'render',            key='code')
##		s_3_render_old     = m.Version.fancy_find(s3, 'render', 'old',     key='code')
##		s_3_render_current = m.Version.fancy_find(s3, 'render', 'current', key='code')
##		s_3_comp_all       = m.Version.fancy_find(s3, 'comp',              key='code')
##		s_3_comp_old       = m.Version.fancy_find(s3, 'comp',   'old',     key='code')
##		s_3_comp_current   = m.Version.fancy_find(s3, 'comp',   'current', key='code')


def run():
	run_test(test_Model_Version)

if __name__=='__main__':
	run()