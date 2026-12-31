
# Thesis design

Phase 1 is a proxy with no concurrency design. Phase 2 adds containers, load balancing and gRPC. Phase 3 adds queues, async processing and sqlc. Same workload every time.
Run two tests: the fixed baseline (50 users) and a ramp-to-limit (50, 100, 200 and up) to show capacity. Make the lock a flag so it can be removed where parallel sessions are supported.
State hypotheses before each phase. Do 3 baseline runs per phase (median plus range), 1 to 2 for ramp-to-limit, and 1 to 2 for provider controls.
AWS then Azure for cost and skills is acceptable if you state it as a limitation, not as a reason. Equalize vCPU and RAM, fix the region, keep Supabase and Vercel constant, and add a provider-only control. Put a setup table in the thesis. Check that load balancers and queues don't use up your free credits, and watch for burstable CPU credits.


![alt text](image.png)

# New Plan

Lets scrape the old idea for a distributed cross cloud deployment for the Thesis and only stick to AWS for everything

We can keep the cross cloud deployment as hobby design for phase 4

So lets make 3 new branches phase 1, phase 2 and phase 3 on github dedicated for the thesis

Build everything, push to those branches, test later in may or june 1 shot all 3 together 

lets also make a model after testing phase 1 where we scale it to multiple workers for expected values / parameters

Then the thesis can compare if phase 2 and phase 3 designs match that model, underperform or outperform that model and explain why that happens so

That makes for a killer IEEE grade paper as well as thesis!



