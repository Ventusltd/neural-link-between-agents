#!/usr/bin/env python3
"""Row-order experiment (read only on the source; writes scratch copies beside this script, then deletes them).
Usage: python3 -I parquet_order.py UKPN_PARQUET"""
import json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import hilbert_key, G32

src = sys.argv[1]
f = pq.ParquetFile(src)
rg = f.metadata.row_group(0)
print('source bytes', os.path.getsize(src), 'rows', f.metadata.num_rows, 'row groups', f.metadata.num_row_groups,
      'codecs', sorted({rg.column(i).compression for i in range(rg.num_columns)}))
t = f.read()
rows = t.to_pylist()
pts = [json.loads(r['geometry_json'])['coordinates'] for r in rows]
n = len(rows)
hil = sorted(range(n), key=lambda i: (hilbert_key(pts[i][1], pts[i][0]), i))
gold_file = sorted(range(n), key=lambda j: ((j * G32) & 0xFFFFFFFF, j))
gold_hil = [hil[j] for j in gold_file]
codec = sorted({rg.column(i).compression for i in range(rg.num_columns)})[0].lower()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scratch.parquet')
for name, order, rgs in (('as published (site id order), one group', list(range(n)), n),
                         ('Hilbert order, groups of 4096', hil, 4096),
                         ('golden rank over site id order, groups of 4096', gold_file, 4096),
                         ('golden rank over Hilbert order, groups of 4096', gold_hil, 4096)):
    tt = t.take(pa.array(order))
    pq.write_table(tt, out, compression=codec, row_group_size=rgs)
    m = pq.ParquetFile(out).metadata
    first = m.row_group(0).total_compressed_size if hasattr(m.row_group(0), 'total_compressed_size') else sum(m.row_group(0).column(i).total_compressed_size for i in range(m.row_group(0).num_columns))
    print('%-48s file %8d B, row groups %3d, first group %7d B (%d rows)' % (name, os.path.getsize(out), m.num_row_groups, first, m.row_group(0).num_rows))
os.remove(out)
