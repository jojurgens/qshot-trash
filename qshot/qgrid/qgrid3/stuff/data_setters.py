def prettyNumberGrouping(item, rowObject, colConfig, rowData):
	value = rowData[colConfig.code] or 0
	result = {
        'value': value,
        'sort': value,
        'display': str(value),
    }
	if colConfig.code=='year':
		# Stupid hack to avoid using this on columns containing years,
		# since that will just look silly
		pass

	elif value==0:
		result['group'] = '0'
		result['groupSort'] = '00000'
	elif value <= 10:
		result['group'] = '1-10'
		result['groupSort'] = '00001'
	elif value <= 100:
		result['group'] = '11-100'
		result['groupSort'] = '00100'
	elif value <= 500:
		result['group'] = '100-500'
		result['groupSort'] = '00500'
	elif value <= 1000:
		result['group'] = '500-1000'
		result['groupSort'] = '01000'
	else:
		result['group'] = '1000+'
		result['groupSort'] = '010001'

	if not value:
		result['display'] = ''
	elif isinstance(value, float):
		result['display'] = '{:.2f}'.format(value)
		if result['display'].endswith('.00'):
			result['display'] = result['display'][:-1]

	return result

# Silly attempt at grouping numbers with ChatGPT. Didn't realise until
# too late that we need ALL the values in the list to use this, whereas
# datasetters only get the current row's value
"""
_GROUP_NUMBER_RANGES = [(1,10), (10,100), (100,200),
						(200,500), (500,1000), (1000,2000)]

_TEST_NUMBERS_TEST = [1,2,5, 15, 30, 80, 90, 105, 150, 170, 250, 350, 400, 600, 800, 1000, 1200, 2211, 2500]

def group_numbers(numbers,
				  ranges=_GROUP_NUMBER_RANGES,
				  min_count=5,
				  exact_range_names = True,
				  print_=False):
	highest_value_in_ranges = max([r for range_tuple in ranges for r in range_tuple])
	def get_range_key(num, ranges):
		for r in ranges:
			if num >= r[0] and num <= r[1]:
				return r
		return (highest_value_in_ranges,)

	def combine_groups(groups, current_range_key, next_range_key, min_count):
		if len(groups[current_range_key]) < min_count:
			groups[next_range_key] += groups[current_range_key]
			del groups[current_range_key]

	def group_numbers(numbers, ranges, min_count):
		groups = {r: [] for r in ranges}  # create dict with range keys
		groups[(highest_value_in_ranges,)] = []  # add key for numbers above the highest range
		for num in numbers:
			range_key = get_range_key(num, ranges)
			groups[range_key].append(num)
		for i in range(len(ranges)-1):
			current_range_key = ranges[i]
			next_range_key = ranges[i+1]
			combine_groups(groups, current_range_key, next_range_key, min_count)
		return groups

	grouped = group_numbers(numbers, ranges, min_count)
	if exact_range_names:
		result = {}
		for r, nums in grouped.items():
			result[(min(nums), max(nums))] = sorted(nums)
		return result
	else:
		return grouped

if __name__=='__main__':
	from pprint import pprint
	pprint(group_numbers(_TEST_NUMBERS_TEST, print_=True, exact_range_names=True))
	pprint(group_numbers(_TEST_NUMBERS_TEST, print_=True, exact_range_names=False))
	_group_numbers_test()
"""
