import qshot
from .schema import SCHEMA

def set_cached_name_attrs(record, cached_name_column, new_value, update_tasks=True):
	"""
	When `code` is changed on `Project`, `Sequence` or `Shot` records, update

	Args:
	 `record`: the record whose code attribute has been changed.
	 `cached_name_column`: the name of the attribute that needs to be updated on all related records.
	 `new_value`: the new value for the 'code' attribute of the record.
	 `update_tasks`: whether or not to update the 'code' attribute of tasks related to the record.
	"""
	old_value = record.code

	if old_value is None:
		# The code attribute hasn't actually been set yet on the record, so
		# there's nothing to do here.
		return

	# Get the schema for the table that the record belongs to.
	this_table_schema = SCHEMA[record.__tablename__]

	# Find all relationship attributes for the table.
	relationship_attrs = [attr for attr in this_table_schema.values()
                          if attr['relationship']
                          and attr['name'] not in ('created_by', 'updated_by')]

	# Loop over all relationship attributes for the table.
	for relationship_attr in relationship_attrs:
		# Get the schema for the table on the other side of the relationship.
		other_table_schema = SCHEMA[relationship_attr['relationship']['other_side']]

		# Check if the cached name column exists on the other table's schema.
		if cached_name_column in other_table_schema.keys():
			# Loop over all related records.
			for related_record in record[relationship_attr['name']]:
				# Get the current value of the cached name attribute on the related record.
				related_record_cached_name = getattr(related_record, cached_name_column)

				# If the cached name attribute on the related record doesn't match the new value, update it.
				if related_record_cached_name != new_value:
					setattr(related_record, cached_name_column, new_value)

	# If `update_tasks` is True, update the code attribute on all tasks related to the record.
	if update_tasks:
		for task in record.tasks:
			if task.code.startswith(old_value + '_'):
				task.code = task.code.replace(old_value + '_', new_value + '_')