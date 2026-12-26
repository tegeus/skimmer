# sandsheet_noshadow: stop SandSheet casting dark shadows on the ground (ready if round 4 doesn't cure it)

Fault: from high, steep cameras (wb14_ab1-3, LT t0.5 and the LD shots) SandSheet shows as large dark grey opaque blotches on the ground.

Cause (from the pictures): these are shadows of the cards, not the cards. They sit offset from the curtain in the sun's direction, have the same tone as the ship's and palms' shadows, and appear only where the sun can drop them onto open sand, so they show most from above. Translucent cards cast full-strength shadows (a shadow pass ignores most of the opacity), which turns a thin spray into a solid dark shape. The chase camera mostly sees the cards themselves, so this went unnoticed. The charcoal side view is a separate cause (backlit cards; the round 4 emissive floor handles that).
cast_shadow was set False when the component was created (sandsheet r1), but that save went through without a modify on the template. It's the same silent no-save as the SandGrainTest pointing, so it probably never stuck.

Run (not in Play): Scripts\claude\sandsheet\cv_sandsheet_noshadow.py
- STEP="check" logs only: cast_shadow, cast_dynamic_shadow, cast_volumetric_translucent_shadow and the other shadow flags on the SandSheet template, plus the material's cast_dynamic_shadow_as_masked.
- STEP="apply" (default): sets them all False with modify() on the component, also cast_dynamic_shadow_as_masked False on M_CV_SandSheet, then compiles, saves and re-reads the Blueprint to confirm. Log: Scripts\claude\diag_sandsheet_noshadow.txt.
Please run "check" first and send me its log line. If cast_shadow was already False, the blotches are something else and I'll look again.

## Test
The same lake cameras (LD t1.5 and t2.0, LDtop t1.5, LT t0.5 and t2.5) plus one chase frame from T300. Pass: no dark blotches on the ground, the cards themselves unchanged. Frame time should drop slightly (no shadow pass for 2400 cards).

## Rollback
STEP is one-way flags; to undo, set cast_shadow True on SandSheet in the Blueprint.

Questions for John: None.
