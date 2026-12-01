# Variant: abstract (no teaching story)

Same simulator, same random draws and same scoring as the main task; only the story and the tool names change
(child -> board, concept -> node, explain -> charge, quiz -> probe, correct -> repair, ask -> ping,
misconception -> fault, session -> window, exam -> evaluation; answers become symbols). The mapping is in
`environment/mcp-server/skin.py`. A run on batch S is paired one-to-one with the main-condition run on batch S,
which isolates the effect of the teaching story (and the model's prior knowledge about teaching) on decisions.

Run from the repository root: `python3 build_tasks.py && TASK=abstract harness/run_seeds.sh opencode <provider/model> <tag> <seed ...>`.
