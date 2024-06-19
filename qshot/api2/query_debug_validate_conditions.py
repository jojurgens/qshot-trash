# **************************************************************************************
# FixMe: Merge `find__sanitize_find_arguments`, `_check_comparision_argument`, `_validate_sub_condition`
# These functions all do pretty much the same!
##from .query_debug import *
import warnings
import qshot
from qshot.qsix import basestring
from qshot import ArgumentError, NULL
from ._base import _REFACTOR
from . import query_condition

def validate_fancyfilters(fancyfilters):# move to find - 3.5filters
	if fancyfilters is None: # pragma: no cover
		return []
	if len(fancyfilters)==3 \
	   and isinstance(fancyfilters[0], basestring) and isinstance(fancyfilters[1], basestring):
		fancyfilters = [fancyfilters]
	if not isinstance(fancyfilters, list): # pragma: no cover
		raise TypeError('fancyfilters argument must be a list')
	return fancyfilters

def validate_fancyfilters(fancyfilters):# move to find - 3.5filters
	if fancyfilters is None: # pragma: no cover
		return []
	if len(fancyfilters)==3 \
	   and isinstance(fancyfilters[0], basestring) and isinstance(fancyfilters[1], basestring):
		fancyfilters = [fancyfilters]
	if not isinstance(fancyfilters, list): # pragma: no cover
		raise TypeError('fancyfilters argument must be a list')
	return fancyfilters
"""
filtered_filters = []
for entry in args['fancyfilters']:
	if not isinstance(entry, (list, tuple)): # FixMe 2018
		raise qshot.exc.FilterError("All members of 'filters' must be lists")

	query_condition._check_comparision_argument(entry[1])

	if len (entry) == 4:
		if  entry[3].get('enable', True):
			# Added ability to pass a dict with config settings - currently just `enable`
			# as an optional fourth element in filter list entry.
			# We need this in Retool, and it might be quite useful in any case
			filtered_filters.append(entry[:3])
	elif not len(entry)==3:
		raise qshot.exc.FilterError("'filters' entry has wrong length")
	else:
		filtered_filters.append(entry)
	args['fancyfilters'] = filtered_filters
"""


def find__sanitize_find_arguments(args):
	# FixMe: Merge `find__sanitize_find_arguments`, `_check_comparision_argument`, `_validate_sub_condition`
	for k, v in args.copy().items():
		if v == -1:
			raise ArgumentError('-1')
		if v != qshot.NULL:
			args[k] = v

	if args['fancyfilters']:
		# f18: fix_un_nested_filters
		#      Fix wrongly formatted single filters - ie ['a','is',1] > [['a','is',1]]
		if (len(args['fancyfilters'])==3
		    and isinstance(args['fancyfilters'][0],basestring)
		    and isinstance(args['fancyfilters'][1],basestring)):
			if _REFACTOR.fix_un_nested_filters:# default True
				args['fancyfilters'] = [args['fancyfilters']]
				qshot.RAISE_HELL('filters should be a list of lists')
			else:
				raise qshot.exc.FilterError('fix_un_nested_filters')

		for entry in args['fancyfilters']:
			if not isinstance(entry, (list, tuple)): # FixMe 2018
				raise qshot.exc.FilterError("All members of 'filters' must be lists")
			if not len(entry)==3:
				raise qshot.exc.FilterError("'filters' entry has wrong length")
			_check_comparision_argument(entry[1])
	return args

def _sanitize_find_arguments_bigger_version_from_find(args):
	for k in ('exclude_omitted', 'master_versions', 'return_old', 'return_new',
              'return2', 'return_query', 'extract_results'):
		# Just ensuring that no old deprecated arguments have snuck in.
		# It's probably safe to remove this now.
		if k in args['kwargs']:
			raise ArgumentError("Deprecated argument: '%s'" % k)

	for k,v in args.copy().items():
		if v == -1:
			raise ArgumentError('-1')
		if v==NULL:
			args.pop(k)

	if args['fancyfilters']:
		# Todo: Merge this with query_condition._check_comparision_argument

		# f18: fix_un_nested_filters
		#      Fix wrongly formatted single filters - ie ['a',IS,1] > [['a',IS,1]]
		if (len(args['fancyfilters'])==3
		    and isinstance(args['fancyfilters'][0], basestring)
		    and isinstance(args['fancyfilters'][1], basestring)):
			if _REFACTOR['fix_un_nested_filters']: # default True
				args['fancyfilters'] = [args['fancyfilters']]
				warnings.warn('filters should be a list of lists')
			else:
				raise qshot.exc.FilterError('fix_un_nested_filters')

		filtered_filters = []
		for entry in args['fancyfilters']:
			if not isinstance(entry, (list, tuple)): # FixMe 2018
				raise qshot.exc.FilterError("All members of 'filters' must be lists")

			_check_comparision_argument(entry[1])

			if len (entry) == 4:
				if  entry[3].get('enable', True):
					# Added ability to pass a dict with config settings - currently just `enable`
					# as an optional fourth element in filter list entry.
					# We need this in Retool, and it might be quite useful in any case
					filtered_filters.append(entry[:3])
			elif not len(entry)==3:
				raise qshot.exc.FilterError("'filters' entry has wrong length")
			else:
				filtered_filters.append(entry)
			args['fancyfilters'] = filtered_filters
	return args

def _check_comparision_argument(
	comparison # type: str
	):
	# FixMe: Merge `find__sanitize_find_arguments`, `_check_comparision_argument`, `_validate_sub_condition`

	# Todo: Merge this with find._sanitize_find_arguments
	# I think this is redundant now. Already done upstairs by query_helpers.cleanup_and_validate_conditions > _validate_sub_condition
	if comparison.startswith('!'):
		#op = op[1:]
		raise qshot.exc.FilterError('Negating operators is disabled for the time being')

	if comparison not in op._operators:
		if comparison in kw._allowed:
			warn = ("Filter operator name: '%s' should be '%s'"
					% (comparison, kw._allowed[comparison]))
			raise qshot.exc.FilterError(warn)
		else:
			print('Valid operators: %s' % ', '.join(op._operators))
			raise qshot.exc.FilterError("Unknown filter operator:  '%s'" % comparison)

	return comparison

def _validate_sub_condition(condition):  # type: (dict) -> dict
	# FixMe: Merge `find__sanitize_find_arguments`, `_check_comparision_argument`, `_validate_sub_condition`
	if isinstance(condition, list):
		for x in condition:
			if (
				isinstance(x, list)
				and isinstance(x[0], basestring)
				and isinstance(x[1], basestring)
			):
				if x[1].startswith('!'):
					#op = op[1:]
					raise qshot.exc.FilterError('Negating operators is disabled for the time being')

				if x[1] not in op._operators:
					print('Valid operators: %s' % ', '.join(op._operators))
					qshot.RAISE_HELL(
						"filter operator is '%s' - must be one of %s"
						% (', '.join(op._operators))
					)
			else:
				_validate_sub_condition(x)
		return