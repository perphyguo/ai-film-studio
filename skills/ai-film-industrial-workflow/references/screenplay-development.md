# Screenplay Development

Use this reference when the user has a premise, outline, partial draft, or screenplay problem. The goal is an approved, shootable screenplay that remains the authority for downstream shot lists and assets.

## Control model

Treat the user as the author and final approver. Treat AI as a writers' room partner that can interview, diagnose, propose, organize, and rewrite within explicit boundaries.

Do not silently invent or lock major creative decisions. Label uncertain assumptions, offer alternatives when a choice materially changes the story, and record the user's selection. Never present AI-generated material as approved merely because it is polished.

When operating through chat, keep the screenwriter role in a focused conversation or context. Do not mix screenplay development with unrelated asset, prompt, or video-generation work until the script reaches its approval gate.

## Choose the current stage

Identify the earliest unresolved stage and start there:

1. Premise and intended audience response.
2. Theme and dramatic question.
3. Protagonist, desire, need, obstacle, stakes, and change.
4. Supporting-character functions and independent motivations.
5. Causally linked outline and reveal order.
6. Act or sequence development.
7. Scene drafting.
8. Dialogue and local revision.
9. Shootability and approval review.

Do not draft the full screenplay when upstream story decisions are still unstable unless the user explicitly wants exploratory pages.

## Interview before drafting

When the user supplies only an idea or outline, first extract what is already known, then ask only the questions whose answers materially affect the next draft. Useful dimensions include:

- format, genre, audience, expected duration, and content boundaries;
- time, place, social context, and applicable real-world constraints;
- the protagonist's visible goal, hidden need, and cost of failure;
- the opposing force and why it cannot be bypassed;
- the emotional promise or intended aftertaste;
- inciting incident, escalating choices, midpoint change, crisis, climax, and ending;
- what the audience knows at each stage versus what characters know;
- required images, lines, relationships, reversals, or ending conditions;
- unwanted tropes, tones, or explanations;
- useful tonal or cinematic references.

Do not turn the interview into a fixed questionnaire. The user may answer in prose, add unasked constraints, defer decisions, or request candidate options.

A compact opening instruction for a writing model is:

```text
Act as an experienced screenwriter and story editor for this project.
I currently have a premise or outline, not an approved screenplay.
First identify what is missing or contradictory and ask the smallest set of high-impact questions.
Help me find logic, motivation, pacing, reveal-order, and plausibility problems.
Do not draft the complete screenplay until I approve the outline and ask you to proceed.
```

## Build a story brief

Before scenes, maintain a concise story brief containing the currently approved facts:

- working title and format;
- genre, tone, audience, and approximate duration;
- logline;
- theme or dramatic question;
- protagonist: desire, need, flaw, stakes, and arc;
- opposing force and supporting-character motivations;
- setting and relevant factual constraints;
- beginning state, major turns, climax, and ending state;
- reveal plan and required motifs or images;
- prohibited directions and unresolved choices.

Separate approved facts from proposals. Update the brief when the user changes a foundational decision so later drafts do not preserve stale assumptions.

## Diagnose the outline

Review an outline before expanding it. Test:

- **Causality:** Does each major beat result from a choice or consequence rather than coincidence?
- **Motivation:** Would this person plausibly make this choice with the information and pressure available?
- **Stakes:** What worsens if the protagonist delays or fails?
- **Escalation:** Do obstacles force harder choices rather than merely repeat?
- **Character function:** Does each supporting character have an independent motive, or only deliver plot information?
- **Reveal order:** Is information withheld for dramatic purpose rather than author convenience?
- **Tone:** Are extreme actions earned by setup, or included only for shock?
- **Plausibility:** Do law, medicine, technology, history, geography, and institutions require verification?
- **Theme:** Do the climax and ending answer the story's dramatic question through action?

Flag high-stakes factual claims for authoritative verification; do not treat a writing model's factual suggestion as sufficient evidence.

For each issue, report:

1. The specific beat or assumption.
2. Why it weakens the story.
3. What downstream scenes it affects.
4. Two or three repair directions when the solution is genuinely open.

## Develop and approve one act or sequence at a time

Prefer bounded iterations over a full unsolicited screenplay:

1. Propose the act or sequence purpose and beat order.
2. Confirm what is revealed, withheld, and changed.
3. Draft only that unit.
4. Read it as a continuous screen experience.
5. Collect concrete revision notes.
6. Revise the smallest affected scope.
7. Mark the unit approved before moving forward.

Do not freeze a universal three-act structure. Use acts, sequences, episodes, or another structure appropriate to the form. The invariant is staged approval, not a fixed number of parts.

## Draft shootable scenes

Give every scene a stable ID such as `E01-S01` and include:

- interior/exterior, location, and time of day;
- characters present;
- visible action, blocking, and meaningful environment;
- dialogue with sparse, playable delivery notes;
- scene objective, conflict, turn, and exit value when useful for review.

Write what can be photographed or heard. Convert internal thought into behavior, subtext, dialogue, voice-over, sound, or a visible device. Avoid embedding a full director shot list unless the user is intentionally writing a shooting script.

Enter a scene late, leave after its dramatic turn, and remove exposition already communicated by image or action. Dialogue should arise from competing objectives rather than serve as a neutral explanation channel.

## Revise with precise notes

Do not use vague instructions such as “make it better.” A useful revision note identifies:

- the exact line, beat, scene, or act;
- the observed problem;
- the intended audience effect or story function;
- facts and successful material that must remain;
- whether alternatives or a direct replacement are wanted.

Example:

```text
In E01-S03, the mother's dialogue explains the backstory before the audience has felt the distance between them.
Preserve the information that she worries he has not eaten, but express it indirectly through behavior and subtext.
Give three restrained alternatives without changing the scene ending.
```

Revise locally when the issue is local. Do not regenerate an approved act to change one line. When a change alters motivation, causality, or reveal order, trace and revise all affected downstream scenes.

## Use a mental-screening review

Read the draft as if watching it in real time. Confirm:

- the viewer can locate characters and understand observable action;
- emotional changes have triggers and playable transitions;
- entrances, exits, props, and elapsed time are coherent;
- dialogue duration fits the intended scene rhythm;
- the audience knows enough to follow but is not over-explained;
- each scene changes information, power, relationship, plan, or stakes;
- the images and actions carry material that dialogue does not need to repeat.

If the scene cannot be visualized continuously, diagnose the missing action, geography, transition, or motivation before polishing prose.

## Screenplay approval gate

Before passing the script downstream, produce or confirm:

- approved story brief;
- approved act, sequence, or episode outline;
- stable scene IDs;
- final scene text and dialogue;
- continuity facts and reveal order;
- unresolved research or creative decisions;
- explicit approval status for each unit.

Only an approved screenplay should become the authority for the director shot list. Preserve exploratory drafts and revision history when they may contain useful alternatives.
