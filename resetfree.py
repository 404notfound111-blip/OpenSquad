import sqlite3, json
con = sqlite3.connect('C:/Opensquad/Classes/DataBase/players.sqlite')
d = json.loads(con.execute("select data from playerTable where high=0 and low=2").fetchone()[0])
d["freebieDay"] = -1
con.execute("update playerTable set data=? where high=0 and low=2", (json.dumps(d),))
con.commit()
print("freebieDay:", d["freebieDay"])
