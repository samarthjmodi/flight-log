"""Regenerate public flight data without prices, booking references or passenger details."""
import json, re
from pathlib import Path
root = Path(__file__).resolve().parent.parent
flights=[]
source=(root/'flight-history.md').read_text()
# Only the completed-flight table is authoritative; later sections repeat rows.
table=source.split('## All flights',1)[1].split('## Cost by booking',1)[0]
for line in table.splitlines():
    p=[s.strip() for s in line.split('|')[1:-1]]
    if len(p)!=12 or not p[0].isdigit(): continue
    origin,destination=p[4].split(' -> ')
    duration=re.fullmatch(r'(\d+)h (\d+)m',p[6])
    airline={'Alaska':'Alaska Airlines'}.get(p[2],p[2])
    flights.append(dict(id=int(p[0]),date=p[1],airline=airline,flight=p[3],origin=origin,destination=destination,miles=int(p[5]),minutes=int(duration[1])*60+int(duration[2]) if duration else None))
# Preserve uncertainty supplied in the source instead of presenting estimates as exact.
for flight in flights:
    if flight['id']==1:
        flight['durationApproximate']=True
    if flight['origin']=='KOA' and flight['destination']=='HNL' or flight['origin']=='HNL' and flight['destination']=='SEA':
        flight['note']='Placeholder · Mar 7–8, 2026; exact date, airline and flight number unconfirmed'
    if flight['flight'] in ('AS642','AS617'):
        flight['note']='Itinerary assumed from a fellow traveler'
assert len({f['id'] for f in flights})==len(flights), 'Duplicate flight IDs'
(root/'assets/flights.json').write_text(json.dumps(flights,indent=2)+'\n')
print(f'Exported {len(flights)} flights')
