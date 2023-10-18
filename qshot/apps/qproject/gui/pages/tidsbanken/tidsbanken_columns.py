import qshot
from qshot import qgrid
from qshot.sql.schema import SCHEMA
from qshot.gui.widgets import value_widgets2
##from qshot.qt.color import Color2




class ColumnConfig(qgrid.columns.ColumnConfig3):
	#def getColumnsData(self):
	#	return [
	def __init__(self, project, gridConfig):
		self._columns_config = [
            ('id',                   '',                      'id',     False,  {'hidden': True}),
            ('AktivitetsId',         'Aktivitets\nId',        'int',    False,  {'hidden': True}),
            ('AktivitetsJobbNr',     'Aktivitets\nJobbNr',    'str',    False,  {'hidden': True}),
            ('AktivitetsNavn',       'Aktivitets\nNavn',      'str',    False,  {'hidden': False}),
            ('AktivitetsNr',         'Aktivitets\nNr',        'int',    False,  {'hidden': True}),
            ('AktivitetsOppgaveNr',  'Aktivitets\nOppgaveNr', 'str',    False,  {'hidden': True}),
            ('AnsattEpostAdresse',   'Ansatt\nEpostAdresse',  'str',    False,  {'hidden': True}),
            ('AnsattFornavn',        'Ansatt\nFornavn',       'str',    False,  {'hidden': False}),
            ('AnsattEtternavn',      'Ansatt\nEtternavn',     'str',    False,  {'hidden': True}),
            ('AnsattIdentifikator',  'Ansatt\nIdentifikator', 'str',    False,  {'hidden': True}),
            ('AnsattRessursID',      'Ansatt\nRessursID',     'str',    False,  {'hidden': True}),
            ('Ansattnummer',         'Ansatt\nnummer',        'int',    False,  {'hidden': False}),
            ('AvdelingID',           'Avdeling\nID',          'str',    False,  {'hidden': True}),
            ('Avsnitt',              'Avsnitt',               'str',    False,  {'hidden': False}),
            ('Dato',                 'Dato',                  'str',    False,  {'hidden': True}),
            ('Element1',             'Element1',              'str',    False,  {'hidden': False}),
            ('DatoTekst',            'Dato',                  'str',    False,  {'hidden': False}),
            ('EndretDato',           'Endret\nDato',          'str',    False,  {'hidden': False}),
            ('Jobbnr',               'Jobb\nnr',              'str',    False,  {'hidden': True}),
            ('Notat',                'Notat',                 'str',    False,  {'hidden': False}),
            ('Oppgavenr',            'Oppgave\nnr',           'str',    False,  {'hidden': True}),
            ('OpprettetDato',        'Opprettet\nDato',       'str',    False,  {'hidden': True}),
            ('Tm_Stemple',           'Tm\nStemple',           'float',  False,  {'hidden': False}),
            ('Tm_Virke',             'Tm\nVirke',             'float',  False,  {'hidden': False}),
        ]
##
##    def getSettingsData(self):
##        return {
		self.args = {
            'defaultColumnWidths': {
                'AktivitetsJobbNr': 57,
                'AktivitetsNavn': 189,
                'AktivitetsNr': 68,
                'AktivitetsOppgaveNr': 75,
                'AnsattEpostAdresse': 83,
                'AnsattFornavn': 57,
                'AnsattIdentifikator': 71,
                'AnsattRessursID': 66,
                'Ansattnummer': 54,
                'Dato': 71,
                'EndretDato': 57,
                'OpprettetDato': 71,
                'Tm_Stemple': 62,
                'Tm_Virke': 35
            }
        }
		self.do_that_thing()


class __ColumnConfig_OLD_SUCKER(qgrid.columns.ColumnConfig3):

	_default_columns_settings = {
        'order': [
            'prosjekt_id',
            'prosjekt_navn',
            'prosjektlinje_id',
            'prosjektlinje_navn',
            'aktivitet_id',
            'aktivitet_navn',
            'ansatt_id',
            'ansatt_navn',
            'date',
            'timer',
            'tillegg',

            '_qs_project',
            'taskgroup_id',
            '_qs_taskgroup',
            'taskwork_id',
            '_qs_taskwork',
            'user_id',
            '_qs_user',
            'task_id',

            'code',
            'complete_key',
            'created_at',
            'created_by_str',
            'id',
            'key',
            'updated_at',
            'updated_by_str',
            ],
        'labels': {
            '_qs_project'          : 'Qshot\nProject',
            '_qs_taskgroup'        : 'Qshot\nActivity',
            '_qs_taskwork'         : 'Qshot\nTimeLog',
            '_qs_user'             : 'Qshot\nUser',
            'aktivitet_id'         : 'TB Aktivitet\nId',
            'aktivitet_navn'       : 'TB Aktivitet\nNavn',
            'ansatt_id'            : 'TB Ansatt\nId',
            'ansatt_navn'          : 'TB Ansatt\nNavn',
            #'code'                 : '\n',
            'complete_key'         : 'Complete\nKey',
            'created_at'           : 'Created\nOn',
            'created_by_str'       : 'Created\nBy',
            #'date'                 : '\n',
            #'id'                   : '\n',
            #'key'                  : '\n',
            'prosjekt_id'          : 'TB Prosjekt\nId',
            'prosjekt_navn'        : 'TB Prosjekt\nNavn',
            'prosjektlinje_id'     : 'TB PrLinje\nId',
            'prosjektlinje_navn'   : 'TB PrLinje\nNavn',
            'task_id'              : 'Task\nId',
            'taskgroup_id'         : 'TaskGroup\nId',
            'taskwork_id'          : 'TaskWork\nId',
            #'tillegg'              : '\n',
            #'timer'                : '\n',
            'updated_at'           : 'Updated\nOn',
            'updated_by_str'       : 'Updated\nBy',
            'user_id'              : 'User\nId',
            },
        'hidden': [
            '_qs_project',
            '_qs_taskgroup',
            #'_qs_taskwork',
            '_qs_user',
            '_thumbnail',
            'aktivitet_id',
            #'aktivitet_navn',
            'ansatt_id',
            #'ansatt_navn',
            #'code',
            'complete_key',
            #'created_at',
            'created_by_str',
            #'date',
            'id',
            'key',
            'prosjekt_id',
            #'prosjekt_navn',
            'prosjektlinje_id',
            #'prosjektlinje_navn',
            'task_id',
            'taskgroup_id',
            'taskwork_id',
            #'tillegg',
            #'timer',
            'updated_at',
            'updated_by_str',
            'user_id'
            ],

        'widths': {
            '_qs_project': 60,
            '_qs_taskgroup': 252,
            '_qs_taskwork': 35,
            '_qs_user': 140,
            'aktivitet_id': 66,
            'aktivitet_navn': 103,
            'ansatt_id': 51,
            'ansatt_navn': 155,
            'code': 466,
            'complete_key': 35,
            'date': 60,
            'id': 60,
            'key': 221,
            'prosjekt_id': 63,
            'prosjekt_navn': 158,
            'prosjektlinje_id': 60,
            'prosjektlinje_navn': 144,
            'task_id': 60,
            'taskgroup_id': 60,
            'tillegg': 60,
            'timer': 60,
            'updated_at': 116,
            'user_id': 37
            },
        'audit': [
            'id', 'fm', 'aktivitet_id', 'ansatt_id', 'complete_key',
            'code', 'id', 'prosjekt_id', 'prosjektlinje_id',
            'task_id', 'taskgroup_id', 'taskwork_id',
            ],
        #'delegates': {'code': CodeDelegate},
        #'editable': ['description']
    }

	def __init__(self, project, gridConfig):
		self.schema = SCHEMA[self.table.__tablename__]
		super(ColumnConfig, self).__init__(project, gridConfig)

	def getColumnsData(self):
		docstrings = {}
		for colname, col in self.table.columns().items():
			docstrings[colname] = col.doc

		settings = self._default_columns_settings
		labels   = settings.get('labels', {})
		editable = settings.get('editable', [])
		order    = settings.get('order', [])[:]
		widths   = settings.get('widths', {})
		hidden   = settings.get('hidden', [])

		# Add the rest of the columns
		for k in sorted(self.schema.keys()):
			if k not in order:
				order.append(k)
				# No! why hiding new columns? It results in the exact opposite
				# of the `hidden` entry in _default_columns_settings
				##hidden.append(k)

		datatypes = {
            'Boolean':  'bool',
            'DateTime': 'datetime',
            'Date': 'datetime',
            'Integer':  'int',
            'Float':  'int',
            'String':   'str',
            'Unicode':  'str',
            'VARCHAR':  'str'
        }
		columnConfig = []
		for colname in order:
			if colname not in self.schema:
				# The column has probably been deleted since last time prefs were saved
				continue
			if colname=='retired':
				continue

			colschema = self.schema[colname]
			if colschema['type']=='RelationshipProperty':
				continue

			label = labels.get(colname)
			if not label:
				label = self.get_nicename(colname)

			audit = colname in settings.get('audit', {}) or colname in (
                'created_by_str', 'updated_by_str', 'created_by_id',
                'updated_by_id', 'created_at', 'updated_at',
            )

			entry = self._create_column_entry(
                code          = colname,
                name          = label,
                hidden        = colname in hidden or audit,
                width         = widths.get(colname, 60),
                datatype      = datatypes[colschema['type']],
                editable      = editable==[] or colname in editable, # stupid
                headerToolTip = docstrings.get(colname, ''),
                columnGroup   = 'Auditing' if audit else None,
                cellDelegateClass = settings.get('delegates', {}).get(colname)
            )
			if colname=='version':
				entry.update({
                    'showMenuOnSingleClick': True,
                    'showMenuOnSingleClickWhenMultipleSelected': True,
                    'cellContextMenu': value_widgets2.SimpleCellValueMenu,
                    'cellContextMenuArgs': {'values':  [0, 1, 2, 3]}
                })
			columnConfig.append(entry)
		return columnConfig

	def getSettingsData(self):
		return {}
