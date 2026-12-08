# Economic rationale — REST-first, selective reasoning

Reference date: 2026-12-08. USD, monthly billing, before tax. These are **subscription comparisons**, not measured total cost or equivalent model quotas.

| Setup | USD/month | USD/year | Saving vs $100/month |
|---|---:|---:|---:|
| One $20 plan (ChatGPT Plus or Claude Pro) | 20 | 240 | 80% |
| Two $20 plans + bridge, excluding hosting | 40 | 480 | 60% |
| Two plans + illustrative $10 hosting | 50 | 600 | 50% |
| One $100 subscription | 100 | 1,200 | 0% |
| $100 plan + $20 plan | 120 | 1,440 | -20% |
| One $200 subscription | 200 | 2,400 | -100% |

At $40/month, subscription savings are $720/year vs $100/month and $1,920/year vs $200/month. A single $20 plan is cheaper if adequate. Higher tiers have different limits/features and may include eligible API credits. No shared token pool. Personal subscriptions are not unlimited back-end APIs; API billing is separate. The hybrid architecture does not circumvent quotas or usage terms. A Plus Dot is included only in eligible regions/accounts; custom full MCP in ChatGPT web has separate Business/Enterprise/Edu eligibility. Real production may need paid API, infrastructure and review.

## Compare with API-only operation
Monthly hybrid TCO = subscriptions + hosting/storage + metered API/tool charges (if any) + monitoring/review labor + network/maintenance. API-only TCO = model input/output/tool charges + infrastructure + review/maintenance. Neither is always cheaper. A low-volume API-only pipeline may cost less than subscriptions; high-volume full-page inference may be more expensive. REST and MCP themselves charge no LLM tokens; model context/inference does. An API-only system can also use exactly the same selective reasoning pattern.

Illustration, **not measured**: 100 records/day × 30 days = 3,000 records. Suppose full-page LLM processing needs 4,000 input + 500 output tokens per record. LLM-on-every-record: 12M input, 1.5M output. If 10% require analysis after deterministic filtering, 1.2M input, 0.15M output, excluding prompt overhead and other inference. That's 90% fewer tokens in this hypothetical ingestion stage, not necessarily 90% lower total cost. With rates P_in/P_out in USD per million tokens, compare 12×P_in+1.5×P_out vs 1.2×P_in+0.15×P_out, plus tools, infrastructure and review. Do not confuse payload bytes with tokens.

Break-even vs $100 subscription: two $20 plans leave $60/month for extra costs before reaching $100 (assuming identical other expenses); $10 illustrative hosting leaves $50. Compare equivalent work quality and throughput, not prices alone. Record actual model calls, input/output/cache tokens, tool charges, latency, records reviewed, acceptance and false negatives, maintenance hours, uptime and cost per approved record across both architectures; monitor legal correctness and source recall, not just cost.

Sources: [ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus), [ChatGPT pricing](https://chatgpt.com/pricing), [Claude pricing](https://claude.com/pricing), [OpenAI API billing](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform), [Claude Pro/API](https://support.claude.com/en/articles/8325606-what-is-the-pro-plan), [Dots availability](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [custom MCP eligibility](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt). Plans vary; verify before purchase.

## Complete-solution comparison
The [main README](../README.md#why-combine-dot--bridge--artifact) compares Dot alone, Artifact alone, both with a Bridge, one premium plan, custom APIs and Script + Artifact. At the same unit inference rate, selective filtering also benefits an API-only system; $40 does not buy an API or guarantee sufficient quotas. Use actual measured consumption and applicable rates rather than extrapolating subscription prices. Include human maintenance and review time, especially for legal applications.
