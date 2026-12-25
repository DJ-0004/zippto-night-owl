select city, round(avg(cm),2) night_cm_per_order from o where since_launch and is_night group by 1 order by 2 limit 1
