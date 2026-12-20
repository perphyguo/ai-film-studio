# Production Workflow

Use the smallest subset that satisfies the user's task. For a full production, follow the gates in order; later stages inherit approved decisions from earlier ones.

## 1. Screenplay gate

For premise development, AI-assisted questioning, act-by-act drafting, revision, and screenplay approval, read [screenplay-development.md](screenplay-development.md).

Normalize each scene with a stable ID such as `E01-S01` and record:

- interior/exterior, location, and time of day;
- characters present;
- visible action, blocking, and environment;
- dialogue with playable delivery notes;
- story purpose and any required hook or reveal.

Action descriptions must be observable or shootable. Keep internal thoughts out of action unless converted into performance, dialogue, voice-over, or a visible device. Prefer human-written or human-revised storytelling; use AI to analyze and format rather than to silently flatten the premise.

## 2. Director shot-list gate

Split scenes into stable shot IDs such as `E01-S01-SH01`. For every shot specify:

- framing or shot size;
- camera angle and movement;
- composition and subject position;
- character action and blocking;
- dialogue and speaker;
- prop or location requirements;
- environment sound and voice requirements;
- estimated duration.

Generate a rough hand-drawn storyboard only to review storytelling, framing, and continuity. It is not automatically a final image reference. Divide crowded boards into small ranges such as shots 1–8 and 9–16.

Human review must check whether the shots express the intended story. AI-generated shot lists are proposals, not approvals.

## 3. Actor and role assets

Create the actor identity before costume styling:

1. Generate or import a legally usable base portrait.
2. Use neutral, simple styling and a clear body proportion.
3. Produce a consistent multi-view sheet when useful.
4. Save the identity and multi-view sheet under one actor ID.
5. Create separate role versions by applying wardrobe, hair, makeup, dirt, wounds, age, or scene condition.

Do not overwrite the actor master with a role look. Use a naming pattern such as `actor-lin-master`, `role-lin-doctor-look01`, and `role-lin-doctor-look02`.

When photoreal skin, facial texture, or a non-plastic AI actor matters, read [realistic-skin.md](realistic-skin.md). Establish the approved skin state in the actor or role asset before video generation; do not ask the video model to redesign the face with generic quality adjectives.

For image models, select by capability rather than brand loyalty: a text-strong generator may create identities, props, or readable graphics; a reference-editing model may be better for multi-view sheets, wardrobe, and consistency.

## 4. Wardrobe, makeup, and prop assets

Isolate wardrobe from any source model before using it as a reference. Remove unrelated faces, bodies, and backgrounds when they could compete with the actor reference. Combine the actor identity with one clean wardrobe reference, then describe hair and makeup textually when possible.

Create props independently before their first shot. Provide the views, scale, materials, and readable text the script requires. Introduce a prop reference only in shot groups where it appears.

## 5. Voice assets

Map one clean, legally usable voice reference to each speaking character. Store the mapping in the asset manifest and repeat it in each relevant video request. Review for voice swaps, drift, clipped dialogue, and timing.

## 6. Location and first-frame assets

Use location assets to understand space, not merely to decorate prompts. Check door, window, furniture, sightline, and left/right relationships across viewpoints. Panoramas can supply selected angles but may introduce projection distortion.

For each scene, approve a first-frame image that establishes:

- characters and blocking;
- the useful portion of the location;
- spatial relationships;
- lighting and color grade;
- the visual style inherited by later shots.

If a wide location reference forces unwanted blocking, prefer a purpose-built first frame containing the active characters and relevant space.

## 7. Strong-control route

Use for shots whose composition must be explicit:

1. Group a small ordered set, commonly up to four shots.
2. Generate a storyboard grid from the matching shot-list text, role assets, and first frame.
3. Crop the cells.
4. Regenerate only failed cells.
5. Reassemble approved cells in shot order.
6. Send the approved grid, matching text, identity references, and voice references to the video model.

A useful instruction structure is:

```text
Generate a film scene from the following approved shot list and storyboard.
Reallocate timing naturally rather than copying rough duration estimates.
Use dialogue, voices, environmental sound, and blocking exactly as mapped.
No background music, subtitles, logos, watermarks, or added on-screen text.
```

Add project-specific restrictions only when they change execution.

## 8. Delegated-cinematography route

Use when the model may interpret composition:

1. Supply the approved first frame or location reference.
2. Supply role and voice mappings.
3. Supply only the matching shot-list segment.
4. Introduce props at their first required shot.
5. Estimate enough duration for all dialogue.

Review for unauthorized changes in shot size, blocking, geography, and prop placement. Regenerate only the affected segment when practical.

## 9. Versioning and edit handoff

Never overwrite a potentially useful generation. Label versions by scene, shot range, route, and attempt, for example `E01-S01-SH01-04-strong-v02`.

Download and organize approved candidates for editing. The edit handoff should include:

- clip filenames and covered shot IDs;
- selected and alternate takes;
- dialogue and voice mapping;
- required environment sound, music, and subtitles;
- known continuity issues or intended fixes.

Complete music, sound design, subtitle authoring, pacing, and composite choices in an appropriate editing tool unless the user explicitly wants to use a platform's built-in editor.
