import os, time

from timecode import MINUS_ONE, PLUS_ONE
import config as config
import grid as grid
from qshot.lib.dicts import sdict, odict
from qshot.lib.qpath import Path # external
import qbrain.files.imseq as im # external

root, here = Path(root), Path(here)

EVEN = 0

def columnNames(typ='all'):
	names = odict()

	if typ=='Version':
		names.name          = (str, 'Version Name',  'code')
		names.entity        = (str, 'Link',          'entity')
		names.type          = (str, 'Type',          'version_type')
		names.title         = (str, 'Title',         'title')
		names.source_in_fr  = (int, 'First Frame',   'first_frame')
		names.source_out_fr = (int, 'Last Frame',    'last_frame')
		names.source_in_fr  = (int, 'First Frame',   'first_frame')
		names.path_to_frames= (str, 'Path to Frames','path_to_frames')
		names.path_to_movie = (str, 'Path to Movie', 'path_to_movie')
		names.edit_length   = (int, 'Frame Count',   'frame_count')
		names.frame_range   = (int, 'Frame Range',   'frame_range')

	elif typ=='Cut':
		names.name          = (str, 'Name',  'code')
		names.description   = (str, 'Description',   'description')
		names.shots         = (str, 'Shots',         'shots')
		names.edl_text      = (str, 'EDL Text',      'edl_text')
		names.type          = (str, 'Type',          'version_type')


	else:
		names.name      = (str, 'Shot Code',     'code')
		names.type      = (str, 'Type',          'shot_type')
		names.title         = (str, 'Title',         'title')

		names.cut_order     = (int, 'Cut Order',     'cut_order')
		names.clip_name     = (str, 'EDL ClipName',  'edlclipname_')

		names.cut_in        = (int, 'Cut In',      'cut_in')
		names.cut_out       = (int, 'Cut Out',     'cut_out')
		names.cut_duration  = (str, 'Cut Duration','cut_duration')

		names.edit_in       = (str, 'Edit In timecode',  'edit_in')
		names.edit_in_fr    = (int, 'Edit In framenum',  'edit_in_framenum')
		names.edit_out      = (str, 'Edit Out timecode', 'edit_out')
		names.edit_out_fr   = (int, 'Edit Out framenum', 'edit_out_framenum')
		names.edit_length   = (int, 'Edit Length',       'edit_length')

		names.source_in     = (str, 'Source In timecode',  'source_in_timecode')
		names.source_in_fr  = (int, 'Source In framenum',  'source_in_framenum')
		names.source_out    = (str, 'Source Out timecode', 'source_out_timecode')
		names.source_out_fr = (int, 'Source Out framenum', 'source_out_framenum')
		names.source_length = (str, 'Source Length',       'source_length')
	return names

class Pretty(object):
	'''Various methods for presenting an EDL visually - as a web page, csv, and more.

	And for uploading thumbnails to Shotgun.

	And to find the images.

	This is a bit hacky, and really needs to be split up in separate classes.
	'''

	def __init__(self, edl):
		self.edl = edl
		self._func_liveaction = None
		self._func_vfx = None

	def shotgun_csv(self, **kwargs):
		for typ in ('Shot', 'Version', 'Cut',):
			print '-'*100
			print typ
			print '-'*100
			print
			print self.csv(typ, **kwargs)
			print

	def csv(self, typ='all', path=None, columnNames=None, shotgun=True, **kwargs):
		'''Return edit as tab delimited csv, for pasting into Shotgun.

		Formatting of csv depends on specified entity_type - Shot, Version, Cut.

		Pass list of tuples with |EditDecision| attribute name/csv column name to
		modify the names that are used in the csv.

		If ``shotgun``, uses Shotgun column display names (ie those that show in
		the GUI, not internal names).'''
		#keys = sorted(self.edl[0].__dict__.keys())

		if shotgun and columnNames:
			raise TypeError, "Can't pass both shotgun and columnNames"

		data = self._csv_format_data(typ, shotgun, **kwargs)

		# build lines
		lines = []
		for d in data:
			lines.append('\t'.join([str(t) for t in d]))
		text = '\n'.join(lines)

		if path:
			f = open(path, 'w')
			f.write('\n'.join(text))
			f.close()
		return text#'\n'.join(text)

	def _csv_format_data(self, typ, shotgun, **kwargs):
		'''Collects the data for the csv.'''
		headers = []
		lines = []
		if shotgun:
			cols = columnNames(typ)
			for k in cols.keys():
				headers.append(cols[k][1])
		else:
			cols = sorted(self.edl[0].__dict__.keys())
			headers.append(cols)
		lines.append(headers)

		for i, edit in enumerate(self.edl):
			edit = self._csv_addData(i, edit, typ, **kwargs)
			values = []
			if shotgun:
				for k in cols.keys():
					values.append(edit.__dict__.get(k, ''))

			lines.append(values)# += '\t'.join([str(v) for v in values])+'\n'
		return lines

	def _csv_addData(self, i, edit, typ='', imseq=None):
		'''Adds frame number, new cut numbering, path to frames to edit.'''
		E = edit.get('type'), edit.name, edit.number # debug
		edit.__dict__.update({
	        'edit_in_fr':    edit['edit_in'].frame,
	        'edit_out_fr':   edit['edit_out'].frame - MINUS_ONE(),
	        'cut_in':        edit['edit_in'].frame,
	        'cut_out':       edit['edit_out'].frame - MINUS_ONE(),
	        'cut_duration':  edit['edit_length'],
	        'title':         edit['name'].replace('_',' '),
	        'source_in_fr':  edit['source_in'].frame,
	        'source_out_fr': edit['source_out'].frame - MINUS_ONE(),
	        'cut_order':  i+1
	        })

		if typ=='Version':
			if edit['type']=='liveaction': # func
				frames = self.get_one_imseq_liveaction(edit)
				frames = frames[0].splitnum('#1').str.replace('/','\\')
			else:
				frames = ''

##			else:
##				frames = self.get_one_imseq_plate(edit)
##				frames = frames[0].splitnum('#1').str.replace('/','\\')
##				#frames = frames.replace(
##
##				#\\qfile01\Framestore\knerten3_plates_080211\AKT1\A130_C011_10140D\A130_C011_10140D.MOV\0018



			# add Version specific data, imcluding path to image sequences
			if edit['type']=='vfx':
				edit['type'] = 'Plate'
			else:
				edit['type'] = 'LiveAction'
			edit.__dict__.update({
		        'entity': edit['name'],
		        'frame_range': '%s-%s' % (edit['source_in_fr'], edit['source_out_fr']),
		        'path_to_frames': frames
		        })

		if typ=='Cut':
			if not edit.lines:
				print 'no lines', edit.name
			else:
				if edit.lines[0] == edit.lines[1]:
					pass
				else:
					pass
			edit.edl_text = '<br>'.join(edit.lines[1:])
			edit.shots = edit.name
			edit.description = edit.name
			edit.type = 'EDL'

		return edit

	def html(self, output_file='', thumbnails=True, title='', startfile=True):
		if not output_file:
			output_file = os.path.splitext(__file__)[0]+'.htm'
		if not title:
			title = 'EDL'
		data = self.format_data(shotgun=True, thumbnails=thumbnails)
		headers = data[0]
		rows = data[1:]
		grid.makePage(output_file, headers, rows, title=title,
		              height=800, thumbnails=thumbnails, startfile=startfile)

	def format_data(self, shotgun=None, columnNames=None, thumbnails=True):
		headers, lines = [], []

		if thumbnails:
			# add thumbnails
			if config.live_prev_next:
				headers = [['Live Action previous',
					        'Live Action first/last',
					        'Live Action next',
					        'VFX first/last',
					        'Shot', 'Footage', 'Length', 'Edit',
					        'Edit<br>frames',
					        'Source<br>timecode',
					        'Source<br>frames']]
			else:
				headers = [['Live Action first/last', 'VFX first/last',
					        'Shot', 'Footage', 'Length', 'Edit',
					        'Edit<br>frames', 'Source<br>timecode', 'Source<br>frames']]

		else:
			headers = [['Shot', 'Footage', 'Length', 'Edit', 'Edit<br>frames', 'Source<br>timecode', 'Source<br>frames']]

		for i, edit in enumerate(self.edl):

			if edit.edit_length!=edit.source_length:
				color = '<font color=red>'
				b = '<b>'
			else:
				color = edit.type in ('vfx', 'plate') and '<font color=blue>' or ''
				b = ''

			name = '%s' % edit.name
			if hasattr(edit, 'merge_overrides'):
				# this is vfx, add overridden liveaction name below in grey, if any
				name += '<br><font color=grey><strike>%s' % edit.merge_overrides.name

			line = []
			# ------------------------------------------------------------------
			# add thumbnails <td> comtent

			if thumbnails:
				if config.live_prev_next:
					thumbs = self.get_thumbnails(edit)
					livePrev, live1, live2, liveNext, vfx1, vfx2 = thumbs
					c1 = ''#'<!--'
					c2 = ''#'-->'
					thumb_1 = live1
					thumb_2 = live2.replace('>', ' align=right>')
					line.extend((c1+livePrev + '<br>' + livePrev.split('.')[1]+c2,
						         '<div width=300>' + thumb_1 + ' ' + thumb_2 + '</div>' + \
						          '%s - %s / %s - %s' \
						          % (edit.edit_in, edit.edit_out, edit.edit_in.frame, edit.edit_out.frame),
						         c1+liveNext + '<br>' + liveNext.split('.')[1]+c2,
						         vfx1+' '+vfx2))
				else:
					thumbs = self.get_thumbnails(edit)
					live1, live2, vfx1, vfx2 = thumbs
					live2 = live2.replace('>', ' align=right>')
					vfx2 = vfx2.replace('>', ' align=right>')
					line.append('<div width=300>' + live1 + ' ' + live2 + '</div>')
					line.append('<div width=300>' + vfx1 + ' ' + vfx2 + '</div>')
			# ------------------------------------------------------------------

			# add text data
			line.extend([
		        (color+name),
		        (color+edit['clip_name']),
		        (color+b+'edit: &nbsp &nbsp %s <br>source: %s' % (edit.edit_length, edit.source_length)),
		        (color+'%(edit_in)s <br>%(edit_out)s<br>' % edit),
		        (color+'%s <br>%s<br>' % (edit.edit_in.frame, edit.edit_out.frame - MINUS_ONE())),
		        (color+'%(source_in)s <br>%(source_out)s<br>' % edit),
		        (color+'%s <br>%s<br>' % (edit['source_in'].frame, edit['source_out'].frame - MINUS_ONE()))
		    ])
			lines.append(line)
			del(color, b, name)
		return headers + lines

	def get_thumbnails(self, edit):
		'''Returns html formatted <img src... tags for thumbnails.
		Returns BOTH live action and vfx.'''
		E = edit.get('type'), edit.name, edit.number # debug
		htm = self._img_src
		thumbs = []
		HACK_REPLACE_1 = 'N:/knerten_03/edit/reels/KIK_image_seq_070211/'
		HACK_REPLACE_2 = '/media/SAMSUNG/sync_projects/knerten_03/liveaction/live_action_first_last/'

		liveaction = self.get_one_imseq_liveaction(edit)

		prevFrame = int(edit.edit_in - 1) - EVEN
		nextFrame = int(edit.edit_out) - EVEN

		# liveaction thumbnail
		if liveaction[0]:
			first = liveaction[0].replace(HACK_REPLACE_1, HACK_REPLACE_2)
			last  = liveaction[-1].replace(HACK_REPLACE_1, HACK_REPLACE_2)

			if config.live_prev_next:
				path, num, ext = first.splitnum()
				pad = len(num)
				prev = path + str(prevFrame).zfill(pad) + ext
				nextt = path + str(nextFrame).zfill(pad) + ext

				thumbs.append(htm(prev, True))
				thumbs.extend([htm(first), htm(last)])
				thumbs.append(htm(nextt, True))
			else:
				thumbs.extend([htm(first), htm(last)])
		else:
			if config.live_prev_next:
				thumbs.extend(['',self._img_src_error()+' '+self._img_src_error(),''])
			else:
				thumbs.append(self._img_src_error()+' '+self._img_src_error())

		# vfx thumbnail
		if edit.type in ('vfx', 'plate'):
			imseq  = self.get_one_imseq_plate(edit)
			first, last = imseq[0], imseq[-1]
			if first:
				def _thumb(fullres):
					num = fullres.splitnum()[1]
					name = fullres.parent.parent.stem + '_%s.jpg' % num
					return htm(config.paths.thumbs_plate / name)
				#first, last = imseq[0], imseq[-1]
				first, last = _thumb(imseq[0]), _thumb(imseq[-1])
			else:
				first, last = '', ''
			thumbs.extend((first, last))
		else:
			thumbs.extend(('', ''))

		return thumbs


	def _img_src(self, img, opacity=''):
		'''Build <img src "..."> string.
		Returns error.gif if img is False; "" if img is "" '''
		if opacity:
			opacity = ' style="opacity:0.5;filter:alpha(opacity=50)"'+\
			        'onmouseover="this.style.opacity=1;this.filters.alpha.opacity=100"'+\
			        'onmouseout="this.style.opacity=0.5;this.filters.alpha.opacity=50"'

		if not img or not img.exists():
			return self._img_src_error(img)

		return '<img src="%s" width=144px height=81px%s>' % (img.url, opacity)

	def _img_src_error(self, img=False):
		if img=='':
			return ''
		if img is False:
			img = config.paths.errorIcon
			div = '<div style="text-align: center; vertical-align: middle;'+\
		           'width: 144px; height: 81px">'+\
		           '<img src="%s" width=32px height=32px></div>' % config.paths.errorIcon
			return div
		return img


if __name__ == '__main__':
	from edl.vfx import parseEdl
	tm = time.time()
	edl = parseEdl()
	#edl.shotgun_csv()
	edl.html(thumbnails=True)
	print 'happy in ',round(time.time()-tm, 3),'seconds'