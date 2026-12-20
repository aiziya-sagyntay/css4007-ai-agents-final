# Paper presentation — simple English speaking script (about 5–7 minutes)

**Paper:** Gün Kaynar, Boshen Yan, Carl Kingsford, *When Tools Fail, Agents Fabricate* (arXiv:2611.28341, first released 20 November 2026). The study's results below are the authors' results, **not experiments performed by GradPath**.

## Slide 1 — Title (about 35 seconds)

Good afternoon. Today I will present a paper called “When Tools Fail, Agents Fabricate,” by Gün Kaynar, Boshen Yan, and Carl Kingsford. It was first published in November 2026. I chose this paper because my final project, GradPath, is a tool-using AI agent. It searches university programs and scholarship information. I want it to admit uncertainty rather than invent information.

## Slide 2 — The problem and previous work (about 55 seconds)

An AI agent does more than generate text: it uses tools, such as databases or web services. Tools sometimes fail. An obvious error, like “permission denied,” is easy to notice. A more dangerous situation is when a tool returns an incomplete result that still looks normal. The agent may trust it and confidently give a wrong answer. Previous research studied agent benchmarks, injected faults, and self-reflection. However, those methods did not fully isolate realistic tool failure types and measure fabricated answers against reliable ground truth. The authors wanted to study how an agent reacts to these errors.

## Slide 3 — RetryRealistic (about 55 seconds)

The first contribution is RetryRealistic, a controlled testing environment. It has eight tools, nine fault types, and thirty multi-step tasks. The researchers evaluated four agents using 2,100 faulted runs. The environment uses real file permissions, SQLite databases, a local HTTP server, and a restricted shell. The researchers could deliberately introduce errors and observe what happened. For example, a tool might return only part of a table, even though the response looks successful. This helps show why some errors are more dangerous than others.

## Slide 4 — The proposed Monitor (about 60 seconds)

The second contribution is a verification-first Monitor. It observes the agent and checks its results. The method has four stages. First, grounding compares answer values with structured tool outputs. Second, if a result is too vague, the agent is asked to provide a checkable value. Third, for numerical tasks, the Monitor recomputes quantities from the data. Finally, an LLM checks whether the agent has drifted away from the original goal. The Monitor usually gives corrective feedback rather than permanently blocking the agent. The main idea is to rely on tool evidence, not only on the model's self-confidence.

## Slide 5 — Main experiment (about 65 seconds)

This slide shows the main experiment, reported in Table 7 of the paper. The researchers compared agents without the Monitor and with the full Monitor. The percentage of correct recovery increased from 45.6 percent to 56.3 percent. At the same time, fabricated answers decreased from 17.3 percent to 10.8 percent. This is an improvement of 10.7 percentage points in correct recovery and a reduction of 6.5 percentage points in fabrication. The results show that verification can make an agent safer. However, the percentages are averages in the authors' controlled experiments, so we should not assume they apply to every real system.

## Slide 6 — Critical view (about 60 seconds)

An important finding is that misleading partial results are dangerous. The authors found a fabrication rate of 38.3 percent for partial-success faults in the baseline. Agents often accept these results without checking. The Monitor helps, but it is not perfect. If the incomplete data looks internally consistent, grounding checks may still accept the wrong answer. The experiment also has limitations: it uses a constrained shell, mock HTTP responses, and only scalar recomputation. Some monitoring and judging components are proprietary models. Therefore, the method reduces risk, but it cannot guarantee factual correctness.

## Slide 7 — Connection to GradPath (about 50 seconds)

I used this paper to understand how to improve GradPath. My project has four read-only tools. Its Python allowlist blocks unauthorized actions. It records tool results, step statuses, retries, and stopping reasons. It also applies basic verification to some claims about programs and scholarships. If tuition fees or scholarships are unknown, the agent should say they are unknown. GradPath does not reproduce RetryRealistic, and its verification is simpler than the paper's Monitor. My main conclusion is that an AI agent should show its limitations and verify evidence before claiming success. Thank you.

---

### Possible instructor questions (simple answers)

**What is silent ingestion?** The agent accepts corrupted or incomplete tool data as valid without detecting the problem, then builds a wrong answer from it.

**Why is partial success worse than an error?** It looks plausible, so the agent may not know anything went wrong.

**What is the difference between grounding and correctness?** An answer can match a truncated tool result but still be wrong about the full data.

**Is the Monitor perfect?** No. It reduces fabrication but still misses some partial-data errors.

**Did GradPath implement this paper?** No. GradPath uses simpler independent rules and is motivated by similar reliability problems. Its 80 passing tests are GradPath test results, not the paper's results.

**What is the original paper?** https://arxiv.org/abs/2611.28341 (release: 20 Nov 2026)
