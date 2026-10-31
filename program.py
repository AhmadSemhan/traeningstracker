import sqlite3

forbindelse = sqlite3.connect("traening.db")

# Mit rigtige 3-dages program. Loggen starter tom.
forbindelse.execute("""
INSERT INTO ovelser (navn, dag, muskelgruppe, saet, rep_min, rep_max, type)
VALUES ('Hack squat', 'mandag', 'ben', 2, 5, 8, 'styrke'),
       ('BB overhead press', 'mandag', 'skulder', 2, 5, 8, 'styrke'),
       ('Lat pulldown', 'mandag', 'ryg', 2, 5, 8, 'styrke'),
       ('Bænkpres', 'mandag', 'bryst', 2, 5, 8, 'styrke'),
       ('Preacher curl', 'mandag', 'arme', 2, 5, 8, 'styrke'),
       ('Calf raises', 'mandag', 'ben', 3, 5, 8, 'styrke'),
       ('Seated row (wide)', 'onsdag', 'ryg', 2, 5, 8, 'styrke'),
       ('Machine chest press', 'onsdag', 'bryst', 2, 5, 8, 'styrke'),
       ('Preacher curl', 'onsdag', 'arme', 2, 5, 8, 'styrke'),
       ('DB seated shoulder press', 'onsdag', 'skulder', 2, 5, 8, 'styrke'),
       ('Leg extensions', 'fredag', 'ben', 2, 5, 8, 'styrke'),
       ('Leg curls', 'fredag', 'ben', 2, 5, 8, 'styrke'),
       ('Chest supported row', 'fredag', 'ryg', 2, 5, 8, 'styrke'),
       ('Incline DB bench press', 'fredag', 'bryst', 2, 5, 8, 'styrke'),
       ('Calf raises', 'fredag', 'ben', 3, 5, 8, 'styrke')
""")

forbindelse.commit()
forbindelse.close()
print("Program indsat")