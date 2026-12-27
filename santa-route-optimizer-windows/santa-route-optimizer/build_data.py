"""Builds capitals.csv from Natural Earth (coordinates) and mledoze/countries (UN status)."""
import csv, json, geonamescache, unicodedata, urllib.request as u
NE="https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_populated_places.geojson"
MC="https://raw.githubusercontent.com/mledoze/countries/master/countries.json"
get=lambda url: json.load(u.urlopen(url))
norm=lambda s: "".join(c for c in unicodedata.normalize("NFKD",s or "").lower() if c.isalnum())
places=[{k.lower():v for k,v in f["properties"].items()} for f in get(NE)["features"]]
rows,missing=[],[]
for c in get(MC):
    if not (c.get("unMember") or c["cca3"] in ("VAT","PSE")): continue
    cap=(c.get("capital") or [""])[0]
    mine=[p for p in places if c["cca3"] in (p.get("adm0_a3"),p.get("sov_a3"),p.get("iso_a3"))
          or p.get("iso_a2")==c["cca2"]]
    names=lambda p:{norm(p.get(k)) for k in ("name","nameascii","namealt","name_en")}
    hit=[p for p in mine if norm(cap) in names(p)] or [p for p in mine if p.get("adm0cap")==1]
    source="Natural Earth 10m"
    if c["cca3"]=="GNQ": cap="Malabo"  # announced move to Ciudad de la Paz: no coordinates in source
    if c["cca3"]=="NRU":
        g=next(x for x in geonamescache.GeonamesCache(min_city_population=500).get_cities().values()
               if x["countrycode"]=="NR" and x["name"]=="Yaren")
        hit,source=[{"latitude":g["latitude"],"longitude":g["longitude"],"adm0cap":1}],"GeoNames"
    if not hit: missing.append(f'{c["cca3"]} {cap}'); continue
    p=max(hit,key=lambda p:(p.get("adm0cap")==1,p.get("pop_max") or 0))
    rows.append([c["name"]["common"],cap,p["latitude"],p["longitude"],c["cca2"],c["region"],source])
with open("capitals.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow("country capital lat lon iso continent source".split()); w.writerows(sorted(rows))
print(len(rows),"written; missing:",missing)
