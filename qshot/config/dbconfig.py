"""
Various per-project configs. Some of these we'll eventually move into the
database, so we're just putting them here, until we can refactor them
later.

With others, we check for something in the databasse, then store the
result. For exaxmple, if we want to decide on which project to show a
certain gui element, depending on whether the database has any data of a
certain type for that project... ::

   show_rabbit_button = \
        BooleanConfig(default=False,
                      true_query=("SELECT project_id FROM Asset WHERE code='rabbit'"))

   butt = QtGui.QPushButton('RABBIT BUTTON!')
   butt.setVisible(show_rabbit_button.getbool(project['id'])

With the above, we want to show a special button on the Asset page in each
project that has an asset named 'rabbit'. The query only gets executed the
first time ``show_rabbit_button.getbool()`` is called.

Note: Avoid using ``GROUP BY`` in these queries. With big tables, that is
actually a lot slower than just fetching everything.
"""
from __future__ import print_function as _print_function

import time
import qshot
import qshot.sql.model as m
TRUTHY_QUERIES = 0

class ConfigEntry(object):
	def __init__(self, default_value, **projectconfigs):
		self.data = {
		    'default': default_value
		}
		if projectconfigs:
			self.data.update(projectconfigs)

	def __repr__(self):
		return '<ConfigEntry %s>' % self.data

	def getconf(self, projectname=''):
		return self.data.get(projectname, self.data['default'])
	#get = _getval

class BooleanConfig(object):
	def __init__(self, default, true=None, false=None,
	             true_query='', force_true=None):
		self.default = default
		self._true_query = true_query
		self._force_true= force_true
		self.true = [] if true is None else true
		self.false = [] if false is None else false

	def __repr__(self):
		return ('<BooleanConfig default=%s, true=%s, false=%s>'
		        % (self.default, self.true, self.false))

	def getbool(self, project=''):
		if self.true==[] and self._true_query:
			self.true = self._execute_query(self._true_query)
			self._true_query = None
			if self._force_true:
				sorted(set(self.true + self._force_true))

		# FIXME: The BooleanConfigs mostly operate with project.code, not project.id.
		#        That's easier to write in a query, but maybe inefficient
		for truefalse in (self.true, self.false):
			if truefalse:
				if isinstance(truefalse[0], (int, long)) and isinstance(project, basestring):
					raise TypeError('Expected project id, not code')
				if isinstance(truefalse[0], basestring) and isinstance(project, (int, long)):
					raise TypeError('Expected project code, not id')

		if project in self.true:
			return True
		if project in self.false:
			return False
		return self.default

	def _execute_query(self, querystr):
		# Tip: Don't use GROUP BY project_id or similar in these queries. It
		# requires reading the entire table sequentially, so it can be a lot
		# slower than fetching everything and stripping duplicates with Python.
		#
		# For example: SELECT `status` FROM task GROUP BY `status`
		# takes approx 0.002/ on 120 000 rows. When grouping by project_id,
		# it takes 0.3 seconds!
		from  qshot import api
		tm = time.time()
		result = api.execute_query(querystr)
		if not result:
			return []
		column = result[0].keys()[0]
		result = sorted(set([x[column] for x in result
		                     if x[column] not in ('',None)]))
		if qshot.debug.PRINTING.truthy_query:
			print('Truthy query: {0:.2f} sec - {1}'.format(time.time()-tm, querystr))
		return result


# .............................................................................

playback_by_date__exclude_steps = \
    ConfigEntry([], odd=['color2d'],
                sabeltann=('vfx', 'assetsim', 'hairsim', 'clothsim'),
                elias=['water'])
playback_by_date__exclude_steps.__doc__ = """\
Playable steps that should be ignored (unless nothing else is available) when
showing versions prioritized by date in shotlist. Usually vfx, cloth sim and
other renders that only show parts of the image"""
# .............................................................................

playback_by_date__order_by = \
    ConfigEntry('newest', hakkebakke='code')
playback_by_date__order_by.__doc__ = """\
Column to sort by when displaying versions by date in shotlist"""
# .............................................................................

shotlist_load__defer_thumbnails = \
    BooleanConfig(False, ('kongsberg_uae','elias'))
shotlist_load__defer_thumbnails.__doc__ = """\
Show the thumbnails embedded in Shot record, not the thumbnail for
whichever version is loaded subsequently"""
# .............................................................................

track_shot_asset_by_seq = \
    BooleanConfig(False, true=('elias','kutoppen','knutsen'))
track_shot_asset_by_seq.__doc__ = """\
Only tracking assets on a sequence basis"""
# .............................................................................

grid_shot__show_title = \
    BooleanConfig(False,
                  true_query=("SELECT projectname FROM Shot WHERE retired=0"
                              " AND title !='' AND title IS NOT NULL"))
grid_shot__show_title.__doc__ = """Make the title column in ShotList visible by default"""
# .............................................................................

##grid_shot__show_description = \
##    BooleanConfig(False, true_query=(
##        "SELECT projectname FROM Shot"
##        " WHERE project_id NOT IN (999,1003, 408) AND retired=0"
##        " AND description !='' AND AND description NOT LIKE '% AX %'"))
##grid_shot__show_description.__doc__ = """Make the title column in ShotList visible by default"""

grid_shot__show_description = BooleanConfig(False, true=['big_buck_bunny', 'dmt', 'elias', 'elkjop_2010_jul', 'hakkebakke', 'hunderfossen_felleskjopet',
														 'jotun', 'knerten4', 'knerten5', 'knerten_02', 'knutsen', 'kongsberg_ics', 'kutoppen', 'kutoppen_tv',
														 'pelle1', 'pelle2', 'pombar_2010_watermonster', 'qshot_test_project', 'sabeltann', 'sintel', 'solan',
														 'solan2', 'solan2_animatic', 'solan2_animatic2x', 'solan2_animatic4', 'solan3', 'solan_temp', 'test_project']
)

grid_shot__show_sm_notes = \
    BooleanConfig(False, true_query=(
        "SELECT projectname FROM Shot WHERE retired=0"
        " AND (   (sm_notes !='' AND sm_notes IS NOT NULL)"
        "      OR (sm_anim !='' AND sm_anim IS NOT NULL))"))
grid_shot__show_sm_notes.__doc__ = """Make the Shot Details comment columns visible"""

# .............................................................................

grid_shot__show_time_of_day = \
    BooleanConfig(False,
                  force_true = ['sabeltann','knutsen2'],
                  true_query=(
        "SELECT projectname FROM Shot WHERE project_id NOT IN (1001,324) AND retired=0"
        " AND time_of_day !='' AND time_of_day IS NOT NULL"))
grid_shot__show_description.__doc__ = """Make the time_of_day column in ShotList visible by default"""

##grid_shot__time_of_day_values = \
##    ConfigEntry(['day', 'sunset', 'blue dusk', 'blue dawn', 'cloudy day', 'night',
##                 'space', 'moon day', 'sunrise'],
##                query = ("SELECT time_of_day FROM shot WHERE projectname='%s'"
##)

# .............................................................................

grid_shot__show_set = \
    BooleanConfig(False, true=('elias','solan1','solan2','solan3','hakkebakke'))
grid_shot__show_set.__doc__ = """\
Show the Set column in ShotList, or hide it altogheter This is not the same as the Location column (I think)"""
# .............................................................................

version_steps__has_preview_still  = \
    ConfigEntry(['preview', 'light', 'render'])
version_steps__has_preview_still.__doc__ = """\
Version steps that can be single frame previews, in addition to full image
sequence. This is usually render versions."""
# .............................................................................

show_render_page = \
    BooleanConfig(False, true_query=("SELECT project_id FROM renderjob WHERE project_id!=1008"))
show_render_page.__doc__ = """Show render page on project that have Renderjob data.
This takes project_id, not projectname"""
# .............................................................................

show_taskstatus = \
    BooleanConfig(False, true_query=("SELECT id FROM Project WHERE properties LIKE '%show_taskStatusGui%'"))
grid_shot__show_set.__doc__ = """\
Show the Task Status button in the Asset and Shot page toolbars"""
# .............................................................................

### PATHS
### Comp should go to output folder. This should be the default for all projects since 2018
##version_comp_output = \
##    BooleanConfig(False, true_query=("SELECT `code` FROM Project WHERE `year` IS NOT NULL AND `year`>=2018"))
##version_comp_output.__doc__ = """\
##Use output folder for comp"""

# .............................................................................

asset_show_shotcount = \
    BooleanConfig(False, true=('elias', 'knutsen', 'odd', 'sabeltann', 'kardemommeby',
                               'kutoppen', 'kutoppen2', 'knutsen', 'knutsen2'))
asset_show_shotcount.__doc__ = """\
Do an extra db query to fetch shot counts etc"""
# .............................................................................

def _test():
	from qshot import api
	api.execute_query('select * from shot where id=-1')
	grid_shot__show_title.getbool('solan2')

	ConfigEntry(123, **{'sabeltann': 666, 'elias': 99999})
	assert playback_by_date__exclude_steps.getconf() == []
	assert playback_by_date__exclude_steps.getconf('sabeltann') == ('vfx', 'assetsim', 'hairsim', 'clothsim')
	assert playback_by_date__exclude_steps.getconf('elias') == ['water']

if __name__=='__main__':
	_test()