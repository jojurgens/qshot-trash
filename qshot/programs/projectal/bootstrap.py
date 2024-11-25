# -*- coding: utf-8-*-

import projectal


# Set credentials.
# Please for the love of God and all that is holy, don't add the credentials file to Git!
from qshot.programs.projectal import _very_secret_password as ssshhh
projectal.api_base = ssshhh.SERVER
projectal.api_username = ssshhh.USERNAME
projectal.api_password = ssshhh.PASSWORD


from projectal.entities.project import Project
from projectal.entities.task import Task

# Main project ids
SABEL2 = '47dc5c51-83cc-4aae-b5f2-df1e703b13a9'
FULLGASS = 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'

class ProjectIds:
    """

    Bukkene Bruse - TV-Serie...... id: 1600 - uuid: a2fa28e2-edd0-4d8e-a897-c3883e18a5d4 - None
    Bukkene Bruse - e ferdigstillelse id: 1877 - uuid: 3b8cc33b-8b94-4d24-9dc8-eaff401f231e - Prosjekt som brukes til Ã¥ fÃ¸re timer etter ferdigstillelse av film
    Feature - Template BIG........ id:      - uuid: ef94720b-58da-45a1-afba-7dadd8a10de1 - None
    Flaklypa - Film 2............. id: 1784 - uuid: c2a694e4-c63f-4de0-b045-5735c405fe36 - None
    Flaklypa - Full Gass.......... id: 1692 - uuid: cb3856ce-b7ce-4ba8-a0b5-36c268f63c93 - 2024-09-04 14:07:16.641424
    Flaklypa - Full Gass - Lansering id: 1799 - uuid: a7ea5e83-2d5d-45e0-b3c1-7f1f85ca3c84 - None
    Frontiers of Outer Space...... id:      - uuid: 3d488103-fc53-4d48-8896-283841042f32 - Bid estimate for BBCi pilot, 16 VFX shots
    Ghost Stories: Paris.......... id:      - uuid: 3b18ee84-c91e-40f9-a411-e2e6ba518661 - Streaming drama set in 1920's where ghosts in Paris cause havoc.
    Ikke fakturerte timer DRAMA... id: 1712 - uuid: e63668f6-676d-49c8-b46b-2c7bc3db86df - None
    Import Example................ id:      - uuid: 59e5af2a-13f2-4e47-80d7-fc70dc964f3c - None
    JMAL pÃ¥ Kino.................. id: 1853 - uuid: adea34f4-91c0-4646-afcd-943ce77f2d31 - Project to log hours in regards to the cinema version of Jul med Astrid Lindgren
    Kaptein Sabeltann Fangeslottet id: 1701 - uuid: 10934853-f200-4718-8c78-0d5928bd17b4 - None
    Kardemommeby Etter Ferdigstillelse id: 1879 - uuid: f4d4a02b-2968-481b-b3d9-50e3cb304b3a - None
    Karius og Baktus.............. id: 1763 - uuid: 3c7e6e20-c4d5-4b05-9467-35846634418a - Karakterdesign av Karius og Baktus til attraksjon i Dyreparken
    Musse og Helium............... id: 1011 - uuid: fbe0e140-1cad-4741-9282-0b7ae15106f4 - None
    Musse og Helium - Characters.. id: 1774 - uuid: 10713392-bf7c-413a-83ed-403c01b32ad6 - This is a Character building only project for Musse and Helium. This is budgeted separate from the main Musse & Helium project. Assets should be stored in the Main project though
    Other......................... id:      - uuid: dd344eb3-53e3-4e79-a491-54d0a74b4216 - None
    Pippi ghost 2................. id: 1778 - uuid: 7190305c-b20b-4d52-97cd-17368ea5dcf1 - Ghost illustrations for Astrid Lindgren Company and the book ""Pippi ordnar en utflukt"".
    Pitch Drama................... id: 1576 - uuid: 190f2da0-0fac-4f9e-b5dc-0a735b572727 - None
    Rottefangeren................. id:      - uuid: 8339ae6d-bd51-4631-9a1f-a363cd8edd03 - SNERKJEKJEIKJEKJE
    Sabeltann 2................... id: 1476 - uuid: 47dc5c51-83cc-4aae-b5f2-df1e703b13a9 - None
    Sabeltann 2 - Findus.......... id: 1759 - uuid: 7e3fce1e-ecbb-4502-a302-3e8b646a4220 - Prosjekt for Findus. Alle tasks, shots etc opprettes i Qshot for Sabeltann og filer lagres i hovedprosjekt.
    Sabeltann 2 - Lansering....... id: 1757 - uuid: 1bab1bd7-9b40-4e1f-8c80-7270cfad9538 - Promotion (Lansering) for Kaptein Sabeltann 2. Make sure to only use 7XXXX
    Sabeltann 2 - SOLA............ id: 1790 - uuid: bd0f6290-c9b3-450c-8645-8b4b6603fd7c - Project for hours  spent on Sola Media deliverables
    SnÃ¸barna / Snow children...... id: 1401 - uuid: 6c639674-6031-4eed-98bd-28bdc6086cd2 - None
    Spermageddon - Markedsuttak... id: 1631 - uuid: a2101b1c-e949-4780-8ae4-ea53f50a6f82 - None
    Tannfeen...................... id: 1573 - uuid: 0bb4c4c5-f48e-412b-a4f1-d5c6f21ef42b - None
    Tix........................... id: 1770 - uuid: 70b6e682-6ba7-4d37-952a-f6665cbe4634 - None
    Vitamigos..................... id: 1798 - uuid: f9817a3c-354b-41de-a1d4-53cf35be77c3 - None
    [BK2] Bukkene 2............... id:      - uuid: f1c6b1c0-0c7d-402a-b5cb-ce2ed759ead1 - None
    [JNV] Julenissen.............. id: 1704 - uuid: 3f9ed28a-4510-4ec5-94e9-c85bed16cc71 - None
    [RED] Red Mask................ id: 1090 - uuid: 706b6ee4-e9e0-4232-acc1-17d1e32b8458 - None
    [WAR] WARNING................. id:      - uuid: 282de7e0-6421-4dd2-8f54-46b8493254fa - Used to add Warnings b
    """
    sabeltann2 = '47dc5c51-83cc-4aae-b5f2-df1e703b13a9'
    fullgass = 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'
    bukkene = 'f1c6b1c0-0c7d-402a-b5cb-ce2ed759ead1'


# Optionally, disable SSL verification if necessary (not recommended)
# projectal.__verify = False

if __name__=='__main__':
    # Verify the connection and credentials
    try:
        status = projectal.api.status()
        print('Projectal server status:', status)
    except projectal.errors.ProjectalException as e:
        print('Error connecting to Projectal server:', e)

