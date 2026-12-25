select is_night, round(100*avg(on_time::int),2) on_time_pct from o where since_launch group by 1 order by 1
