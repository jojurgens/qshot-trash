import os
import re


_here = os.path.dirname(os.path.abspath(__file__))
def _get_full_template_path(template_filename):
	return os.path.normpath(
		'{}/templates/{}'.format(_here, template_filename)
	)


class Misc:
	allow_unknown_formatting_keys = True


class Templates:
	template_2020_0 = _get_full_template_path('template_2020_0.yml')
	template_2023_0 = _get_full_template_path('template_2023_0.yml')
	template_default = template_2020_0


class Expressions:
	filename = re.compile(r'^([^\\/]+)\.([a-zA-Z0-9<>\[\]#]{2,})$', flags=re.MULTILINE)
	filepath = re.compile(r'.+?[\/\\].+?\.[a-zA-Z0-9<>\[\]#]{2,}$', flags=re.MULTILINE)

UNC_MAPPING = {
	'/qfile02/':                          'N:/',
	'/qfile02.qvisten.no/':               'N:/',
	'/storage/film':                      'N:/',
	'/storage.qvisten.no/film':           'N:/',
	'/storage/':                          'N:/',
	'/storage.qvisten.no/':               'N:/',
	'/storage01/commercial/':             'P:/',
	'/storage01.qvisten.no/commercial/':  'P:/',
	'/storage01/contractors/':            'K:/',
	'/storage01.qvisten.no/contractors/': 'K:/'
}

_UNC_MAPPING_REGEX = {}
for k in UNC_MAPPING:
	_UNC_MAPPING_REGEX[k] = re.compile(re.escape(k), re.IGNORECASE)