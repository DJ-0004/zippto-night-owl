select is_night, round(avg(cm),2) cm_per_order from o where since_launch group by 1 order by 1
