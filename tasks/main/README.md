# Harbor task: main condition

The tutoring environment as a Harbor task. This folder holds only the task-specific files; `python build_tasks.py`
(repository root) copies in the shared simulator from `src/` and writes the runnable task to `build/tasks/main/`.
The same applies to the *disclosed*, *hint* and *abstract* variants in `variants/`.

## Pieces

- `instruction.md`: the rules the agent reads (slip and guess rates, prerequisites, misconceptions, forgetting).
- `environment/mcp-server/server.py`: the MCP server the agent plays through (`explain`, `quiz`, `correct`, `ask`,
  `status`, `finish`). It runs in a separate container, so the agent never sees the hidden state.
- `solution/solve.sh`: the reference run (`-a oracle`). It runs `ppo_agent.py`, the trained observation-only PPO
  policy, through the same MCP tools as the agent. `reference_agent.py` (literature rulebook) is kept for the
  `literature_reward` field only.
- `tests/test.sh`: the verifier. It reads the result the server writes to a volume the agent cannot write, and
  reports the reward clipped to [0, 1] in `reward.txt`, with details in `reward.json`.

## Seeds and integrity

`AFTERQUERY_SEED` picks the batch of children and `AFTERQUERY_SEED_SALT` (kept out of the repository) is mixed in,
so a public copy of the simulator cannot replay the evaluation children. The report uses salt `eval1`. The network
allowlist in `task.toml` lets the agent reach only the MCP server and model APIs. (The `AFTERQUERY_` names come from
the challenge the environment was first built for.)

## Scoring

The reward pools the children's exam gains: (agent exam - no-teaching exam) / (full-information planner exam -
no-teaching exam). It can exceed 1 because the full-information planner is strong but not optimal.

## Run

From the repository root: `./eval.sh <provider/model> <seed ...>`, or for one variant
`python3 build_tasks.py && TASK=main harness/run_seeds.sh opencode <provider/model> <tag> <seed ...>`.
