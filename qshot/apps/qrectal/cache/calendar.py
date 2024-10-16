"""
    location = Location.query(
        [["LOCATION.identifier", "eq", 'location/m87']],
        ['calendar']
    )[0]
    #calendars = Calendar.query([["LOCATION.identifier", "eq", 'location/m87']])[0]
    calendar = [
        piss for piss in location['calendarList']
        if not piss.get('startDate', '').split('-')[0] in ('2021', '2022', '2023')
     ]
"""

CALENDAR = [
{'uuId': '00bf2fd8-afe1-46d4-9e3f-eb91cd154671',
  'name': 'Constitution Day',
  'type': 'Leave',
  'startDate': '2025-05-17',
  'endDate': '2025-05-17',
  'isWorking': False},
 {'uuId': '048abe2d-5dde-4e64-9b23-6657cb394ba1',
  'name': 'Pentecost',
  'type': 'Leave',
  'startDate': '2025-06-08',
  'endDate': '2025-06-08',
  'isWorking': False},
 {'uuId': '6dcab74d-0040-4f5c-a8cf-36d4900f9028',
  'name': 'Pentecost Monday',
  'type': 'Leave',
  'startDate': '2025-06-09',
  'endDate': '2025-06-09',
  'isWorking': False},
 {'uuId': '82bb64fb-c8d0-4b94-b560-fc3ead450499',
  'name': 'Christmas Eve',
  'type': 'Leave',
  'startDate': '2025-12-24',
  'endDate': '2025-12-24',
  'isWorking': False},
 {'uuId': 'dcdcfedc-217f-46f5-8f8f-321dd61d28e0',
  'name': 'Maundy Thursday',
  'type': 'Leave',
  'startDate': '2024-03-28',
  'endDate': '2024-03-28',
  'isWorking': False},
 {'uuId': 'e7096a36-6e05-4f76-849a-ee965fe9a799',
  'name': 'location Monday',
  'type': 'Monday',
  'startHour': 32400000,
  'endHour': 59400000,
  'isWorking': True},
 {'uuId': 'ee0a6bcb-4f07-4a5d-b544-e75f247a86a0',
  'name': 'location Tuesday',
  'type': 'Tuesday',
  'startHour': 32400000,
  'endHour': 59400000,
  'isWorking': True},
 {'uuId': 'b39f4a78-70bc-4377-a74f-b784272b0676',
  'name': 'location Wednesday',
  'type': 'Wednesday',
  'startHour': 32400000,
  'endHour': 59400000,
  'isWorking': True},
 {'uuId': '8427e055-c326-43b7-b6cf-9b3d22566d60',
  'name': 'location Thursday',
  'type': 'Thursday',
  'startHour': 32400000,
  'endHour': 59400000,
  'isWorking': True},
 {'uuId': 'cf75eabd-5f43-471b-8e68-90f52a2139a5',
  'name': 'location Friday',
  'type': 'Friday',
  'startHour': 32400000,
  'endHour': 59400000,
  'isWorking': True}
 ]
