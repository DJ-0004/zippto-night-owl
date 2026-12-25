select is_night, round(avg(gmv),2) aov from o where since_launch group by 1 order by 1
