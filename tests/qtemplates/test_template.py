from __future__ import absolute_import
import unittest

import bootstrap
bootstrap.syspath_hacks()

import qtemplates as qtp
import qtemplates.util as util

class TestTemplate(unittest.TestCase):
	def test_get_template(self):
		# assert qtp.get_template(2019)._properties['template_name'] == 'template_2019'
		assert qtp.get_template(2020)._properties['template_name'] == 'template_2020.0'
		assert qtp.get_template(2023)._properties['template_name'] == 'template_2023.0'
		qtp.get_template('template_2023_0.yml')._properties['template_name'] == 'template_2023.0'

		tpl = qtp.get_template()
		assert qtp.get_template(tpl._properties['template_path'])._properties['template_name'] == 'template_2020.0'

		try:
			qtp.get_template('basjen/template_2019.yml')
			raise ArithmeticError('sdoskdjskjdsd')
		except OSError:
			pass

	def test_template_entry(self):
		pairs = [
			('template', ''),
			('type', 'folder'),
			('defaults', {'foo': 'barf'}),
			('template', '{projectdir}/@asset_root_name/{type}/{asset}'),
			('entity_type', 'Asset'),
			('type', 'folder'),
			('doc', "Happy docs")]
		tpentry = qtp.template.TemplateEntry(0, pairs)
		assert tpentry.defaults == {'foo': 'barf'}
		assert tpentry.help(print_=False) == "Happy docs\nTemplate: '{projectdir}/@asset_root_name/{type}/{asset}'"

		pairs2 = pairs[:]
		pairs2.append(
			('template', '{gagag}'))
		tpentry2 = qtp.template.TemplateEntry(1, pairs2)
		assert tpentry2.template_string == '{gagag}' # fixme: this ought to raise an error

	def test_asset(self):
		args = {
		    'asset': 'bergGrocer',
		    'projectname': 'MyMovie',
		    'type': 'char',
		}
		path = qtp._get_value('assetdir', asset='foo', type='char')
		assert path=='asset/char/foo'

		path = qtp._get_value('assetdir', asset='foo', type='char', projectdir='C:/projects')
		assert path=='C:/projects/asset/char/foo'

		path = qtp._get_value('asset_workfile', asset='foo', type='char',
							  step='StEp', projectdir='C:/projects')
		assert path=='C:/projects/asset/char/foo/StEp/dev/foo_StEp.ma'


	def test_default_assetdirs(self):
		template_text = """
foo:
    template: '{projectdir}/FOO/{type}/{asset}'
bar:
    template: '{projectdir}/BAR/{type}/{asset}'

default_assetdirs:
    model:
        - '@foo'
        - '@foo/foofoo'
    rig:
        - '@foo'
        - '@bar/barf/barf/barf/{asset}'
     """.replace('\t', '    ').strip()

		get_value_args = {
			'type': 'bar',
			'asset': 'dog',
			'projectdir': '/movie',
			'template_text': template_text
		}
		assert qtp._get_value('foo', **get_value_args) \
			   == '/movie/FOO/bar/dog'
		assert qtp._get_value('bar', **get_value_args) \
			   == '/movie/BAR/bar/dog'

		assert qtp._get_value('default_assetdirs', step='model', **get_value_args) \
			   == ['/movie/FOO/bar/dog',
				   '/movie/FOO/bar/dog/foofoo']

		assert qtp._get_value('default_assetdirs', step='rig', **get_value_args) \
			   == ['/movie/FOO/bar/dog',
				   '/movie/BAR/bar/dog/barf/barf/barf/dog']

	def test_templatetext_custom_arg(self):
		template_text = """
my_template:
     template: '{projectdir}/assetLibrary/{type}/{asset}'""".replace('\t', '    ')
		path = qtp._get_value('my_template',
							  type = 'bar',
							  asset = 'dog',
							  projectdir = '/KOKO',
							  template_text = template_text)
		assert path == '/KOKO/assetLibrary/bar/dog'

	def test_missing_args__use_defaults(self):
		template_text = """
my_template:
    defaults:
        foo: barf
    template: 'stuff/{foo}/{asset}'""".replace('\t', '    ')
		path = qtp._get_value('my_template',
							  asset = 'dog',
							  template_text = template_text)
		assert path == 'stuff/barf/dog'

	def test_step_overrides(self):
		template_text = """
my_template:
    defaults:
        foo: foo_DEFAULT
	step_overrides:
	    model:
		    foo: foo_MODEL
	    rig:
		    foo: foo_RIG
    template: 'stuff/{foo}/{asset}'""".replace('\t', '    ')

		args = {
			'key': 'my_template',
			'asset': 'dog',
			'template_text': template_text
		}

		# foo passed explicitely
		path = qtp._get_value(foo='FyFy', **args)
		assert path == 'stuff/FyFy/dog'

		# foo not passed, use default value
		path = qtp._get_value(**args)
		assert path == 'stuff/foo_DEFAULT/dog'

		# foo not passed, use step specific default
		path = qtp._get_value(step='model', **args)
		assert path == 'stuff/foo_MODEL/dog'

		# adn again
		path = qtp._get_value(step='rig', **args)
		assert path == 'stuff/foo_RIG/dog'

		# and so on
		assert qtp._get_value(step='someOtherStep', **args) \
			   == 'stuff/foo_DEFAULT/dog'

		assert qtp._get_value(foo='PartyTime', step='rig', **args) \
			   == 'stuff/PartyTime/dog'

	def test_resolve_links(self):
		template_text = """
country:
    template: '{country}'
city:
    template: '{city}/@country'
street:
    template: '{street} {house_number}/@city'
address:
    template: '{company}/@street'
    """.replace('\t', '    ')
		path = qtp._get_value('address',
		                     country = 'Norway',
		                     city = 'Oslo',
		                     street = 'Maridalsveien',
		                     house_number = 87,
		                     company='Qvisten Animation',
		                     template_text=template_text,
							 custom_template = True)
		assert path == 'Qvisten Animation/Maridalsveien 87/Oslo/Norway'

	def test_file_ext(self):
		template_text = """
filetype_defaults:
    template: hackball
    foo:
        default: xyz
        some_other_step: zYxz
foo:
    template: 'folder/file.{ext}'
""".replace('\t', '    ')

		self.assertEqual(
			'folder/file.xyz',
			qtp._get_value('foo', template_text=template_text).str
		)
		self.assertEqual(
			'folder/file.zYxz',
			qtp._get_value('foo', step='some_other_step', template_text=template_text).str
		)



if __name__=='__main__':
	unittest.main()