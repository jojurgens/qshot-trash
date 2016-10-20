import fnmatch

def refresh(self):
	show_start_date = self.show_start_date.isChecked()
	show_due_date = self.show_due_date.isChecked()
	show_duration = self.show_duration.isChecked()
	show_status = self.show_status.isChecked()
	show_user = self.show_user.isChecked()
	text = self.f_text.text()
	if text:
		from qshot.api.scratch import expand_shotname
		text = expand_shotname(text.replace('*','%'))
		text = text.replace('%','*')

	data = self.data[:]
	filtered = []
	for row in self.data:
		if text:
			if not any([fnmatch.fnmatch(str(row[x]), '*'+text.lower()+'*') \
			            for x in ('qshot_task_name','old_value','new_value')]):
				continue
		if row['db_key']=='start_date' and show_start_date:
			filtered.append(row)
		elif row['db_key']=='due_date' and show_due_date:
			filtered.append(row)
		elif row['db_key']=='status' and show_status:
			filtered.append(row)
		elif row['db_key']=='users' and show_user:
			filtered.append(row)
		elif row['db_key']=='duration' and show_duration:
			filtered.append(row)

	self.grid.updateView(filtered)