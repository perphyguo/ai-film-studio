# Preflight and Continuity Checklist

Use this before paid runs and when diagnosing failures. Report failures with scene and shot IDs.

## Inputs and graph

- The video node receives the intended scene and shot-list segment.
- The storyboard or first frame belongs to the same shot range.
- No stale image or location edge remains connected.
- Only intended reference images enter the node.
- Character names map to the correct actor and role assets.
- Each speaker maps to the correct voice asset.
- Props enter only the shots that require them.
- Output duration can contain the dialogue and action.
- Exclusions for subtitles, logos, watermarks, or music match the deliverable.

## Identity and styling

- Actor master and role styling are not confused.
- Wardrobe sources do not contain competing faces or bodies.
- Hair, makeup, age, injuries, dirt, and costume state match the scene.
- Reference count is no larger than necessary.
- Identity is consistent across front, profile, body, and expressive shots.
- For photoreal actors, the approved skin state and region-specific texture survive without plastic smoothing, uniform pores, or full-face oily highlights.
- Facial texture remains attached during motion; pores, vellus hair, fine lines, and lip texture do not flicker, drift, or disappear between frames.

## Space and continuity

- Doors, windows, furniture, and key props retain their positions.
- Screen direction and eyelines are coherent.
- Characters do not swap sides without motivated movement or a new establishing shot.
- Script instructions and image references do not contradict left/right or near/far relationships.
- The first frame establishes the intended grade and lighting.
- Consecutive shots preserve costume, makeup, prop state, time of day, and weather.

## Camera and storytelling

- Each shot has a narrative purpose.
- Shot size, angle, movement, and blocking are observable instructions.
- Rough storyboards have been reviewed for expression, not facial fidelity.
- Strong control is used where exact composition matters.
- Delegated cinematography is used only where framing variation is acceptable.
- Decorative or contradictory prompt language has been removed.

## Output review

- Dialogue belongs to the correct character and is complete.
- Voice timbre is stable and synchronized well enough for the intended edit.
- No unrequested captions, text, logos, watermarks, or music appear.
- Human anatomy, props, and interactions are plausible at viewing speed.
- The take preserves approved blocking and geography.
- Useful earlier versions remain available for editorial recombination.

## Stop conditions

Do not continue paid retries when the failure comes from an upstream conflict. Return to the screenplay, shot list, asset, or first-frame gate that caused it. If repeated outputs fail differently, reduce references and isolate the shot rather than adding more prompt prose.
