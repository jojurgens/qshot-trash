
# Qshot Credentials Management

There are several ways of controlling which MySQL database Qshot should
use, and how to connect to the QApi web server.

By default, Qshot reads credentials from file. You can override
this using command-line arguments, environment variables, or by saving
a local copy of he credntials file. 

SQLite can be used for testing, with options to persist data to disk.



### Database Credentials


| Cmd arg        | Env var               | Info                        |
|----------------|-----------------------| ----------------------------|
| `-database`    | **QSHOT_DATABASE**    | MySQL URL                   |
| `-testdb`      | **QSHOT_TEST_DB**     | Use test database           |
| `-sqlite`      | **QSHOT_SQLITE**      | Use SQLite                  |
| `-sqlite_file` | **QSHOT_SQLITE_FILE** | Path to SQLite db file      |


Several methods are available to control which MySQL database Qshot connects to and how to
connect to the QApi web server.

By default, Qshot retrieves credentials from the following locations:
- Windows: *\\storage.qvisten.no\pipeline\pipeline\qscripts\studio\database_settings.py*
- Mac: *$HOME/Library/Application Support/qvisten/qmenu*

The file contains a `DATABASE_SETTINGS` dict:

```python
DATABASE_SETTINGS = {
    'hostname': '10.1.0.42',
    'user': 'qshot_user',
    'password': 'wouldnt-you-like-to-know',
    'port': 3306,
	'db_name': 'qshot4',	
	'read_only_user': 'qshot4_readonly',
	'read_only_password': 'ask-your-mom'
}
```
#### Credentials file overrides:
- On Windows, save a local copy as *%USERPROFILE%/_qshot/database_settings.py*. This will take precedence over
  the default server location.
- Run Qshot with arguments `-credentials <path>`.
- Set a `QSHOT_CREDENTIALS_FILE` environment variable.

#### Database overrides:
- Specify a MySQL database with `-database mysql://user:password@hostname:port/database_name`.
- Set `QSHOT_DATABASE` to the same MySQL connection string.
- Use `-testdb` or set `QSHOT_TEST_DB=1` to connect to the default test database (qshot4_dev).

You can also change what database is used with environment varables or
commandline arguments:

Note: The database must be selected at startup and cannot be changed during the session.

### SQLite Testing

For testing with SQLite, use `-sqlite` or set `QSHOT_SQLITE=1`. To persist the database to disk,
also provide `-sqlite_file <path>` or set `QSHOT_SQLITE_FILE=<path>`. Not all features will work
properly without persisting the database to disk.

### QAPI

On Windows, the url and credentials fpr QApi are read from
*database_settings.py* as well. On Mac, they are read from the qmenu
credentials file. See above for ways to override the
*database_settings.py* location.

The Qapi credentials can be set with the following environment variables:
 * `QAPI_URL`
 * `QAPI_API_NAME`
 * `QAPI_API_KEY`

### Format of credentials.py
```python

DATABASE_SETTINGS = {
    'hostname': '1.2.3.4',
    'user': 'qshot_user',
    'password': 'wouldnt-you-like-to-know',
    'port': 3306,
	'db_name': 'qshot4',

	'read_only_user': 'qshot4_readonly',
	'read_only_password': 'so-very-secret'
}

API_URLS = [
	'https://api.qvisten.no/qapi/v1',
	'https://api.qvisten.no/qapi-dev/v1',
	'https://api.qvisten.no/qapi-livedev/v1', # first is default
]
API_NAME = 'qclock'
API_KEY = 'q_eAfBW1uWkFWMPKZG4kmcYZDAKjAIO0AllCJ1-gha'
```

API_URLS is a list of URLs to try, the first one being the default.
The others are used when switching between environments using the
`qshot.gui.misc.ApiVersionMenu` in the GUI.
