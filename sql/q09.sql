select is_night, round(100*sum(refund_amount)/sum(gmv),3) refund_rate_pct from o where since_launch group by 1 order by 1
