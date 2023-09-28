import re
import qshot
from qshot.lib.helpers import str_safe
import qshot.config.projects
from ..cache import ProjectCache2


class ValidateProject(object):
	def __init__(self, values, lazy=False):
		self.values = values
		self.errors = {}
		self.warnings = []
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

		# Remove empty lists from ERRORS dictionary
		#self.errors = {k: v for k, v in self.errors.items() if v}
		self.valid = len(self.errors) == 0

		text = []
		for key, entries in (
			('errors', self.errors),
			('messages', {'foo': self.warnings})):
			if entries:
				text.append('\n%s' % key.upper())
				for column in sorted(entries.keys()):
					column_messages = entries[column]
					text.extend(column_messages)
		self.text = '\n'.join(text)

	def _add_error(self, key, message):
		self.errors.setdefault(key, [])
		self.errors[key].append(message)

	def validate_code(self, assert_unique=True):
		if not self.values['code']:
			self._add_error('code', "Missing required value 'Code'.")
		else:
			if self.values['code'] != self.values['code'].lower():
				self._add_error('code', "Code can only have lowercase characters.")

			code_safe = str_safe(self.values['code']).lower()
			if assert_unique:
				# Assert code isn't in use
				all_codes =  [pr.code.lower() for pr in ProjectCache2.all()]
				if code_safe in all_codes:
					self._add_error('code', "Code is already used by another project.")

			if code_safe != self.values['code'].lower():
				self._add_error('code', "Code contains illegal characters.")

			if code_safe.isdigit():
				self._add_error('code', "Code cannot start with a number.")

	def validate_name(self):
		"""
		Project `name` is the readable version, and can have any types of
		letters, spaces etc - unlike code, which has much stricter rules.
		We generally use `code` for the nbame of the prioject root folder.
		"""
		# FixMe: Possibly warn about excessive project name length
		if not self.values['name']:
			self._add_error('name', "Missing required value 'Name'.")

	def validate_department(self):
		if not self.values['department']:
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
		if not self._branding_is_for_cattle() and not self.values['brand']:
				self._add_error('brand', "Missing required value 'Brand'.")

	def validate_fps(self):
		if (self.values['project_type'] in qshot.config.projects.HAS_FOOTAGE
			and not self.values['fps']):
			self.warnings.append("Missing required value 'Fps'.")

	def validate_resolution(self):
		if (self.values['project_type'] in qshot.config.projects.HAS_FOOTAGE
			and not self.values['resolution']):
			self._add_error('brand', "Missing required value 'Fps'.")

	def validate_others(self):
		not_so_important = [
		    k for k, v in self.values.items()
		    if k not in ('code', 'name', 'year', 'department', 'agency', 'campaign')
		]
		if self._branding_is_for_cattle():
			not_so_important.append('brand')

		missing = []
		for k in not_so_important:
			if self.values[k] in (None, ''):
				if k == 'tb':
					missing.append('24/7 id')
				else:
					missing.append(k)
		if missing:
			self.warnings.append(
			    'Missing values for %s.\nThese can be set later, but you will'
			    ' not be allowed to start the project until this has been done.'
			    % ', '.join(missing)
			)
			if '24/7 id' in missing:
				self.warnings.append(
				    'Hours will not sync to Tidsnbanken until 24/7 id has been set'
				)

	def _branding_is_for_cattle(self):
		return self.values['project_type'] in ('Feature Film', 'Short Film')



def check_similar_names(name='', code='', minimum_similarity=0.6):
	"""Returns list of existing projects with similar name or code"""
	from difflib import SequenceMatcher

	key = 'name' if name else 'code'
	match_against = name or code

	data = [pr[key] for pr in ProjectCache2.all() if pr[key]]

	ratios = [(x, SequenceMatcher(None, x, match_against).ratio()) for x in data]
	ratios.sort(key=lambda x: x[1], reverse=True)
	return [x[0] for x in ratios if x[1] >= minimum_similarity]