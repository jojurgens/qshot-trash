There are several ways of controlling which MySQL database Qshot should
use, and how to connect to the QApi web server.

The standard way is to use a credentials file.
By default, Qshot will read all credentials from
*\\storage.qvisten.no\pipeline\pipeline\qscripts\studio\database_settings.py*
on Windows, and from *$HOME/Library/Application Support/qvisten/qmenu* on Mac.

The credentials file can be located in a few more ways:
 * Save a local copy of this file as *%USERPROFILE%\_qshot\database_settings.py*.
   When it exists, it will take precedense over the one on the server.
* Specify an override by running Qshot with `-credentials <path>`
* Setting a `QSHOT_CREDENTIALS_FILE` environent variable.

You can also change what database is used with environment varables or
commandline arguments:

* Call Qshot with `-database mysql://user:password@hostname:port/database_name`.
* Set the environment variable `QSHOT_DATABASE` to the same value.
* Call Qshot with `-testdb` - or set the env var `QSHOT_TEST_DB=1`.
  This will make Qshot switch to using the standard test database (currently
  qshot4_dev) on the same server as the main database.

Note that the database must be selected on startup - it can NOT be changed
during a Qshot session!

### SqLite
For testing with SqLite, call with `-sqlite` or set `QSHOT_SQLITE=1`.

To persist the SqLite database to disk, also pass `-sqllite_file <path>`
 or set `QSHOT_SQLITE_FILE=<path>`. Note that not all of Qshot will work
properly with SqLite unless you do this.


| Cmd arg     | Env var          | Info                        |
| ----------- | ---------------- | ----------------------------|
| database    | QSHOT_DATABASE   | MySQL URL                   |
| testdb      | QSHOT_TEST_DB    | Use test database           |
| sqlite      | QSHOT_SQLITE     | Use SQLite                  |
| sqlite_file | QSHOT_SQLITE_FILE| Path to SQLite db file      |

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