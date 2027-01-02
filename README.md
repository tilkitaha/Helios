# HELIOS | Tilki Lab

[New holdout study](PROGRESS.md) · [150 scenarios](holdout.csv) · [Reproduction steps](#04--later-trace-windows-and-dispatch-overhead)

### Scheduling LLM inference across 16 simulated workers

Does estimating the work left in each queue improve tail latency? HELIOS
replays Microsoft Azure request timings and token counts with three policies
at matched loads. A single shared FIFO queue had the lowest P95 in **28 of 30**
comparisons and the lowest P99 in **30 of 30**. The simulator assumes instant
dispatch and fixed token rates. These results do not measure GPU performance,
energy use or cost.

### Evidence

| Workload | Offered load | Prediction vs shortest queue | Shared FIFO vs shortest queue |
|---|---:|---:|---:|
| Code | 60% | +44 ms | −114 ms |
| Code | 75% | +43 ms | −251 ms |
| Code | 90% | −71 ms | −627 ms |
| Conversation | 60% | −40 ms | −160 ms |
| Conversation | 75% | −162 ms | −671 ms |
| Conversation | 90% | −418 ms | −1,930 ms |

Median paired P95 completion latency differences across five windows per
workload. Negative means faster. Replaying ten windows at three loads gives
30 dependent comparisons on 400,000 distinct evaluation rows. See the
[90 result rows](matched.csv), [paired summary](matched.txt),
[exceptions and research log](PROGRESS.md) and [experiment code](matched.py).

### Reproduce the comparison

Use Python 3.11+ from the repository root. The first two commands download
the trace excerpts and check their hashes. All subsequent steps run offline.

    python fetch_data.py
    python holdout.py --download > holdout.txt
    python -m unittest -v
    python matched.py > matched.txt
    python validate_matched.py
    git diff --exit-code -- matched.csv matched.txt

The final command should show no differences with the same Python environment.
Use a shell with UTF-8 output and LF line endings for the summary.

### Original pilot

Run from the extracted directory with Python 3.11+ and no dependencies.

    python -m unittest -v
    python helios.py

The second command regenerates results.csv. Lower is better for all latency metrics.
At original timing, the shortest queue wins on P95 (1.6635 seconds), ahead of
estimated work (1.7410) and round robin (9.6259). At 1.25× speed the predictor
has slightly better P99 but worse P95 than shortest queue. The performance
tradeoff depends on the metric. Treat this as a pilot.

## Protocol
The first 10,000 rows supply training history. Fit mean output length by
log2 input length bin, shrunk toward the global mean with 50 pseudo-observations.
Exclude requests still running at the split assuming immediate service in
a separate training pool. Freeze the model. Start 16 empty, identical FIFO
workers and replay the next 40,000 records, scaling interarrival times by
1/speed. Count the in-service job in queue lengths. Break ties by worker ID.
The predictor estimates remaining service with a 50 ms floor for running
jobs. Only the simulator uses realized output counts to schedule completion.
No requests are dropped. Latency includes waiting and service until the last
token, including jobs finishing after the last arrival. Quantiles use nearest
rank. The two-second threshold is illustrative.

## Boundaries
Real arrival times and token counts, hypothetical service times. Each worker
processes one job at a time at 10,000 prompt and 100 generated tokens per
second in sequential phases. No batching, cache, memory limits, networking,
power model or hardware calibration. The short contiguous excerpt and its
speed variants are correlated. Never interpret as measured GPU, energy,
cost or Azure performance. Reserve fresh windows for future confirmation.

## Data credit
trace.csv contains the header and first 50,000 records of Microsoft's
[Azure code inference trace](https://github.com/Azure/AzurePublicDataset/releases/download/dataset-llm-2024/AzureLLMInferenceTrace_code_1week.csv),
shortened from the original, otherwise unchanged. [Source and schema](https://github.com/Azure/AzurePublicDataset/blob/master/AzureLLMInferenceDataset2024.md).
See AZURE-LICENSE.txt for data terms. Jovan Stojkovic, Chaojie Zhang,
Íñigo Goiri, Josep Torrellas, Esha Choukse.
[DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency](https://arxiv.org/abs/2408.00741),
IEEE HPCA 2025.

## 0.2 • Paired workload experiment
Run `python windows.py` to recreate windows.csv and print summary.txt.
code.csv and conv.csv preserve the first 250,000 records each of the above
code trace and [Azure conversation trace](https://github.com/Azure/AzurePublicDataset/releases/download/dataset-llm-2024/AzureLLMInferenceTrace_conv_1week.csv)
under the same attribution and license. See inputs.sha256 for exact hashes.
Train separately on rows 1–10,000 per trace with the original censoring
rule at row 10,001. Skip through row 50,000 to exclude the pilot. Replay
five consecutive 40k blocks per trace, resetting all 16 workers each time.
Use unchanged shortest queue and predicted policies on identical arrivals.
Original conversation demand is about 2.2 times modeled capacity (sum of
service times divided by 16 times arrival span), so scale its arrival rate
to 30% and 40%. Code stays at original rate. These exploratory settings
were chosen after checking demand. Positive differences mean prediction
was slower. Adjacent windows can be correlated and conversation rates reuse
the same rows. Workload, training mix and load vary together.

## 0.3 • Equal offered load and shared FIFO
Run `python matched.py > matched.txt` to regenerate the paired summary and
matched.csv. All differences in the summary are medians of five paired
differences in milliseconds. JSQ means shortest queue. Negative differences
favor the first policy. Counts use strict inequalities.

We reuse the ten v0.2 evaluation blocks and frozen training procedure.
For each block and target (60%, 75%, 90%), set replay speed to target ×
16 × original arrival span / total modeled service seconds. This is an
offline normalization using realized lengths across the block. The router
cannot see future output lengths. Average offered load is matched while
burstiness, job lengths and training distributions may still differ.
It does not measure actual utilization. Each comparison starts empty.

The global FIFO baseline lets the next available worker take the oldest
waiting request, avoiding stranded work behind a busy worker. The heap
tracks simulator completion events. Workers cannot skip requests. Dispatch
is instantaneous and all workers are interchangeable. Central coordination
costs, locality, batching and actual GPU timings remain unmodeled. The 30
window/load combinations reuse 400,000 requests and are dependent.

## 0.4 • Later trace windows and dispatch overhead

Run from the root using Python 3.11+.

    python fetch_data.py
    python holdout.py --download > holdout.txt
    python -m unittest -v
    git diff --exit-code -- holdout.csv holdout.txt

The first two steps retrieve missing data only. With the inputs present,
`python holdout.py` reproduces the experiment offline. The later files
contain the unchanged header and rows 250001–450000 of each linked Azure
release under the same license. See [input checksums](later.sha256).
The original datasets, training cutoff, rate model and policies are frozen.
Each workload has five new consecutive 40k windows. Windows start empty
and repeat at 60%, 75% and 90% offered load, excluding overhead. These
30 comparisons share observations and are not independent trials.

[Results](holdout.csv) report completion quantiles in seconds. The two
per-worker policies are fixed within each window/load. Only shared FIFO
pays an incremental 0, 1, 5, 10 or 25 ms per request while occupying the
assigned worker. These are hypothetical stress levels. The experiment
does not measure hardware latency or model a serialized coordinator.
[Summary](holdout.txt) ends with delay in ms followed by the number of
strict wins against both alternatives for P95 and P99 respectively.
