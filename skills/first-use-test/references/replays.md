# Session and comparison replays

Use this guide only when the user wants replays. The facilitator prepares them from measured evidence. The player runs locally and never drives the product.

## Before measurement

- Set the scope, consent, retention and destination with the normal study decisions. Use an isolated workspace, synthetic data and neutral controls. Keep capture off by default. If screenshots or input recording would disclose secrets, personal data, other windows or private work, exclude those steps or use a sanitized text record. Avoid global key or screen recorders.
- On a separate setup probe, check the initial state, one input, the resulting visible state and any scroll, scale or crop affecting coordinates. If capture reveals hints, changes focus, dismisses warnings or alters permissions, disable it, reset and verify normal operation. Use selected evidence and describe the limitation.
- For comparisons, show both sides in the plan, for example “revision A · attempt 01” and “revision B · attempt 02”. Use a fresh participant for each. Carry the distinct attempt IDs from the private matrix through capture, replay and report.
- Check each revision and participant against the matrix. Independently verify each starting state. Match role, task, starting data, conditions and capture method. If recording interferes on either side, use selected evidence for both. Allow different paths and lengths. Keep uncertain matches separate. A single pair cannot establish that the revision caused a difference. Never substitute a replay of old clicks for a new first impression.

## During each attempt

Record the initial view, then each actual input and its resulting state in order. Include retries, detours, waits and automatic changes. Start each known action with its actor, e.g. “Participant pressed Enter”, “Facilitator gave a hint”, “Relay sent the request” or “App retried”. Preserve each participant's account before disclosing the independent check. Verify the final state separately using the [outcome rules](sessions.md).

Save only reviewed evidence under a private study directory. Keep raw logs, actual typed values, personal identifiers, secrets, clipboard contents and hidden reasoning out of the replay. Check every pixel for sensitive data, including notifications. Replace sensitive pixels irreversibly with opaque fills and flatten the exported image. Transparency and overlays can leave the original data intact. Omit the image if unsure. The generator cannot detect private text or pixels.

If evidence is missing or redacted, record the gap in place. Never infer an input from an output or recreate a missing screen. If no usable trace remains, explain this in the report. Retain unmatched sessions as single runs with the reason in both the player and report.

When summarizing an assisted attempt, preserve the sequence even in a short outcome table. For example, “The facilitator pointed out the export menu. The participant chose PDF. The saved file opened correctly.” Identify any unknown actor or action as such.

## Build the player

Create a UTF-8 JSON file in the study directory. Never repeat a key within an object. The following example shows a single session.

```json
{
  "title": "Draft editor · simulated sessions",
  "sessions": [{
    "id": "A",
    "label": "Writer",
    "task": "Submit a draft for review.",
    "run": {
      "revision": "v2 · keyboard",
      "outcome": "Correct handoff",
      "evidence": "The editor received version 3 once. Approval is pending.",
      "interpretation": "The writer reported waiting for the editor.",
      "steps": [
        {"action": "App displayed draft", "screen": "A/00.png", "observation": "Draft 3 open."},
        {"action": "Participant pressed Enter", "screen": "A/01.png", "observation": "Pending review."}
      ]
    }
  }]
}
```

- Give each session a unique `id`, a `label`, a `task` and either one `run` or **both** `before` and `after` in its place. Use the optional session field `limitations` to explain any confounds or unmatched attempt.
- Each side of a pair requires a nonempty `revision` and `attempt` (anonymous matrix ID). Both fields are optional on single runs. Attempt IDs must be unique across all runs. Session and attempt IDs are checked separately, ignoring case, surrounding spaces and repeated whitespace. Compare equivalent decisions even when steps differ.
- Each run requires `outcome`, `evidence` and nonempty `steps`. Record the independent check in `evidence`. Use “Unresolved” and name the missing check if the outcome is unknown. The generator presents your assessment without verifying it. Use optional `interpretation` for the participant's account or state “Account unavailable” if missing.
- Each step requires `action` and exactly one of `screen` (relative static PNG path under the manifest directory), `text` (sanitized visible output) or `gap` (why the capture is absent). Use “Input unknown” when appropriate. Optional `observation` describes what was visible. Label any hypothesis about intent separately in `inference`.
- For a recorded click, e.g. `{"action":"Participant clicked Submit","point":[220,70],"screen":"A/02.png"}`, the optional `point` is in **the immediately preceding PNG's pixels**, from its top left. Convert viewport units if scaled. Omit uncertain coordinates. “Show target” places the marker on that prior screen. “Show result” restores the resulting state.

Use Python 3.10+ with the standard library. Resolve the [generator](../scripts/replay.py) from the installed skill directory and keep its [player template](../assets/replay.html) alongside the package. From that directory, run the following command with the actual study paths.

```sh
python3 scripts/replay.py /path/to/study/manifest.json /path/to/study/replay.html
```

Use a new output filename. The standalone HTML embeds all supplied text and images. The generator requests owner-only file permissions on POSIX systems. Keep the file private.

Open the player locally in a browser with JavaScript. Check the revisions and attempt IDs against the matrix. Verify session selection, first and last states, inputs, targets, gaps, outcomes and limitations against the source. Advance each side independently, including unequal runs. Link the verified replay from the report and state capture limits, substitutions and unmatched cases. If tooling is unavailable, provide the ordered redacted record, report what could not be built or verified and avoid claiming playback was tested.
