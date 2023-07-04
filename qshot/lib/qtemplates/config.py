import os
import re

_here = os.path.dirname(os.path.abspath(__file__))


class Misc:
	allow_unknown_formatting_keys = True


class Templates:
	def get_full_path(template_filename):
		return os.path.normpath(
			'{}/templates/{}'.format(_here, template_filename)
		)

	template_2020_0 = get_full_path('template_2020_0.yml')
	template_2020_1 = get_full_path('template_2020_1.yml')
	template_2023_0 = get_full_path('template_2023_0.yml')
	template_default = template_2020_0


class Expressions:
	filename = re.compile(r'^([^\\/]+)\.([a-zA-Z0-9]{1,})$', flags=re.MULTILINE)
	filepath = re.compile(r'.+?[\/\\].+?\.[a-zA-Z]{1,}$', flags=re.MULTILINE)