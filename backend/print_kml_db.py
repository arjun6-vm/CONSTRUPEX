import sqlite3, json
conn = sqlite3.connect('construprex.db')
c = conn.cursor()
c.execute("SELECT detection_data FROM detection_result WHERE result_type = 'kml_prediction' ORDER BY id DESC LIMIT 1;")
row = c.fetchone()
if row:
    print(json.dumps(json.loads(row[0]), indent=2))
else:
    print("No results")
