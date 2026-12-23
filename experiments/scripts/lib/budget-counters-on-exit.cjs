// Prints the counters of the counting build when the process ends.
process.on('exit', () => { const c = globalThis.__voidBudgetCounters; if (c) require('node:fs').writeFileSync(process.env.VOID_BUDGET_OUT, JSON.stringify(c) + '\n'); });
