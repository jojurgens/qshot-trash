import pprint

import qshot
from qshot import Path, sdict
from app import ImportEdlApp, Importer
from qshot.editorial.import_edit.support import _extract_shotdata
from qshot.lib.edl import EDL as edl
from qshot.sql.model import Activity


class ChangeList(object):
	def __init__(self, app, importer, dry_run=False, **data):
		self.importer = importer
		self.dry_run = dry_run
		self.data = data
		self.app = app
		isinstance(app, ImportEdlApp)

		self.data.update({
			'qshot_version': qshot.__detailed_version__,
			'qshot_user':    qshot.LoggedInUser.name,
			'shots_after':   _extract_shotdata(importer.shots),
			'shots_new':     [{'code':x.code,
				               'id': x.id} for x in importer.shots_new],
			'changes':       importer.changes,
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


	def save_pickle(self, f=''):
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
			print 'pickle error', repr(err1), picklefile_cutlist

		try:
			picklefile_data = Path(f.format('data'))
			picklefile_data.write(self.data, pickle=True)
			pickle_data = picklefile_data.read(pickle=True)
		except Exception as err2:
			print 'pickle error', repr(err2), picklefile_cutlist

		text = 'import datetime\nfrom qshot import Path\n\n'+pprint.pformat(self.data)
		prettyprinted = Path(f.replace('.pcl','.py').replace('_{0}','')).write(text)

		self.picklefile_cutlist, self.picklefile_data, self.prettyprinted \
			= picklefile_cutlist, picklefile_data, prettyprinted


	def save_activity(self):
		shot = self.importer.all_shots[0]
		seq = self.importer.sequence
		activity = Activity(("Imported sequence '%s' into project '%s'"
				             % (seq.code, shot.projectname)),
				            name          = 'Import Shots',
				            project_id    = shot.project_id,
				            projectname   = shot.projectname,
				            entity_type   = 'Sequence',
				            entity_code   = seq.code,
				            entity_id     = seq.id,
				            sequence_id   = seq.id,
				            sequence_code = seq.code,
				            text = ("Imported %i shots from %s"
				                    % (len(self.data['shots_new']),
				                       self.data['paths']['edl'])),
				            data = self.data)
		if not self.dry_run:
			activity.add_to_session()
			activity.commit()
		self.activities = activity


class _ChangePreview(sdict):
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, app, importer, project, sequence, shots):
		self.app = app
		self._importer = importer
		isinstance(app, ImportEdlApp)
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

		imp._set_shotnames(cuts, imp._seqname)
		create_shots = []
		for c in cuts:
			if c.CODE not in shots:
				#create_shots.append('%s - <tt>%s - %s</tt> (%i frames)' % (c.CODE, c.edit_in, c.edit_out, c.edit_length))
				create_shots.append(c)
		self.create_shots = edl.EditList(create_shots)#._repr_html_()

		self.get_edit_changes(shots, cuts)


	def _repr_html_(self):
		import jinja2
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

		html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
		html = html.render(rows=rows)

		html += '<br><h3>Create Shots</h3>'
		html += self.create_shots._repr_html_()

		return html

	def get_edit_changes(self, shots, cuts):
		changes = {}
		for c in cuts:
			if c.CODE in shots:
				s = sdict(shots[c.CODE].extract())
				x =  self._importer._apply_cutdata_to_shot(s, c)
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
				for shotname, change in changes.items():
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

	@property
	def changes(self):
		"""Pretty print a html list of changes that will be made"""
		##project, sequence, shots = \
		##    self.importer._get_database_records(auto_create=False, print_=False)
		changes = self._app.preview()
		if changes.edit_changes:
			return changes.edit_changes._repr_html_()
		else:
			return 'No changes. This may be because no shots exist yet'

	@property
	def cuts(self):
		return self._app.cuts._repr_html_()

	@property
	def paths(self):
		return self._app.paths._repr_html_()
