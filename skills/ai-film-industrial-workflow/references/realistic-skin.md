# Photoreal Human Skin and Temporal Continuity

Use this guide when generating a photoreal actor asset, adapting an existing portrait, writing an image-to-video prompt, or diagnosing plastic, waxy, oily, over-smoothed, or temporally unstable skin.

The target is not maximum sharpness. It is observable evidence that the face is a physical surface: one coherent skin state, region-specific texture, restrained imperfections, localized reflection, light response, and texture that remains attached through time.

## Preserve the upstream identity

Treat the approved actor or role portrait as the identity anchor. In a video prompt, lock identity, age, facial proportions, hair, makeup, and the approved baseline skin state. Do not repeat generic descriptions such as `beautiful woman`, `real skin`, `8K`, `ultra-detailed`, or `cinematic face` when they invite the video model to reinterpret the face.

If the input portrait is low-resolution, blurred, heavily smoothed, or already plastic-looking, repair or regenerate the still asset before animation. Video generation usually amplifies defects in its reference image.

When using an adjustable portrait tool, prefer a conservative order:

1. repair facial structure and identity;
2. establish skin texture and state;
3. integrate light and environment;
4. add scene-specific emotion last.

## Build skin prompts from six components

### 1. Choose one physical state

Select one dominant state that fits the scene: natural semi-matte, lightly perspiring after exertion, rain-wet, dry and fatigued, dusty or injured, or lightly made-up. Do not combine mutually incompatible states such as dry, drenched, sweaty, dewy, and matte in one face.

Example fragment:

```text
Natural semi-matte adult skin with generally low reflectance and only a slight natural sheen on the forehead and bridge of the nose.
```

### 2. Describe regional texture

Skin is not a uniform RGB patch or one repeated pore texture. Assign only details visible at the intended shot size:

- forehead: finer texture;
- nose wings: slightly more visible pores;
- cheeks: naturally uneven texture scale;
- under-eyes: thin texture and restrained fine lines, not large pores;
- lips: vertical lip lines, a slightly moist center, and relatively drier edges;
- temples, brow roots, and outer cheeks: fine translucent vellus hair visible mainly in grazing light.

### 3. Keep restrained imperfections

Use a small, scene-appropriate subset: slight color unevenness, mild redness around the nose, delicate under-eye lines, faint spots, subtle fatigue, or an identity-defining mole. Avoid both `flawless/zero pores` and a catalog of every possible defect.

### 4. Localize specular highlights

Describe highlights as small, broken reactions on curved anatomy rather than a glossy coat. Suitable locations include the bridge of the nose, upper cheekbones, brow curve, and center of the lower lip. Keep most cheeks and the jaw at lower reflectance unless the selected physical state requires otherwise.

### 5. State what causes the visible response

Specify light direction and behavior: soft side light, grazing light, window light, or a moving rim light passing across the forehead, nose, cheekbones, and vellus hair. Preserve structure and some texture on the shadow side. Pair observable performance with a sentence describing how the light changes across the skin.

### 6. Require temporal continuity for video

State that pores, vellus hair, brow-root texture, fine lines, and lip texture remain attached to the moving facial surface. They may stretch or compress subtly with blinking, speech, smiling, or head movement. Local highlights should move continuously with head angle and facial curvature. Reject flicker, texture swimming, sudden smoothing, and frame-to-frame changes in skin state.

## Match detail to shot size

- **Full shot:** mention overall tone, exposed-skin reflectance, and the contrast between skin and clothing materials. Do not spend prompt attention on nose pores or eyelashes.
- **Medium shot:** mention broad texture, color variation, and light transition across forehead, nose, and cheeks.
- **Close-up:** include regional pores, vellus hair, under-eye texture, lip lines, and localized highlights.
- **Macro:** choose one primary feature, such as nose pores, lip texture, under-eye lines, or vellus hair in grazing light.

If a detail cannot be resolved by the intended framing and output resolution, omit it. Excess micro-detail can pull attention toward the face and weaken the shot's actual narrative task.

## Still-image prompt scaffold

Adapt rather than copying every field:

```text
[shot size and lens].

[one physical skin state].
[regional texture visible at this framing].
[one to three restrained imperfections].
[small broken highlights on named facial curves; named low-reflectance areas].
[light direction and continuous transition across the face; retained shadow-side structure].

No beauty-filter smoothing, uniform pore overlay, plastic or wax skin, full-face oily shine, or excessive sharpening.
```

## Image-to-video scaffold

```text
Preserve the reference actor's identity, facial proportions, age, hair, makeup, and approved baseline skin state; do not redesign the face.

[observable action: gaze shift, blink, head turn, lip or brow movement].
[how the named light travels across forehead, nose, cheekbones, lips, or vellus hair during that action].

Pores, fine vellus hair, under-eye lines, brow-root texture, and lip texture remain attached to the moving facial surface and deform subtly with expression. Local highlights move continuously with facial curvature. No texture flicker, swimming, sudden smoothing, identity drift, or full-face oily reflection.
```

Prefer observable action over emotion labels. Replace `she looks shy and her skin is real` with visible evidence such as a delayed gaze shift, a small eyelid contraction, a restrained mouth-corner lift, a slight head dip, and the corresponding movement of window light across the cheekbone.

## Diagnosis

- **Plastic or wax face:** remove `flawless`, `perfect`, `zero pores`, and broad beauty adjectives; add regional variation and restrained imperfections.
- **Oily face:** replace generic `glowing/dewy skin` with named small broken highlights and named low-reflectance zones.
- **Pore wallpaper:** reduce pore emphasis, assign different texture by region, and remove pore details from wide shots.
- **Good first frame, smooth later frames:** add temporal attachment, subtle deformation, and no-flicker constraints; verify the reference itself is sufficiently detailed.
- **Face changes in video:** shorten appearance prose, strengthen identity lock, and treat the approved portrait as the visual anchor.
- **Details compete with acting:** simplify skin text to what the shot size can show, then restore action, blocking, and light-response instructions.

## Review gate

Approve the result only if:

- the selected skin state is coherent with makeup, weather, exertion, and scene continuity;
- texture differs plausibly by facial region and does not look stamped on;
- imperfections are restrained rather than beautified away or exaggerated;
- highlights correspond to anatomy and light direction;
- shadow-side facial structure remains readable;
- texture stays attached through movement and expression;
- identity and age remain consistent with the approved actor or role asset.
