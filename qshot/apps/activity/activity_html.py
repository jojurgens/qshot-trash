import time
import cPickle
import datetime as dt
import qshot
import qshot.icons2 as qicons
import qshot.thumbnail
from qshot.sql.helpers import execute
from qshot.config.tasks import STATUSES, get_steps_all
from qshot.apps.activity.batch_update import ACTIONS, _get_status_name
STEPS = get_steps_all()

_TODAY = dt.date.today()

STYLE = {
    'headline': 'color:#B3CFFF; font-weight:bold',
    'light': 'color:rgb(230,230,230);',
    'greyspan': '<span style="color:#b7b7bb">',
    'nowrap': '<span style="white-space: nowrap;">',
    'box': '<div style="margin-bottom:10px;">',
    'box2': ('<div style="margin-bottom:10px; padding:5px;'+
            'border:1px solid rgb(80,80,80);">')
}
TEMPLATE_VERSION_W_THUMBNAIL = """
	%(box)s
    %(nowrap)s {typethumb} <SPAN STYLE="%(headline)s">{name}</SPAN>
    %(greyspan)s({ago})</span><BR>
	<table STYLE="%(light)s; margin-left:10px;">
	    <TR>
	        <TD valign=top>
	            {thumbnail}
	        </TD>
	        <TD STYLE="font-family:arial; font-size:12px">
	            %(nowrap)s <B>{shotname---entity_name}</B></span>
                <!--%(greyspan)s {created_by_str} - {prettyday}</SPAN>-->
                <BR>
	            <SPAN STYLE="font-size:11px; white-space: nowrap;">{text}</SPAN>
	        </TD>
	    </TR>
	</table></div>""" % STYLE

TEMPLATE_1 = """
	%(box)s
	%(nowrap)s
      {typethumb} <SPAN STYLE="%(headline)s">{name}</SPAN>
       %(greyspan)s({ago})<BR></span></span>
	<div style="%(light)s; font-family:arial; font-size:12px; margin-left:10px; white-space: wrap;">
	    <B>{shotname---entity_name}</B> - %(greyspan)s{created_by_str} - {prettyday}</FONT><BR>
	    <SPAN STYLE="%(light)s; font-size:11px"> {text} </SPAN>
	</div></div>""" % STYLE

PUBLISHED_ASSET = """
	%(box)s
	%(nowrap)s
      {typethumb} <SPAN STYLE="%(headline)s">{name}</SPAN>
       %(greyspan)s({ago})<BR></span></span>

	<div style="%(light)s; font-family:arial; font-size:12px; margin-left:10px; white-space: wrap;">
	    <B>{shotname---entity_name}</B> <br> %(greyspan)s{created_by_str} - {prettyday}</FONT>
        <BR>
	    {thumbnail}
    </div><br>""" % STYLE

##<!-->
##	<table STYLE="%(light)s; margin-left:10px;">
##		<TR>
##			<TD valign=top>
##				{thumbnail}
##			</TD>
##			<TD STYLE="font-family:arial; font-size:12px">
##				%(nowrap)s <B>{shotname---entity_name}</B></span>
##			<!--%(greyspan)s {created_by_str} - {prettyday}</SPAN>-->
##			<BR>
##				<SPAN STYLE="font-size:11px; white-space: nowrap;">{text}</SPAN>
##			</TD>
##		</TR>
##	</table> <--!></div>
TEMPLATE_TASK = """
	%(box)s
	<!--<IMG SRC="{task_icon}">-->
	%(nowrap)s
      <SPAN STYLE="%(headline)s">Changed <i>{step}</i> status</SPAN>
      %(greyspan)s({ago})<SPAN>
    </span>
	<BR>
	<DIV STYLE="%(light)s; font-family:arial;
                font-size:12px; margin-left:10px; white-space: nowrap;">
	    {step_icon} <B>{entity_code}</B> -
        %(greyspan)s{created_by_str} - {prettyday}</span>
	    <BR>
	  {status_icon} {new_status_name}
	</div></div>""" % STYLE


def get_entity_html(entity_type, entities):
	ac = ActivityHtml('entity', entity_type, entities)
	html = ac.get_entities_html()
	return html

class ActivityHtml(object):
	def __init__(self, what, entity_type, entities):

		if isinstance(entities, (int,long)):
			entities = [entities] # bah
		self.entity_type = entity_type
		self.entities = entities

	def get_entities_html(self, entity_type=''):
		entity_type = entity_type or self.entity_type

		if entity_type=='Task':
			self.querystr = self.task_activitity_query()
		elif entity_type=='Version':
			self.querystr = self.versions_activitity_query()
		else:
			self.querystr = self.entity_activity_query()

		self.html = self.make_ugly_html(self.querystr)
		return self.html

	def task_activitity_query(self):
		entity = self.entities[0]
		link_id = entity[entity['link_type'].lower()+'_id']
		query = (('SELECT id, _thumbnail, name, `group`, entity_code, text, '
		          '\n       created_by_str, created_at, data'
		          '\n  FROM Activity'
		          '\n  WHERE {link_type}_id = {link_id}'
		          '\n    AND `group`="task_status"'
		          '\n    AND hide=0')
		         .format(link_id=link_id, **entity))
		return query

	def versions_activitity_query(self):
		query = (('SELECT id, _thumbnail, name, `group`, entity_code, text, '
		          '\n       created_by_str, created_at, data'
		          '\n  FROM Activity'
		          '\n  WHERE shot_id = {shot_id}'
		          "\n    AND (version_id is not NULL OR `group`='version_purge')"
		          '\n    AND hide=0')
		         .format(**self.entities[0]))
		return query

	def entity_activity_query(self):
		if self.entity_type=='Assetfile':
			#if entities[0]['task_id']:
			#	id_column = 'task_id'
			#else:
			id_column = entities[0]['link_type'].lower()+'_id'
			ids = [x[id_column] for x in self.entities]
		else:
			id_column = self.entity_type.lower()+'_id'
			ids = [x['id'] for x in self.entities]

		query = ('SELECT id, _thumbnail, name, `group`, entity_code, text, created_by_str,'
		         '\n created_at, data, shotname'
		         '\n FROM Activity WHERE {id_column} = {id} '
		         '\n ORDER BY created_at DESC'
			     .format(id_column=id_column, id=ids[0]))
		# ' `text` NOT LIKE "%%to Omit"' # no damnit, NULL and stuff
		# test only showing publishes
		##query = ('SELECT id, _thumbnail, name, `group`, entity_code, text, created_by_str,'
		##         ' created_at, data, shotname'
		##         ' FROM Activity WHERE `group`="asset_published" ORDER BY created_at DESC LIMIT 20')
		return query

	def make_ugly_html(self, querystr):
		##return _make_ugly_html(self.entity_type, querystr)
		##def _make_ugly_html(entity_type, querystr):
		tm = time.time()
		result = execute(querystr, scoped_session=True, precommit=False)
		if not result:
			return ''
		#print query
		#print round(time.time()-tm, 3)
		#print '-'*80

		html = []

		filtered = filter_result(self.entity_type, self.entities[0], result)

		tm = time.time()
		html = []
		for x in filtered:
			entry = ActivityEntry(self.entities[0], x)
			entry_html = entry.dodada()
			if entry_html:
				html.append('\n'.join(entry_html))

		if 'qshot-dev' in __file__:
			html.append('<i>Generated in %s seconds</i>' % round(time.time()-tm, 3))
			html.append('<pre>%s</pre>' % querystr)

		return '\n'.join(html)


def filter_result(entity_type, first_parent, result):
	import datetime
	task_fuckers = {}
	filtered = []
	other_fuckers = []
	publishes = {}
	SKIP_SETTING_WTG = True
	for i, x in enumerate(result):
		x['created_by_str'] = x['created_by_str'].capitalize()
		if x['group']=='asset_published':
			_unpickle(x)
			key = x['data']['filename']
			if key not in publishes:
				publishes[key] = x

		elif x['group'] == 'task_status':
			# Task Status: Show ALL activities for current step, latest one for other steps
			_unpickle(x)
			if not x['data']:
				print 'NO DATA', x
			elif x['data']['task_step'] not in task_fuckers:
				if SKIP_SETTING_WTG and (x['data']['old_value'] in (None,'')
				                         and x['data']['new_value'] in ('',None,'wtg')):
					continue
				#task_fuckers.setdefault(x['data']['task_step'], [])
				if entity_type=='Task' and x['data']['task_step']==first_parent['step']:
					# If the Activity panel is showing on the Task page, we'll want
					# to show *all* activities for selected step, and the latest
					# activity for other steps
					task_fuckers[x['id']] = x
				else:
					task_fuckers[x['data']['task_step']] = x
		else:
			other_fuckers.append(x)

	filtered = task_fuckers.values() + other_fuckers
	filtered.extend(publishes.values())
	filtered = sorted(filtered, key=lambda x: x['created_at'])
	filtered.reverse()
	return filtered

class ActivityEntry(object):
	def __init__(self, first_parent, data):
		self.data = data
		self.first_parent = first_parent
		self.parent_type = first_parent['entity_type']

	def dodada(self):
		x = self.data
		html = []
		x['datestr'] = x['created_at'].strftime
		x['prettyday'], x['ago'] = prettyday(x['created_at'])

		if x['group'] == 'task_status':
			#_unpickle(x)
			x.update({
			    'task_icon': qicons.shotgun.Task.url,
			    'step':   x['data']['task_step'],
			    'new_status_name': _get_status_name(x['data']['new_value']),
			    'transparent': qicons.gui.transparent.url,
			    'status': x['data']['new_value']})

			stepConfig = STEPS.get(x['step'])
			if stepConfig:
				x['step_icon'] = '<IMG SRC="%s">' % stepConfig.icon.url
				x['step'] = stepConfig.name
			else:
				x['step_icon'] = '<IMG SRC="%s">' % qicons.shotgun.Task.url
				#x['step'] = x['step'].capitalize()

			if self.parent_type=='Task' and x['data']['task_step'] == self.first_parent['step']:
				# Since we're showing *all* activities on current step, and the latest
				# activity on other step, highlight the step for those entries that are
				# for current step
				x['step'] = '<font color=yellow>%s</font>' % x['step'].capitalize()
			else:
				x['step'] = x['step'].capitalize()

			if not x['status']:
				x['new_status_name'] = 'none'
				x['status_icon'] = ''
			else:
				x['new_status_name']
				x['status_icon'] = '<IMG SRC="%s">' % STATUSES.get(x['status']).icon.url

			x['headline'] = ('Changed status on {step_icon} {step}'
			                 ' to {status_icon} {new_status_name}').format(**x)
			x['headline'] = ('Changed status on <i>{step}</i>'
			                 ' to {status_icon} {new_status_name}').format(**x)

		elif (self.parent_type=='Version'
		      and '(%s)' % self.first_parent['step'] in x['name']):
			# Since we're showing *all* activities on current step, highlight the step
			# for those entries that are for current step
			x['name'] = '<font color=yellow>%s</font>' % x['name']

		# ----------------------------------------------------------------------

		if x['name'] == 'Created Version (shoot)':
			return None

##		if 'Created Version' in x['name'] or 'Created Shot' in x['name']:
##			thumbnail = ''
##			if x['_thumbnail']:
##				thumbnail = qshot.thumbnail.extract_thumbnail(x)
##				x['thumbnail'] = '<IMG SRC="file:///%s">' % (thumbnail['thumbnail_path'] % 64)
##			else:
##				x['thumbnail'] = ''

		# Refactoring this so that eventually all activity types use templates;
		# not whatever is set on the record for `name` and `text`
		if x['group'] in ('version_purge',):
			_unpickle(x)

			action = ACTIONS[x['group']]
			x['typethumb'] = action['icon']
			if x['typethumb']:
				x['typethumb'] = '<IMG SRC="%s">' % x['typethumb']
			x['name'] = action['name'].format(**x)
			if x['data']:
				x['text'] = action['text'].format(**x)
			else:
				x['text'] = ''
			x['shotname---entity_name'] = x['entity_code']
			html.append(TEMPLATE_1.format(**x))
		# ----------------------------------------------------------------------
		elif x['group']=='asset_published':
			x['typethumb'] = '<img src="file:///C:/qvisten_pipeline/qshot_testing/qshot_3_0_pyside2/icons/qshot/qpublish16.png">'
			x['name'] = ('Published %s') % x['data']['step'].capitalize()
			x['shotname---entity_name'] = '{path_base}/{filename}'.format(**x['data'])

			if x['_thumbnail']:
				thumbnail = qshot.thumbnail.extract_thumbnail(x)
				x['thumbnail'] = '<IMG SRC="file:///%s" width=250 height=141>' % (thumbnail['thumbnail_path'])
				x['thumbnail'] = '<IMG SRC="file:///%s" width=200 height=113>' % (thumbnail['thumbnail_path'])
			else:
				x['thumbnail'] = ''
			html.append(PUBLISHED_ASSET.format(**x))
		# ----------------------------------------------------------------------
		else:
			name = x['name'].lower()
			x['typethumb'] = ACTIONS.get(x['group'], {}).get('icon', '')
			if x['typethumb']:
				x['typethumb'] = '<IMG SRC="%s">' % x['typethumb']
			x['event_thumb'] = ''

			if x['entity_code']:
				x['shotname---entity_name'] = x['entity_code']
			else:
				x['shotname---entity_name'] = x['shotname']

			if x['text']:
				x['text'] = x['text'].replace('\n','<BR>')
				_unpickle(x)
			else:
				x['text'] = ''

			#x['time_ago'] = time_ago(x['created_at'])
			# ------------------------------------------------------------------

			if 'Created Version' in x['name'] or 'Updated Version' in x['name']:
				#elif 'Created Version' in x['name'] or 'Updated Version' in x['name'] or 'Created Shot' in x['name']:
				if x['_thumbnail']:
					thumbnail = qshot.thumbnail.extract_thumbnail(x)
					x['thumbnail'] = '<IMG SRC="file:///%s">' % (thumbnail['thumbnail_path'] % 64)
				else:
					x['thumbnail'] = ''
				x['text'] = x['text'].split(' - ')[-1] # dont show step name
				html.append(TEMPLATE_VERSION_W_THUMBNAIL.format(**x))

			elif x['group'] == 'task_status':
				html.append(TEMPLATE_TASK.format(**x))

			else:
				html.append(TEMPLATE_1.format(**x))
		return html

	def version_purge(self, x):
		action = ACTIONS[x['group']]
		x['typethumb'] = action['icon']
		if x['typethumb']:
			x['typethumb'] = '<IMG SRC="%s">' % x['typethumb']
		x['text'] = ''
		x['shotname---entity_name'] = x['name'].split('Purged version ')[1]
		x['name'] = 'Purged Version'
		html_text = TEMPLATE_1.format(**x)
		return html_text


def nice_day_lalala(day):
	import datetime as dt
	from qshot.lib.helpers import time_ago
	def is_this_week(day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]
	def is_last_week(day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]-1

	date = '%i' % int(day.strftime('%d'))
	ago = time_ago(day)
	timeofday = day.strftime('%H:%M')

	if str(day).split(' ')[0] == str(dt.datetime.now()).split(' ')[0]: # ha ha cheap
		return 'Today, %s (%s)' % (timeofday, ago)

	if is_this_week(day):
		return day.strftime('%A - %H:%M')
	elif is_last_week(day):
		return day.strftime('%A last week')# - %H:%M
	else:
		return day.strftime('%B') + ' %s (%s)' % (date, time_ago(day)) # timeofday,


def prettyday(day):
	import datetime as dt
	from qshot.lib.helpers import time_ago
	def is_yesterday(day):
		return day.isocalendar()[1] == (_TODAY - dt.timedelta(days=1)).isocalendar()[1]
	def is_this_week(day):
		return day.isocalendar()[1] == _TODAY.isocalendar()[1]
	def is_last_week(day):
		return day.isocalendar()[1] == _TODAY.isocalendar()[1]-1
	def is_this_year(day):
		return day.isocalendar()[0] == _TODAY.isocalendar()[0]

	date = '%i' % int(day.strftime('%d'))
	ago = time_ago(day)
	timeofday = day.strftime('%H:%M')

	if str(day).split(' ')[0] == str(dt.datetime.now()).split(' ')[0]: # ha ha cheap
		return 'Today, %s' % timeofday,  ago
	elif is_yesterday(day):
		return day.strftime('%b {0}, %H:%M').format(date), 'Yesterday'
	elif is_this_week(day):
		return day.strftime('%b {0}, %H:%M').format(date), day.strftime('%A')
	elif is_last_week(day):
		return day.strftime('%b {0}').format(date), day.strftime('%A last week')
	elif is_this_year(day):
		return day.strftime('%b {0}').format(date), time_ago(day)
	else:
		return day.strftime('%b {0} %Y').format(date), time_ago(day)



import qshot.lib.error_reporting
def _unpickle(x): # corrupt: kutoppen q012.0_s001.0
	if x['data']:
		fail = False
		if isinstance(x['data'], str):
			try:
				x['data'] = cPickle.loads(x['data'])
			except Exception as err:
				x['text'] = 'ERROR %s' % repr(err)
				x['data'] = None
				qshot.lib.error_reporting.report_message(
				    'Pickle Error (%s) on Activity %s (%i)' % (err.__class__.__name__,
				                                        x['group'], x['id']),
				    level='warn')

			if x['text'] and x['data']:
				try:
					x['text'] = x['text'].format(**x['data'])
				except Exception as err:
					x['text'] = 'ERROR %s' % repr(err)
					x['data'] = None
					qshot.lib.error_reporting.report_exception()