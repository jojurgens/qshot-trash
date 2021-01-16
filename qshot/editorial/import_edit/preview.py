from __future__ import print_function as _print_function
import pprint

import qshot
from qshot import Path, sdict
from app import ImportEdl, Importer, _DEFAULTS
from qshot.editorial.import_edit.support import _extract_shotdata
from qshot.lib.edl import EDL as edl
from qshot.sql.model import Activity


class ChangeList(object):
	def __init__(self, app, importer, dry_run=False, **data):
		self.importer = importer
		self.dry_run = dry_run
		self.data = data
		self.app = app
		isinstance(app, ImportEdl)

		self.data.update({
			'qshot_version': qshot.__version__,
			'qshot_user':    qshot.LoggedInUser.name,
			'shots_after':   _extract_shotdata(importer.shots),
			'shots_new':     [{'code':x.code,
				               'id': x.id} for x in importer.shots_new],
			'changes':       importer.changes.values(),
			'messages':      importer.messages,
			'paths':         importer.paths.serialize(),
			'cutlist':       importer.cuts.serialize()
		})

	def _repr_html_(self):
		imp = self.importer
		html = '<h3>Created %i shots</h3>' % len(imp.shots_new)
		html += qshot._ipython.entitylist(('code','id','project_id','sequence_id','cut_duration'),
				                          imp.shots_new)
		html += '<h3>Created %i versions</h3>' % len(imp.versions_new)
		html += qshot._ipython.entitylist(('code','id','shot_id','path_base'),
				                          imp.versions_new)
		return html

	def __save_pickle(self, f=''): # not in use
		if not f:
			f = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\editorial\savepoint\%s\%s_{0}.pcl'
					 % (self.importer._projectname, self.importer._seqname))\
				.append_date(now=True)
		else:
			f = Path(f)
		pickle_cutlist, pickle_data = None, None

		try:
			picklefile_cutlist = Path(f.format('cutlist'))
			picklefile_cutlist.write(self.importer.cuts, pickle=True)
			pickle_cutlist = picklefile_cutlist.read(pickle=True)
		except Exception as err1:
			print('pickle error %s %s' % (repr(err1), picklefile_cutlist))

		try:
			picklefile_data = Path(f.format('data'))
			picklefile_data.write(self.data, pickle=True)
			pickle_data = picklefile_data.read(pickle=True)
		except Exception as err2:
			print('pickle error %s %s' % (repr(err2), picklefile_cutlist))

		text = 'import datetime\nfrom qshot import Path\n\n'+pprint.pformat(self.data)
		prettyprinted = Path(f.replace('.pcl','.py').replace('_{0}','')).write(text)

		self.picklefile_cutlist, self.picklefile_data, self.prettyprinted \
			= picklefile_cutlist, picklefile_data, prettyprinted


class _ChangePreview(sdict):
	"""Preview changes that will be made in Jupyter (I think)"""
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, app, importer, project, sequence, shots,
	             show_properties=False, show_shots=True,
				 auto_rename_shots=_DEFAULTS.auto_rename_shots):
		self.app = app
		self._importer = importer
		self._options = {
		    'show_properties': show_properties,
		    'show_shots': show_shots}
		isinstance(app, ImportEdl)
		isinstance(importer, Importer)
		imp = importer
		cuts = imp.cuts#edl.EditList(imp.paths['edl'])
		#if self.cut_range:
		#	cuts = cuts[self.cut_range[0]:self.cut_range[1]]

		self.import_edl   = imp.paths['edl']
		self.import_movie = imp.paths['movie']

		if not shots:
			self.existing_shots = []
			self.create_shots_count = len(cuts)
		else:
			self.existing_shots = shots.values()
			self.create_shots_count = len(cuts) - len(shots)
		self.existing_sequence = sequence
		self.create_sequence = imp._seqname if sequence is None else False

		if auto_rename_shots:
			imp._set_shotnames(cuts)
		else:
			imp.matches = imp._match_cuts_to_shots()

		create_shots = []
		for c in cuts:
			if c.CODE not in shots:
				#create_shots.append('%s - <tt>%s - %s</tt> (%i frames)' % (c.CODE, c.edit_in, c.edit_out, c.edit_length))
				create_shots.append(c)

		self.create_shots = edl.EditList(create_shots)#._repr_html_()
		self.get_edit_changes(shots, cuts)

	def _repr_html_(self):
		import jinja2
		html = ''
		if self._options['show_properties']:
			rows = []
			for k,v in self.__dict__.items():
				if k.startswith('_'):
					continue
				elif k=='create_shots':
					if len(self.create_shots) == 0:
						rows.append((k,'[]'))
				elif hasattr(v, '_repr_object'):
					rows.append((k, v._repr_object(True)))
				else:
					rows.append((k,v))

			env = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
			html += env.render(rows=rows)

		if self._options['show_shots']:
			#html += '<br><h3>Create Shots</h3>'
			html += '<b>New Shots</b>'
			html += self.create_shots._repr_html_()
			if self.edit_changes:
				html += '<b>Changed Shots</b>'
				html += self.edit_changes._repr_html_()

		return html

	def get_edit_changes(self, shots, cuts):
		changes = {}
		for c in cuts:
			if c.CODE in shots:
				s = sdict(shots[c.CODE].extract())
				x =  self._importer._apply_cutdata_to_shot(s, c, preview=True)
				if x:
					changes[c.CODE] = x
		if changes:
			self.edit_changes = self.make_table(changes)
		else:
			self.edit_changes = None

	def make_table(self, changes):
		class Changes(object):
			def _repr_html_(self):
				change_table = []
				columns = ['shot','edit_in','edit_out','cut_in','cut_out','length']

				for shotname in sorted(changes.keys()):
					change = changes[shotname]
					entry = [shotname]
					for key in columns[1:]:
						if key not in change:
							entry.append('')
						elif change[key][0] != change[key][1]:
							#entry.append(('%i <span class="glyphicon glyphicon-arrow-right"></span> %i' % (change[key][0], change[key][1])))
							entry.append(('%i > %i' % (change[key][0], change[key][1])))
						else:
							entry.append('<font color=grey>unchanged: %s</font>'% change[key][0])
					change_table.append(entry)

				import jinja2
				html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
				html = html.render(headers=columns, rows=change_table)
				return html
		return Changes()


class Html(object):
	def __init__(self, app):
		self._app = app

	@property
	def shots(self):
		"""Pretty print a html list of changes that will be made"""
		##project, sequence, shots = \
		##    self.importer._get_database_records(auto_create=False, print_=False)
		return self._app.preview()._repr_html_()

	def changes(self):
		"""Pretty print a html list of changes that have been made"""
		text = []
		for code, ch in app.importer.changes.items():
			entry = [code]
			entry.append(('  CREATED shot %s' if ch['create_shot']
						  else 'Updated shot %s') % ch['shot']['id'])

			entry.append(('  CREATED version %s (%s)' if ch['create_version']
						  else 'Updated version %s (%s)') % (ch['version']['code'], ch['version']['id']))
			text.append('\n'.join(entry))
			text.append('-' * 60)
		print('\n'.join(text))

	def changecount(self):
		text = []
		changes = {
			'create_shots': [],
			'update_shots': [],
			'create_versions': [],
			'update_versions': [],
		}
		for code, ch in self._app.importer.changes.items():
			if ch['create_shot']:
				changes['create_shots'].append(ch['shot'])
			else:
				changes['update_shots'].append(ch['shot'])
			if ch['create_version']:
				changes['create_versions'].append(ch['version'])
			else:
				changes['update_versions'].append(ch['version'])
		print('Created %i shots' % len(changes['create_shots']))
		print('Updated %i shots' % len(changes['update_shots']))
		print('Created %i versions' % len(changes['create_versions']))
		print('Updated %i versions' % len(changes['update_versions']))

	@property
	def cuts(self):
		return self._app.cuts._repr_html_()

	@property
	def paths(self):
		return self._app.paths._repr_html_()
