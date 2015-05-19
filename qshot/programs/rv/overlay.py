from qshot import odict
import qshot.lib.helpers as h

SIZES = {
    'normal': ['0.0017', '0.04'],
    'small':  ['0.0013', '0.034'],
    'tiny':   ['0.001', '0.025']
}
SIZE = 'tiny'

POSITION = {
    'default-right':  {'normal': '0.75,-0.49',
                       'small':  '0.80,-0.49',
                       'tiny':   '0.82,-0.49'},

    'default-left':{'normal': '-0.91,-0.49',
                    'small':  '-0.91,-0.49',
                    'tiny':   '-0.91,-0.49'},

    # matte/no matte
    'stop_motion_shoot':  {'normal': '0.75,-0.49',
                           'small':  '0.80,-0.49',
                           'tiny':   '0.82,-0.49'},
}

SIZE_BETA = True

class Huds(object):
	def __init__(self, cut):
		self.cut = cut
		self.entity = cut['_entity']
		self.version = cut['_version'] or {}
		self.projectname = self.entity['projectname']
		self.step = self.version.get('step')
		self.task = {}

		if 'qshot.sql.model.Take' not in str(type(self.entity))\
		   and 'tasks' in self.entity:
			self.task = [t for t in self.entity['tasks'] if t['step'] == self.step]
			self.task = self.task[0] if self.task else {}

		self.text = {
		    'metadata': self.get_metadata(),
		    'hud_bottom_left': self.get_bottom_left(),
		    'hud_bottom_right': self.get_bottom_right(),
		    'positions': self.get_positions()
		}
		self

	def compile(self, name, values):
		properties = [
		    'string keys = "%s"' % ','.join([x for x in values.keys() if x!='pos'])
		]
		for key, value in values.items():
			value = '' if value is None else value
			properties.append('string %s = "%s"' % (key, value))
		#properties.append('string size = "0.0005"')

		text = '\n\t\t\t'.join(properties)

		text = """
		{name}
		{{
		    {text}
		}}
		""".format(**locals())
		return text

	def get_metadata(self):
		self.metadata = {
		    'projectname': self.projectname,
		    'banana': 'kuke'
		}
		if SIZE_BETA:
			self.metadata['size'] = SIZES[SIZE][0]
			self.metadata['spacing'] = SIZES[SIZE][1]

		return self.compile('metadata', self.metadata)

	def _datestring(self, version):
		if not version or not version.get('newest'):
			return ''

		date = version['newest']
		if '2015' in str(date): # hack
			date = date.strftime('%b %d')
		else:
			date = date.strftime('%b %d, %Y')
		age = h.time_ago(self.version['newest'])
		return '%s (%s)' % (date, age)


	def get_bottom_left(self):
		d = self.hud_bottom_left = odict()
		#d['Name']    = '%s (%s/%s)' % (self.cut['code'], self.step, self.task['status'])
		d['pos'] = '-0.91,-0.49'
		if self.step in ('layout','block','anim'):
			d['pos'] = '-0.91,-0.46' # compensate for text in maya hud
		elif self.step in ('shoot',):#'denoise','cleanup'):
			if SIZE_BETA:
				d['pos'] = POSITION['stop_motion_shoot'][SIZE]
			else:
				d['pos'] = '-0.85,-0.49'

		d['Name']    = self.cut['code']
		if self.task.get('status'):
			d['Step']  = '%s (%s)' % (self.step, self.task['status'])
		else:
			d['Step']  = self.step
		d['Version'] = self.version.get('code', self.entity['code'])
		d['Render_Date'] = self._datestring(self.version)

		return self.compile('hud_bottom_left', d)


	def get_bottom_right(self):
		d = self.hud_bottom_right = odict()

		if self.entity['entity_type']=='Version':
			e = self.entity
			if SIZE_BETA:
				d['pos'] = POSITION['default-left'][SIZE]
			else:
				if self.step=='shoot' :
					d['pos'] = '0.74,-0.49'
				elif self.projectname=='solan2':
					d['pos'] = '0.76,-0.49'
				else:
					d['pos'] = '0.71,-0.49'

			d['Layer'] = e['layer']
			if e['status']:
				d['Status'] = e['status']
			#d['Range/Length'] = '%s %s %s' % (e['source_in'],e['source_out'],e['length'])
			d['Range'] = '%s-%s' % (e['source_in'],e['source_out'])
			d['Length'] = e['length']
			d['Master'] = e['master']
			return self.compile('hud_bottom_right', d)

		elif self.projectname == 'solan2':
			return self.get_bottom_right_stopmotion()

		tasks = dict((t['step'],t) for t in self.entity.get('tasks', []))
		d['pos'] = '0.73,-0.49'
		if self.step in ('layout','block','anim'):
			d['pos'] = '0.73,-0.44' # compensate for text in maya hud

		# todo: lame to show animator if we're looking at layout
##		anim_label = 'Anim'
##		anim_artist = tasks.get('anim',{}).get('usernames', '')
##		if not anim_artist:
##			anim_artist = tasks.get('block',{}).get('usernames', '')
##			if anim_artist:
##				anim_label = 'Block'
##			else:
##				anim_artist = tasks.get('layout',{}).get('usernames', '')
##				if anim_artist:
##					anim_label = 'Layout'
##					anim_artist += ' (layout)'

		STEPS = ['anim','light','rend','vfx','comp']
		data = {}
		for step in STEPS:
			Step = step.capitalize()
			if step=='rend':
				task = tasks.get('render')
			else:
				task = tasks.get(step)
			if task:
				user,status = task['usernames'],task['status']
##				if user=='Raymond':
##					user = 'Raym'
				d[Step] = '%s (%s)' % (user,status)
			else:
				d[Step] = ''

		return self.compile('hud_bottom_right', d)

	def get_bottom_right_stopmotion(self):
		#if not self.task:
		#	return ''
		if self.entity['entity_type'] == 'Take':
			d = self.hud_bottom_right = odict()#'shutter',
			d['pos'] = POSITION['default-right'][SIZE]
	# 'camera', 'machine','status', ('Shot>shoot_week','week')
			for k in ('animator',('lighting_camera','Dop'),
			          'lens', 'aperture', 'shutter'):
				if isinstance(k, tuple):
					k, label = k
				else:
					label = k.capitalize()
				d[label] = self.entity.get(k, '').replace("Morten.S","Morten")
			return self.compile('hud_bottom_right', d)
		tasks = dict((t['step'],t) for t in self.entity.get('tasks', []))

		shoot = tasks.get('shoot')
		if shoot and shoot['usernames']:
			usernames = shoot['usernames'].split(',')
			if len(usernames)==1:
				anim,photo = usernames[0], ''
			else:
				anim,photo = usernames[0], usernames[1]
		else:
			anim,photo = '',''


		d = self.hud_bottom_right = odict()
		if SIZE_BETA:
			d['pos'] = POSITION['default-right'][SIZE]
		else:
			d['pos'] = '0.75,-0.49'
		d['Anim'] = anim
		d['Photo'] = photo
		d['Clean'] = tasks.get('cleanup',{}).get('usernames')
		d['Comp'] = tasks.get('comp',{}).get('usernames')
		d['Week'] = self.entity.get('shoot_week', '')
		return self.compile('hud_bottom_right', d)


	def get_positions(self):
		return {
		    'bottom_left_x': -0.88,
		    'bottom_left_y': -0.49,
		    'bottom_right_x': 0.6,
		    #'bottom_right_y':-0.49,
		    'bottom_right_y':-0.49,
		}
