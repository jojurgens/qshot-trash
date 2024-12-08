# Projectal Stuff

| **Module**           | **Function/Class**    | **Purpose**                                                                                                        |
|----------------------|-----------------------|--------------------------------------------------------------------------------------------------------------------|
| **cache.py**         | `get_acts`            | Retrieves and processes a list of actions based on a regex filter, renaming them to a specific format.             |
|                      | `save_staff`          | Saves staff data to cache, filtering out unnecessary fields.                                                       |
|                      | `write_cache`         | Writes data to a cache file in a specified format.                                                                 |
|                      | `_PROJECT_UID`        | Stores unique identifiers for projects.                                                                            |
|                      | `_SEQTASK_ROOT`       | Stores unique root identifiers for sequence tasks.                                                                 |
| **api_silliness.py** | `rest_match`          | Sends a REST API request to match entries based on filters and retrieves specified keys.                           |
| **bid_to_date.py**   | `get_working_hours`   | Processes calendar entries to determine working hours per weekday and identifies non-working dates.                |
|                      | `is_working_day`      | Checks if a given date is a working day based on working hours and holidays.                                       |
|                      | `_day_timerange`      | Determines the start and end working times for a specific date.                                                    |
|                      | `get_schedule`        | Calculates the completion date for a task based on working hours, start date, and holidays.                        |
| **functions.py**     | `rest_match`          | Identical to `api_silliness.rest_match`. Sends a REST query with filters and retrieves specified keys.             |
|                      | `extract_projectdata` | Extracts and cleans project data from a list of projects, removing empty fields and displaying key details.        |
| **qshot_helpers.py** | `QsTask`              | Class representing a task, with attributes for status, bid days, users, etc.                                       |
|                      | `QsUser`              | Class representing a user, with attributes for login and project ID.                                               |
|                      | `get_qshot_data`      | Retrieves, processes, and transforms task data for a specific project code.                                        |
|                      | `sort_stupid_shit`    | Sorts tasks based on a predefined step order.                                                                      |
|                      | `transform`           | Transforms raw task and sequence data into a structured format.                                                    |
|                      | `do_raw`              | Executes a raw SQL query to retrieve sequence and task data.                                                       |
|                      | `dodingo`             | Retrieves tasks and sequences using ORM with filters.                                                              |
|                      | `print_balls`         | Prints processed sequence and task data in a structured format.                                                    |