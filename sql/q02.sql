select city, round(sum(gmv-refund_amount),2) net_gmv from o where since_launch group by city order by 2 desc
