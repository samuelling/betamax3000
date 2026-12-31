# buildings, streets, water, land use, names (Overture Maps, December 2026) for a whole box: python3 ov.py ne building,segment,...
import duckdb, sys, time, os
R = 's3://overturemaps-us-west-2/release/2026-12-16.0/'; TH = {'building': 'buildings', 'building_part': 'buildings', 'segment': 'transportation', 'water': 'base', 'land_use': 'base', 'land': 'base', 'infrastructure': 'base'}
BOX = {'ne': (-71.62, 41.50, -69.90, 42.47), 'gx': (-95.15, 29.10, -94.55, 29.60)}
os.makedirs('pq', exist_ok=True); os.makedirs('idx', exist_ok=True); c = duckdb.connect()
c.execute("INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial; SET s3_region='us-west-2'; SET threads=8; SET http_retries=8; SET http_timeout=60000; SET enable_progress_bar=false; SET memory_limit='6000MB';")
def index(k):
    f = f'idx/{k}.parquet'
    if not os.path.exists(f):
        t = time.time(); c.execute(f"""COPY (WITH m AS (SELECT file_name f, row_group_id g, path_in_schema p, TRY_CAST(stats_min AS DOUBLE) a, TRY_CAST(stats_max AS DOUBLE) b FROM parquet_metadata('{R}theme={TH[k]}/type={k}/*') WHERE path_in_schema LIKE 'bbox%')
          SELECT f, g, min(CASE WHEN p LIKE '%xmin' THEN a END) x0, max(CASE WHEN p LIKE '%xmax' THEN b END) x1, min(CASE WHEN p LIKE '%ymin' THEN a END) y0, max(CASE WHEN p LIKE '%ymax' THEN b END) y1 FROM m GROUP BY f, g) TO '{f}.tmp' (FORMAT parquet)"""); os.replace(f + '.tmp', f); print('index', k, round(time.time() - t, 1), 's', flush=True)
    return f
COL = {'building': "id, height, num_floors, min_height, class, subtype, roof_shape, roof_height, roof_direction, roof_orientation, has_parts, is_underground, names.primary AS name, geometry",
 'building_part': "id, building_id, height, num_floors, min_height, roof_shape, roof_height, geometry",
 'segment': "id, subtype, class, subclass, names.primary AS name, road_flags, level_rules, width_rules, road_surface, geometry",
 'water': "id, subtype, class, is_intermittent, names.primary AS name, geometry", 'land_use': "id, subtype, class, surface, names.primary AS name, geometry",
 'land': "id, subtype, class, elevation, names.primary AS name, geometry", 'infrastructure': "id, subtype, class, names.primary AS name, height, geometry"}
def pull(b, k):
    f = f'pq/{b}_{k}.parquet'
    if os.path.exists(f): print(f, 'there'); return
    t = time.time(); x0, y0, x1, y1 = BOX[b]; F = [r[0] for r in c.execute(f"SELECT DISTINCT f FROM '{index(k)}' WHERE x0 < {x1} AND x1 > {x0} AND y0 < {y1} AND y1 > {y0}").fetchall()]; W = f"bbox.xmin < {x1} AND bbox.xmax > {x0} AND bbox.ymin < {y1} AND bbox.ymax > {y0}"
    for tr in range(4):
        try: c.execute(f"COPY (SELECT {COL[k]} FROM read_parquet({F}, hive_partitioning=0) WHERE {W}) TO '{f}.tmp' (FORMAT parquet, COMPRESSION zstd)"); break
        except Exception as e: print(b, k, 'again', str(e)[:200], flush=True); time.sleep(3)
    else: return
    os.replace(f + '.tmp', f); print(b, k, c.execute(f"SELECT count(*) FROM '{f}'").fetchone()[0], os.path.getsize(f) >> 10, 'kB', len(F), 'files', round(time.time() - t, 1), 's', flush=True)
for k in sys.argv[2].split(','): pull(sys.argv[1], k)
