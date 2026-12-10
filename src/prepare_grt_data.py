"""
Extract one route's static data from the Grand River Transit GTFS feed.

Source: Grand River Transit GTFS and GTFS-Realtime feeds, published by the
Region of Waterloo (https://webapps.regionofwaterloo.ca/api/grt-routes/),
under the Region of Waterloo open data licence
(https://www.regionofwaterloo.ca/en/regional-government/open-data.aspx).

Usage:
    python src/prepare_grt_data.py 201 2026-12-10
Downloads the current GTFS zip and writes, for that route and service date:
    data/grt_<route>_stops.csv       stops in order for each direction
    data/grt_<route>_shapes.csv      the main path of each direction
    data/grt_<route>_stop_times.csv  scheduled time at each stop for every trip that day
"""
import io, os, sys, zipfile
import pandas as pd
import requests

GTFS_URL = "https://webapps.regionofwaterloo.ca/api/grt-routes/api/staticfeeds/1"
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def extract_route(gtfs_zip_bytes, route_id, service_date):
    """Return (stops, shapes, stop_times) DataFrames for one route on one date (YYYYMMDD)."""
    z = zipfile.ZipFile(io.BytesIO(gtfs_zip_bytes))
    read = lambda name, **kw: pd.read_csv(z.open(name), dtype=str, **kw)
    cal = read("calendar_dates.txt")
    services = set(cal[(cal.date == service_date) & (cal.exception_type == "1")].service_id)
    trips = read("trips.txt")
    trips = trips[(trips.route_id == route_id) & trips.service_id.isin(services)]
    if trips.empty:
        raise ValueError(f"No trips for route {route_id} on {service_date}")
    st = read("stop_times.txt", usecols=["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"])
    st = st[st.trip_id.isin(trips.trip_id)].copy()
    st["stop_sequence"] = st.stop_sequence.astype(int)
    st = st.merge(trips[["trip_id", "direction_id", "trip_headsign", "shape_id"]], on="trip_id")

    # the main path of each direction is the shape most trips use
    main_shape = trips.groupby("direction_id").shape_id.agg(lambda s: s.value_counts().index[0]).to_dict()
    shapes = read("shapes.txt")
    shapes = shapes[shapes.shape_id.isin(main_shape.values())].copy()
    shapes["direction_id"] = shapes.shape_id.map({v: k for k, v in main_shape.items()})
    shapes["shape_pt_sequence"] = shapes.shape_pt_sequence.astype(int)
    shapes = shapes.sort_values(["direction_id", "shape_pt_sequence"])[
        ["direction_id", "shape_id", "shape_pt_sequence", "shape_pt_lat", "shape_pt_lon"]]

    # stop list of each direction, from a trip on the main path with the most stops
    stops_all = read("stops.txt")[["stop_id", "stop_name", "stop_lat", "stop_lon"]]
    rows = []
    for d, shape_id in main_shape.items():
        cand = st[(st.direction_id == d) & (st.shape_id == shape_id)]
        longest = cand.groupby("trip_id").size().idxmax()
        seq = cand[cand.trip_id == longest].sort_values("stop_sequence")[["stop_id", "stop_sequence"]]
        seq = seq.merge(stops_all, on="stop_id", how="left")
        seq.insert(0, "direction_id", d)
        rows.append(seq)
    stops = pd.concat(rows, ignore_index=True)

    stop_times = st[["trip_id", "direction_id", "trip_headsign", "stop_id", "stop_sequence",
                     "arrival_time", "departure_time"]].sort_values(["trip_id", "stop_sequence"])
    return stops, shapes, stop_times


if __name__ == "__main__":
    route_id = sys.argv[1] if len(sys.argv) > 1 else "201"
    date = (sys.argv[2] if len(sys.argv) > 2 else "2026-12-10").replace("-", "")
    data = requests.get(GTFS_URL, timeout=120).content
    stops, shapes, stop_times = extract_route(data, route_id, date)
    stops.to_csv(os.path.join(DATA_DIR, f"grt_{route_id}_stops.csv"), index=False)
    shapes.to_csv(os.path.join(DATA_DIR, f"grt_{route_id}_shapes.csv"), index=False)
    stop_times.to_csv(os.path.join(DATA_DIR, f"grt_{route_id}_stop_times.csv"), index=False)
    print(f"Route {route_id} on {date}: {stops.groupby('direction_id').size().to_dict()} stops per direction, "
          f"{stop_times.trip_id.nunique()} trips")
