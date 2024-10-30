import re
import qshot
from qshot.lib.helpers import strip_silly
import qshot.config.projects

if __name__=='__main__':
	import qshot.api.project.validate as this
	values = {
		'name': 'MyHappyMovie!',
		'code': 'myhappymovie!',
		'path_root': 'Q:/{brand}/{year}_myhappymovie!',
		'path_unc': '//storage.qvisten.no/reklamefilm/{brand}/{year}_myhappymovie!',
		'project_type': 'Commercial',
	}
	result = this.ValidateProject(values)
	result.errors
	result.warnings

from ..cache import ProjectCache
from .. import validators


def str_safe(text, replace='_', allow='_.', scandinavian=False):
	'''Return string with all evil characters removed. Allows azAZ_.09'''
	import string
	safe_chars = string.ascii_letters + string.digits + allow

	for bof in (', ', ' - ', '. ', '; ', ': '):
		text = text.replace(bof, replace+replace)
	text = text.strip().replace('  ', replace)

	text = strip_silly(text, scandinavian=scandinavian)
	safe_text = []
	for c in text:
		if c in safe_chars:
			safe_text.append(c)
		else:
			safe_text.append(replace)

	# py25 only?
	# text=''.join([char if char in safe_chars else replace for char in text])
	safe_text = ''.join(safe_text)
	safe_text = safe_text.replace('__','_')
	return safe_text


class ValidateProject(object):
	""" ::
        >>> result = ValidateProject(values)
        >>> result.warnings
        ['Missing 24/7 id. Hours will not sync to Tidsbanken until 24/7 id has been '
         'set',
         'Missing values for fps, resolution. These can be set later, but in some '
         'cases, you will not be allowed to start the project until this has been '
         'done.']

        >>> result.errors
        {'code': ['Code contains illegal characters.'],
         'department': ["Missing required value 'Department'."],
         'status': ["Missing required value 'Status'"],
         'year': ["Missing required value 'Year'."]}

		>>> result.warnings
        ['Missing 24/7 id. Hours will not sync to Tidsbanken until 24/7 id has been set',
         'Missing values for fps, resolution. These can be set later, but in some '
         'cases, you will not be allowed to start the project until this has been done.']

        >>> values.update({
        ...    'code': 'foo',
        ...    'department': 'MegasBooBoo',
        ...    'status': 'In Progress',
        ...    'year': 'Nineteen Eighty Four'
        ... })
        >>> result2 = ValidateProject(values)
        >>> result2.errors
        {'year': ['Invalid year.']}
	"""

	def __init__(self, values, lazy=False):
		self.values = values
		self.errors = {}
		self.warnings = []
		self.minor_problems = []
		self.valid = None
		self.text = ''
		if not lazy:
			self.validate()

	def validate(self, validate_code=True, validate_name=True, assert_unique=True, ):
		if validate_code:
			self.validate_code(assert_unique)
		if validate_name:
			# running the name and code validators usually doesn't nmake sense
			# AFTER the project has been created
			self.validate_name()

		self.validate_department()
		self.validate_year()
		self.validate_brand()
		self.validate_fps()
		self.validate_resolution()
		self.validate_others()

		# FIXME: Also run validate.validate_columns_exist(), validate.validate_types(), validate.unknown_columns()

		# Remove empty lists from ERRORS dict
		#self.errors = {k: v for k, v in self.errors.items() if v}
		self.valid = len(self.errors) == 0

		text = []
		for key, entries in (
			('errors', self.errors),
			('messages', {'foo': self.warnings})):
			if entries:
				#text.append('\n%s' % key.upper())
				for column in sorted(entries.keys()):
					column_messages = entries[column]
					text.extend(column_messages)
		#if text[0] == '\nMESSAGES':
		#	text.pop(0) # not sure where this is from
		self.text = '\n'.join(text)


	def _add_error(self, key, message):
		self.errors.setdefault(key, [])
		self.errors[key].append(message)

	def validate_code(self, assert_unique=True):
		# FixMe: Parts of this can be replaced with validate_code
		if not self.values['code']:
			self._add_error('code', "Missing required value 'Code'.")
		else:
			if self.values['code'] != self.values['code'].lower():
				self._add_error('code', "Code can only have lowercase characters.")

			code_safe = str_safe(self.values['code']).lower()
			if assert_unique:
				# Assert code isn't in use
				all_codes =  [pr.code.lower() for pr in ProjectCache.all()]
				if code_safe in all_codes:
					self._add_error('code', "Code is already used by another project.")

			if code_safe != self.values['code'].lower():
				self._add_error('code', "Code contains illegal characters.")

			if code_safe[0].isdigit():
				self._add_error('code', "Code cannot start with a number.")

	def validate_name(self):
		"""
		Project `name` is the readable version, and can have any types of
		letters, spaces etc - unlike code, which has much stricter rules.
		We generally use `code` for the name of the project root folder.
		"""
		# FixMe: Possibly warn about excessive project name length
		if not self.values.get('name'):
			self._add_error('name', "Missing required value 'Name'.")

	def validate_department(self):
		if not self.values.get('department'):
			self._add_error('department', "Missing required value 'Department'.")

	def validate_year(self):
		if not self.values.get('year'):
			self._add_error('year', "Missing required value 'Year'.")
		else:
			regex = r"^(19|20)\d{2}$"
			happy = re.match(regex, str(self.values['year']))
			if not happy:
				self._add_error('year', "Invalid year.")

	def validate_brand(self):
		"""Brand is required, unnless the project is a feature or short"""
		if self._requires_brand() and not self.values.get('brand'):
			self._add_error('brand', "Missing required value 'Brand'.")

	def validate_fps(self, key='fps'):
		if not self.values.get('fps') and (
			self.values.get('project_type') in qshot.config.projects.HAS_FOOTAGE #  ['c', 'Feature Film', 'Short Film', 'Music Video', 'Tv Series']
			or self.values.get('technique')
			in ('3d', '2d Digital', '2d Hand Drawn', 'Stop Motion')
		):
			self.minor_problems.append(key)

	def validate_resolution(self):
		self.validate_fps('resolution')

	def validate_others(self):
		if not self.values.get('project_type'):
			self._add_error('project_type', "Missing required value 'Project Type'")
		if not self.values.get('status'):
			self._add_error('status', "Missing required value 'Status'")

		#for k in ('status', ):
		#	self.minor_problems.append(k)

		if not self.values.get('tb'):
			self.warnings.append(
			    'Missing 24/7 id. Hours will not sync to Tidsbanken until 24/7 id has been set'
			)
		if self.minor_problems:
			single = len(self.minor_problems)==1
			self.warnings.append(
			    'Missing values for {missing}. {this_these} can be set later,'
			    ' but in some cases, you will not be allowed to start the project until'
			    ' {it_this} has been done.'.format(
			        missing = ', '.join(self.minor_problems),
			        this_these = 'This ' if single else 'These',
					it_this = 'it' if single else 'this'
				)
			)

##		missing = []
##		for k in []:
##			if self.values[k] in (None, ''):
##				if k == 'tb':
##					missing.append('24/7 id')
##				else:
##					missing.append(k)
##		if missing:
##			self.warnings.append(
##			    'Missing values for %s.\nThese can be set later, but you will'
##			    ' not be allowed to start the project until this has been done.'
##			    % ', '.join(missing)
##			)
##			if '24/7 id' in missing:
##				self.warnings.append(
##				    'Hours will not sync to Tidsnbanken until 24/7 id has been set'
##				)

	def _requires_brand(self):
		if (self.values.get('project_type') in ('Feature Film', 'Short Film')
			or not self.values.get('has_server_folder')):
			return False
		else:
			return True

def check_similar_names(name='', code='', minimum_similarity=0.6):
	"""Returns list of existing projects with similar name or code"""
	from difflib import SequenceMatcher

	key = 'name' if name else 'code'
	match_against = name or code

	data = [pr[key] for pr in ProjectCache.all() if pr[key]]

	ratios = [(x, SequenceMatcher(None, x, match_against).ratio()) for x in data]
	ratios.sort(key=lambda x: x[1], reverse=True)
	return [x[0] for x in ratios if x[1] >= minimum_similarity]
