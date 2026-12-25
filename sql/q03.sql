select round(100*avg(is_night::int),2) night_share_pct from o where since_launch
