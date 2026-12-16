# HeadwayIQ prototype: live corridor view on real GRT buses

SENG 8100 Agile Software Prototyping · Final Project · Group [N]

**Use case:** Sarah, a transit dispatch controller, opens Grand River Transit Route 201 and sees every bus in stop order with its schedule delay and its gap to the bus ahead, so she can spot buses that are starting to bunch.

This notebook delivers two stories from our Sprint 1 board:

| Story | What the notebook shows |
|---|---|
| **US-101** See my corridor live at a glance | A corridor table and a strip chart: every bus in stop order with route, vehicle, delay and gap to the bus ahead. A bus silent for more than 60 seconds is greyed out with its "last seen" time. |
| **US-102** Focus on a bus pair | Pick a bus: it is highlighted with the buses ahead of and behind it, and a side panel shows their speed, delay and gap. |

It also delivers the enabler **EN-01** (reading the live feed, snapping raw GPS positions onto the route, and seeing each update within 15 seconds), a time–distance chart showing how the gaps between buses changed, and a cell that checks all seven acceptance criteria and prints PASS or FAIL.

## How to run it

1. Install Python 3.10 or newer, then the packages:
   ```
   pip install -r requirements.txt
   ```
2. Open the notebook:
   ```
   jupyter notebook HeadwayIQ_Corridor_View.ipynb
   ```
3. Choose **Kernel → Restart & Run All**. It runs top to bottom with no errors, with no internet connection needed.

It also opens in VS Code or Google Colab (in Colab, upload the `data` folder next to the notebook first).

## Inputs to try

Change these in the **Inputs** cell, then run all cells again:

| Input | What it does |
|---|---|
| `SNAPSHOT_TIME` | The moment to show, from `09:48:00` to `10:29:00`. Default `09:54:00`: bus 21749 is closing in on 21330. At `09:57:00` the gap has recovered after 21749 stood at UW Station for about 5 minutes. |
| `DIRECTION_ID` | `"1"` toward Conestoga College, `"0"` toward Conestoga Station |
| `FOCUS_BUS` | The bus to inspect with its neighbours; `None` picks the bus with the smallest gap |
| `USE_LIVE_FEED` | `True` downloads today's timetable and the buses on the road right now |

## Where the data came from

All data is real and comes from **Grand River Transit (Region of Waterloo)**:

- GTFS-Realtime feeds and GTFS timetable: https://webapps.regionofwaterloo.ca/api/grt-routes/
- Licence: Region of Waterloo open data licence, https://www.regionofwaterloo.ca/en/regional-government/open-data.aspx

| File | Contents |
|---|---|
| `data/grt_vehicle_positions_2026-12-10.csv` | Our recording of the live GRT bus position feed (all routes), saved every 30 seconds on Thursday, December 10, 2026 |
| `data/grt_feed_latency_test_2026-12-15.csv` | Our EN-01 test: the live feed checked every 15 seconds for 20 minutes on December 15, 2026, with when each update was published and when we received it |
| `data/grt_201_stops.csv` | Route 201 stops in order, for each direction |
| `data/grt_201_shapes.csv` | Route 201's path as latitude / longitude points |
| `data/grt_201_stop_times.csv` | Route 201's scheduled times at every stop on December 10, 2026 |
| `src/prepare_grt_data.py` | Downloads the GRT timetable and extracts one route for one day into `data/` (`python src/prepare_grt_data.py 201 2026-12-10`) |

Notes on the feed:
- The current bus feed is `.../api/vehiclepositions/1` (ION light rail is `/2`). The address without a number returned old data from February 2026 when we tested it.
- GRT publishes a new feed every 30 seconds. Checking it every 15 seconds, we saw each update within 9 seconds of it being published, which meets our 15-second target (EN-01).
- GRT publishes bus position, trip and stop progress, but not bus speed or how full a bus is. The notebook works out speed from two consecutive positions and shows load as "not published".

## Files

```
HeadwayIQ_Corridor_View.ipynb   the prototype notebook
data/                           GRT recording and Route 201 timetable
src/prepare_grt_data.py         downloads the GRT timetable and extracts one route
requirements.txt                Python packages
```
