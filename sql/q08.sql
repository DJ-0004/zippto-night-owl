with u as (select customer_id, count(*) n from o where since_launch and is_night group by 1) select round(100*avg((n>=2)::int),2) repeat_pct from u
