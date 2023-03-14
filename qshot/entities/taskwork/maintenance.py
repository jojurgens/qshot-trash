from __future__ import print_function

import json
from qshot.sql.model import TaskWork, Task

def inject_asset_data():
    works = TaskWork.find(TaskWork.task_id != None,
                          joined_load=['task'])
    all_tasks = []
    for tw in works:
        if tw.task:
            all_tasks.append(tw.task_id)
    tasks = Task.find(Task.id.in_(all_tasks), precommit=False,
                      joined_load=['asset'])

    for tw in works:
        if tw._metadata: # TaskWork._metadata
            metadata = json.loads(tw._metadata) # TaskWork._metadata
        else:
            metadata = {}
        metadata['task_status'] = tw.task.status
        if tw.task.asset_id:
            metadata.update({
                'asset_type': tw.task.asset.type,
                'asset_id': tw.task.asset_id})

        tw._metadata = json.dumps(metadata) # TaskWork._metadata
    TaskWork.commit()
    print('Updated %i TaskWork entries' % len(works))
