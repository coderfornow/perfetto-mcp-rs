select 'proc', upid, pid, name from process order by upid;
select 'thread', utid, tid, name, upid from thread order by utid;
select 'slice', count(*), sum(dur), min(ts), max(ts), max(depth), count(distinct name), sum(length(name)) from slice;
select 'slicebyname', name, count(*), sum(dur), min(ts) from slice group by name order by name;
select 'counter', t.name, count(*), sum(c.value), min(c.value), max(c.value), printf('%.9f', avg(c.value)) from counter c join counter_track t on c.track_id=t.id group by t.name order by t.name;
select 'args', key, value_type, count(*), sum(int_value), printf('%.9f', sum(real_value)), min(int_value), max(int_value) from args where key like 'debug.%' group by key, value_type order by key;
select 'stats', name, idx, severity, value from stats where value > 0 and severity != 'info' order by name;
select 'bounds', start_ts, end_ts from trace_bounds;
