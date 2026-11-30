# Paid route: Higgsfield through MCP (Claude does every step)

The nuea.ai course route. Written on 24 Nov 2026 from the Higgsfield MCP's own tool descriptions. The credit figures
are the MCP's estimates (21 Nov 2026) except where it says measured. A full house has not yet been run through this
route: measure the real cost on the first room and tell the user. Higgsfield sets its own plans and prices, and they
change. Price every batch with the cost tools and wait for the user's yes before you generate anything. Never run a
trial job.

## Setup (the user does it once)
- The plan: Starter is enough for one house. About 36 credits, or about 71 with one redo per room (estimates). The
  sign-up link is in this repo's README. The user reads the price, the credits per month, the renewal and the
  commercial-use terms on Higgsfield's own pricing page before paying. Never enter card details for them.
- Connect: add Higgsfield as a connector in claude.ai (Settings → Connectors → Higgsfield → sign in), not with
  `claude mcp add`. Then restart Claude Code. The Higgsfield tools show up when the same account is signed in.
- Check: `balance` shows the plan and the credits. If the Higgsfield tools are missing, the connector is not on for
  this account yet. Go back to the setup step; do not switch routes on your own.

## Tools and settings
| Job | Tool · model | Settings | Credits |
|---|---|---|---|
| Plan and credits | `balance` | before every batch | 0 |
| A model's options | `models_explore` | aspect ratios, parameters, and the role of each input image | 0 |
| Price a request | `estimate_image_cost` / `estimate_video_cost` | the same `params` as the generate call | 0 |
| Upload a local image | `media_upload` (`files`: up to 20 names) → `curl -X PUT --upload-file <file> '<upload_url>'` per file (single quotes; only an `https://` URL that `media_upload` returned) → `media_confirm` (`type: image`, `media_ids`) | confirm only after every PUT returned 200 | 0 |
| Photoreal room | `generate_image` · `nano_banana_pro` | `aspect_ratio 9:16`, 2K (never 4K). `medias`: the normal render + the Material ID map, with the roles `models_explore` lists | ~2 (estimate) |
| Facade from the clay pass | `generate_image` · `gpt_image_2_6` | high quality, 2K. Clay image + real-material swatches (`references/swatches.md`) | 2.75 (measured 20 Nov 2026) |
| 5 s clip | `generate_video` · `seedance_2_0_mini` | `duration 5`, 720p (never 1080p), `aspect_ratio 9:16`. Start image = the approved `<id>_real.png` (role from `models_explore`) | ~5 (estimate) |
| Results | wait for the job, then download each result with curl into `renders/` as `<id>_real.png` / `<id>.mp4` | look at every file before reporting | 0 |

Backups when a model is not on the user's plan or its clip looks wrong (estimates of 21 Nov 2026):
- Grok Imagine Video 1.5 Lite, 5 s at 720p: about 5 credits.
- Kling 3.0 Turbo, 5 s at 720p: about 7.5 credits.

Use them only after a new price check and the user's yes.

## The credit gate (every batch)
1. Run `balance` and the cost estimate. Then tell the user, in their language: how many jobs, the credits each, the
   total, and what is left after.
2. Wait for a yes. One room first: show it, then ask before the rest.
3. Never set `use_unlim` yourself. If a call returns `unlim_choice`, nothing was submitted. Ask the user which balance
   pays, then repeat the call with their answer.
4. If a call times out, the job may still exist. Look for it in the recent generations (`show_generations`) and the
   credit history (`transactions`) before anything else. Not found: tell the user a new submit may be charged a
   second time, and resubmit only on their yes.
5. If a job fails, ask before every retry and say whether the credits came back (`balance`).

## Gotchas
- Always pass `aspect_ratio 9:16` for rooms and clips. A model default crops the furniture out.
- Never put a web address in `medias`. Upload the file (`media_upload`) or use the `job_id` of an earlier result.
- Use only the user's own images as references (their renders, their photos, swatches they made). Never use pictures
  found on the web.
- After every still, run the same-house check as on the other routes (`references/checking.md`: the red-line overlay
  plus the colour map). A room that fails is redone only with the user's yes, after a new price check.
- Generated images are AI images. Say so, and label them when they are shown to clients.
