# Retrieval Benchmark — `eval_hard.json` (k=3)

| Strategy | Source Hit | Strict Hit | Hit@1 | MRR | Avg Docs | Avg Latency (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `similarity` | 75.0% | 50.0% | 41.7% | 0.444 | 3 | 23.8 |
| `mmr` | 83.3% | 58.3% | 41.7% | 0.486 | 3 | 17.6 |
| `multiquery` | 100.0% | 83.3% | 50.0% | 0.604 | 6.5 | 1921.4 |

_Note: `Strict Hit` requires both the expected `topic_id` and all expected keywords in the same chunk. `MRR` (Mean Reciprocal Rank) scores `1/rank` of the first matching chunk._

### Misses — `similarity`
- H01 (src_hit=True, kw_hit=False, need=['light', 'met']): Is slow walking considered light-intensity physical activity or sedentary behaviour?
- H04 (src_hit=True, kw_hit=False, need=['pregnant', 'moderate']): Is working out safely recommended during pregnancy?
- H05 (src_hit=True, kw_hit=False, need=['creatine']): Will that white muscle powder help me run a marathon or only lift heavy weights?
- H08 (src_hit=False, kw_hit=False, need=['350']): If I swallow too much of the sleep mineral pill, what side effect happens and what is the max?
- H09 (src_hit=False, kw_hit=False, need=['vitamin c']): I don't eat meat—what fruit vitamin helps my body pull more of that blood mineral from beans?
- H12 (src_hit=False, kw_hit=False, need=['iron', 'zinc']): Can taking heavy anemia pills block my body from absorbing the cold-fighting mineral?
### Misses — `mmr`
- H01 (src_hit=True, kw_hit=False, need=['light', 'met']): Is slow walking considered light-intensity physical activity or sedentary behaviour?
- H04 (src_hit=True, kw_hit=False, need=['pregnant', 'moderate']): Is working out safely recommended during pregnancy?
- H08 (src_hit=False, kw_hit=False, need=['350']): If I swallow too much of the sleep mineral pill, what side effect happens and what is the max?
- H09 (src_hit=False, kw_hit=True, need=['vitamin c']): I don't eat meat—what fruit vitamin helps my body pull more of that blood mineral from beans?
- H12 (src_hit=True, kw_hit=False, need=['iron', 'zinc']): Can taking heavy anemia pills block my body from absorbing the cold-fighting mineral?
### Misses — `multiquery`
- H01 (src_hit=True, kw_hit=False, need=['light', 'met']): Is slow walking considered light-intensity physical activity or sedentary behaviour?
- H04 (src_hit=True, kw_hit=False, need=['pregnant', 'moderate']): Is working out safely recommended during pregnancy?