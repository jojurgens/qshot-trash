import datetime as dt
from projectal import api
from qshot.programs.projectal import bootstrap


def rest_match(what, filter, keys=None, start=0, limit=-1):
	if not keys:
		keys = ['uuId']
	if 'uuId' not in keys:
		keys.append('uuId')
	WHAT = what.upper()
	columns = [[f'{WHAT}.{k}'] for k in keys]
	for filth in filter:
		if not filth[0].startswith(WHAT):
			filth[0] = f'{WHAT}.{filth[0]}'


	result = api.post(
	    '/api/query/match',
	     {'start': start, 'limit': limit, 'select': columns, 'filter': filter}
	)
	result2 = [dict(zip(keys, row)) for row in result]
	return result2


import threading
import time

def fetch_tasks(project_uuid):
	from qshot.programs.projectal import simple_model
	def fetch_all_tasks():
		payload = {
		    'filter': [["TASK.projectRef", "eq", project_uuid]],
		    'limit': -1,
		    'select': [['TASK.uuId']],
		    'start': 0,
		}
		result = api.post('/api/query/match', payload)
		return [dict(zip(['uuId'], row)) for row in result]

	def fetch_task_data(chunk, results, lock):
		try:
			data = api.post('/api/task/get?links=staff', chunk)
			with lock:
				results.extend(data)
		except Exception as e:
			print(f"Error fetching data for chunk: {e}")

	task_ids = fetch_all_tasks()

	chunk_size = max(1, len(task_ids) // 10)
	chunks = [task_ids[i:i + chunk_size] for i in range(0, len(task_ids), chunk_size)]

	results = []
	lock = threading.Lock()
	threads = []

	start_time = time.time()

	for chunk in chunks:
		thread = threading.Thread(target=fetch_task_data, args=(chunk, results, lock))
		threads.append(thread)
		thread.start()

	for thread in threads:
		thread.join()
	#merge = results[0]
	#for res in results:
	#    merge.update({k:v for k,v in res.items() if res is not None})
	print(f'Fetched {len(results)} tasks in {time.time() - start_time:.1f} seconds')

##	return list(map(simple_model.PoTask, results))

if __name__=='__main__':

	tada = fetch_tasks(bootstrap.FULLGASS)
	tada
	from projectal import Task

	start_time = time.time()
	tasks = Task.query(
		filter=[["TASK.projectRef", "eq", bootstrap.FULLGASS]],
		links=['staff']#, 'predecessor_task', 'stage'
	)
	print(f'Fetched {len(tasks)} tasks with full api in {time.time() - start_time:.1f} seconds')