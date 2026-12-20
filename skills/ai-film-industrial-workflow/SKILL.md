---
name: ai-film-industrial-workflow
description: Plan, build, audit, or explain controllable AI film and short-drama workflows using traditional production logic. Use for scripts, director shot lists, reusable character/wardrobe/prop/voice/location assets, photoreal AI actors and skin, infinite-canvas node graphs, image-to-video generation, continuity checks, or AI影视、AI短剧、无限画布工作流 requests. Do not use for ordinary video editing that has no AI production-planning component.
---

# AI Film Industrial Workflow

Treat AI production as a compact film crew, not a one-click generator. Preserve the decisions made by screenwriting, directing, casting, art, sound, cinematography, and editing even when models execute much of the work.

## Start from the requested outcome

Determine whether the user needs:

- story development, screenplay drafting, or screenplay diagnosis;
- a production plan or canvas graph;
- conversion of a supplied script into a director shot list;
- creation or organization of reusable assets;
- execution in a named canvas/video platform;
- diagnosis of continuity, consistency, cost, or generation failures;
- a review of an existing workflow.

Do not assume permission to operate external services or spend credits. When executing in a live platform, preserve earlier generations and obtain authorization immediately before paid runs if the user has not already authorized them.

## Preserve the control hierarchy

Use this order of authority:

1. The user's creative brief and explicit constraints.
2. The approved screenplay.
3. The approved director shot list.
4. Approved character, wardrobe, prop, voice, and location assets.
5. Still-frame or video model output.

AI may normalize, analyze, or propose alternatives, but it must not silently replace upstream creative decisions. Surface conflicts instead of averaging them away.

## Build the production package

Unless the user asks for a narrower task, organize work into these artifacts:

- screenplay with scene IDs and visible, shootable action;
- director shot list with shot IDs, framing, camera, action, dialogue, sound, and estimated duration;
- asset manifest separating actor identity from role styling;
- location and first-frame references that establish space and grade;
- generation plan selecting strong-control or delegated-cinematography mode per shot group;
- preflight report and edit handoff.

Read [references/screenplay-development.md](references/screenplay-development.md) when developing a premise or outline, drafting or revising a screenplay, diagnosing story logic, or preparing a script for the shot-list gate. Read [references/workflow.md](references/workflow.md) when planning, building, or explaining the complete production pipeline. Read [references/realistic-skin.md](references/realistic-skin.md) when creating, prompting, animating, or diagnosing photoreal human skin and facial texture. Read [references/qa-checklist.md](references/qa-checklist.md) before a paid generation, when auditing a canvas, or when diagnosing an inconsistent result.

## Choose the video-generation mode deliberately

Use **strong control** when exact composition, blocking, prop placement, or narrative continuity matters. Generate approved storyboard frames in small ordered groups, then send the frames plus the matching shot-list text, identity references, and voice references to the video model.

Use **delegated cinematography** when the first-frame location, characters, and textual shot instructions are sufficient and the model may choose some composition or camera behavior. This is faster and can look more natural, but it needs review for framing drift.

Mix the modes within one project. Do not force every shot through the same route.

## Use assets as production records

Keep these concepts distinct:

- **Actor asset:** stable identity and neutral multi-view reference.
- **Role asset:** an actor with scene-specific wardrobe, hair, makeup, and condition.
- **Prop asset:** an isolated object with the views or readable text needed for its shots.
- **Voice asset:** a clean, legally usable voice reference mapped to one character.
- **Location asset:** spatial reference, panorama, or selected viewpoint.
- **First-frame asset:** the approved composition that establishes blocking, space, lighting, and color for a scene.

Favor the fewest references that reliably constrain the intended change. Excess references can reduce identity and spatial consistency.

## Write instructions like a director

Prefer observable commands: shot size, camera position or motion, blocking, action, dialogue, sound, and exclusions. Avoid decorative prose that cannot be photographed. Bind every reference by name or ID, and keep script, image, voice, and prop inputs aligned to the same scene and shot IDs.

## Report decisions and uncertainty

When delivering a plan or audit, identify:

- approved upstream decisions;
- unresolved creative choices;
- which assets are reusable versus scene-specific;
- which shot groups use each generation mode;
- likely cost or retry hotspots;
- continuity risks and required human approvals.

Do not claim that a generated frame, voice, or video is approved until it has been inspected against the screenplay and shot list.
