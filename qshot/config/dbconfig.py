# Project specific config that we will eventually movie into the database
# Just putting them here, so we can refactor it later

playback_by_date__exclude_steps = ('vfx', 'assetsim')
"""Exclude a few steps we don't want to show by default when displaying versions by date in shotlist"""

playback_by_date__order_by = 'newest'
"""Column to sort by when displaying versions by date in shotlist"""

shotlist_load___dont_defer_thumbnails = ('kongsberg_uae','elias')
"""Show the thumbnails embedded in Shot record, not the thumbnail for whichever version is loaded subsequently"""