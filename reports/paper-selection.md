# Research Paper Selection — Semester Week 14 (A level)

## Title

When Tools Fail, Agents Fabricate: Silent Failure and Verification-First Oversight in Tool-Using LLM Agents

## Authors

Gün Kaynar, Boshen Yan, and Carl Kingsford

## Original Public Release Date

20 November 2026 (arXiv preprint, version 1).

## Paper Link

https://arxiv.org/abs/2611.28341

## Relevance and Technical Contribution

This paper studies how LLM agents respond when tools fail or return incorrect information.

It is relevant to GradPath because our agent uses tools to search for master's programs, compare universities, and check scholarship information.

The researchers introduce RetryRealistic, a testing environment with eight tools, nine types of tool failures, and 30 multi-step tasks. They evaluate four agents across 2,100 faulted runs.

The paper also proposes a verification-first Monitor that checks agent results against structured tool outputs and provides corrective feedback.

Correct recovery increased from 45.6% to 56.3%, while fabricated answers decreased from 17.3% to 10.8%.

This research is useful for improving GradPath's tool validation, error recovery, execution traces, and response verification.

## Figure, Algorithm, or Experiment to Explain

I will explain the experiment comparing normal agent recovery with the verification-first Monitor.

First, I will describe how the researchers introduced tool failures into multi-step tasks.

Next, I will explain how the Monitor checks whether answers are supported by tool outputs and provides corrective feedback.

Finally, I will compare the experimental results:

- Correct recovery: 45.6% to 56.3%.
- Fabricated answers: 17.3% to 10.8%.

This experiment shows why GradPath should verify information and report missing data instead of inventing answers.

The main limitation is that the experiments use a controlled testing environment, so the results may differ in real applications.
