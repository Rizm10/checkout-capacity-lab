# The Boxing Day queue problem

Can a shop with five available tills reduce late waits by temporarily redeploying two cross-trained colleagues rather than staffing every till continuously?

![Comparison of three checkout staffing policies using synthetic demand.](Boxing_Day_Queue_Analysis.png)

## Result
On 500 untouched synthetic daily demand traces (seeds 1000–1499), the average daily percentage of customers waiting more than five minutes was 47.0% with three permanent tills, 2.6% with reactive deployment, and 0.5% with five permanent tills. The reactive policy used approximately 100 extra till staff-minutes per day versus 484 with five continuously staffed tills (79% lower). These are extra checkout assignment minutes, not additional headcount, actual labour costs or measured productivity.

The reactive rule achieved at least 95% of customers beginning service within five minutes on 416/500 days (83.2%). In separate 200-day-per-scenario stress tests, mean late waits at a 150/hour peak were 16.2% for reactive deployment and 8.6% even with all five staffed. Better deployment does not remove capacity limits.

## Method
- Four-hour synthetic traces with Poisson demand of 60, 120, 60 and 60 customers/hour; gamma service times, mean two minutes.
- Pooled first-come, first-served service; all policies receive exactly the same arrivals and durations for each seed.
- Reactive policy checks every minute. Call one extra staff member if queue length is at least six **or** estimated wait exceeds five minutes. Two-minute reassignment delay; minimum 15-minute open duration. After that, an idle extra till may close when queue length is at most two and estimated wait is at most two minutes. The model uses the expected transaction duration, not customers' future realized service times.
- Reported late percentages are means of daily percentages, not pooled customer percentages.
- Development sample (200 days) inspected for failure causes; no tuning after inspection. Holdout sampled separately. Stress scenarios use separate seeds and vary peak demand.
- Run `python sim.py`, `python diagnose.py`, `python validate.py`, and `python visual.py` (visual requires Pillow and available fonts; model is Python standard library). The QA checks include FIFO, conserved customers and service minutes, redeployment timing, hold time, capacity and paired identical traces.

## Limitations
This is an explicitly synthetic illustration, not measured Boxing Day footfall or observed waits. A published Polish supermarket POS dataset, [Antczak & Weron (2019)](https://doi.org/10.3390/data4020067), was identified but could not be downloaded. It also does not observe customer arrival times. No empirical calibration is claimed. No abandonment, checkout-specific customer choices, staffing skill differences, breaks, restocking cost, or customer psychology are measured. The thresholds are illustrative, not industry standards or an optimised policy. A new random sample checks repeatability under the model, not external validity.
