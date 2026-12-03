# AI B-roll prompts: Bajwa Hospital cataract lens reel

**Workflow (same as the reference reel):** make a still keyframe for each shot with an image model (Nano Banana Pro / GPT Image / Midjourney / Flux). Then animate it with an image-to-video model (Kling 3.0 / Veo 3.1 / Seedance), using the keyframe as the **first frame**. This keeps the look consistent and avoids wasting video credits.

**Settings for every clip:** 9:16 vertical · 1080p · 8 s (shots 7 and 8 can be 5 s) · sound OFF. The voiceover is added in Remotion.

**Drop-in:** save each finished clip as `public/broll/<id>.mp4` and add `"broll": "broll/<id>.mp4"` to that beat in `public/script.json`, then re-render. Text, subtitles and the end card are added automatically, so **never put text in the generated footage**.

---

## Global style (append to every IMAGE prompt)

> Photorealistic cinematic medical documentary still, shot on ARRI Alexa 65 with a 100mm macro lens, shallow depth of field, soft diffused key light, subtle teal-and-warm colour grade with deep navy shadows and gentle pink highlights, fine film grain, high dynamic range, ultra-detailed skin and tissue texture, 9:16 vertical composition with the subject in the middle third and clean empty space at top and bottom for captions.

## Global negative prompt

> text, letters, watermark, logo, captions, UI, blood, gore, open wound, needles piercing the eye, distorted anatomy, extra pupils, mismatched irises, cartoon, illustration, 3D render look, plastic skin, oversaturated, harsh flash, lens distortion, blurry subject, low resolution

## Recurring patient (keep consistent in shots 1, 7, 8)

> Mr. Singh: a 68-year-old Punjabi Sikh man, warm brown eyes, neatly tied navy-blue turban, full white beard, gentle deep smile lines and crow's-feet, white cotton kurta.

Generate a frontal portrait of him first and use it as the character/face reference in every shot he appears in.

---

## 1 · hook (0:00–0:07)
VO: *"Agar aapke ghar mein kisi ka motiyabind ka operation hone wala hai…"*

**Image prompt**
> Extreme macro close-up of the right eye of a 68-year-old Punjabi Sikh man (Mr. Singh), warm brown iris with detailed crypts and fibres, a dense milky-white cataract clouding the pupil, grey lower lashes, fine wrinkled skin around the eye, a soft catchlight from a window at upper left. The eye fills the middle of the frame; the top and bottom of the frame fall into soft dark skin tones. Quiet, intimate, slightly melancholic mood.

**Video prompt**
> Very slow cinematic push-in toward the cloudy pupil. The man blinks once, naturally and slowly, at around 3 seconds. Tiny involuntary eye movements, the catchlight shimmers subtly. Camera locked except for the smooth push. No other movement.

## 2 · iol (0:07–0:14)
VO: *"…dhundhle lens ko nikaalkar, aankh mein ek naya lens lagaya jaata hai, jise IOL kehte hain."*

**Image prompt**
> Macro shot of a transparent foldable intraocular lens (IOL): a 6 mm clear acrylic optic disc with two thin C-shaped haptic arms, held delicately at its edge by fine titanium micro-forceps in a gloved hand (pale blue nitrile glove). Behind it, a blurred surgical microscope and a cool blue operating-theatre glow. The lens catches crisp specular highlights; its edges refract the light. Clean, sterile, premium, hopeful.

**Video prompt**
> The forceps rotate the lens slowly by about 30 degrees, so light glides across the optic and refracts through it. Slow rack focus from the forceps tip to the lens centre. Gentle push-in. Smooth and steady, with no hand shake.

## 3 · types (0:14–0:23)
VO: *"Monofocal, toric, multifocal… sabse mehenga lens hamesha sabse sahi nahin hota."*

**Image prompt**
> Three clear intraocular lenses lying side by side on a frosted white glass surface: the left one plain and smooth (monofocal), the middle one with three tiny alignment dots on each side of the optic (toric), the right one with fine concentric diffractive rings across the optic (multifocal). Each has two curved haptic loops. Soft overhead studio light, gentle blue-grey gradient background, delicate reflections on the glass. Luxury product photography, extremely sharp, macro.

**Video prompt**
> Slow lateral dolly from left to right across the three lenses, with a slight focus pull landing on each lens in turn. Light sweeps across the multifocal rings, creating a soft rainbow shimmer. Very calm, elegant motion.

## 4 · retina (0:23–0:30)
VO: *"Agar retina ya glaucoma jaisi koi samasya hai, to kai baar saadharan monofocal lens hi behtar rehta hai."*

**Image prompt**
> A clinical fundus photograph of a human retina filling a circular frame on a black background: orange-red retinal tissue, branching dark-red arteries and veins radiating from a bright pale-yellow optic disc on the right, a darker macula in the centre with a few subtle yellow drusen spots, slight optic-cup enlargement. Authentic ophthalmic imaging look, ultra-detailed vessels.

**Video prompt**
> Slow, smooth zoom from the full circular fundus toward the macula and optic disc. A faint scanning-light pulse passes across the retina once. Vessels stay perfectly still; motion comes only from the camera.

## 5 · toric (0:30–0:36)
VO: *"Agar aankh mein cylinder number zyada hai, to toric lens se chashme par nirbharta kam ho sakti hai."*

**Image prompt**
> Inside a modern ophthalmology clinic in Punjab: an elderly Indian woman in a pale pink dupatta sits behind a phoropter. A young male ophthalmologist in a white coat (dark beard, navy tie) adjusts the cylinder dial with two fingers. Seen from a three-quarter side angle; a bright eye chart glows out of focus in the background. Cool clean clinic light with warm skin tones. Calm, professional, reassuring.

**Video prompt**
> The doctor slowly turns the phoropter dial. The woman's expression shifts from squinting to a soft, relieved smile. Gentle push-in toward her face. Subtle natural motion only.

## 6 · night (0:36–0:43)
VO: *"…jo log raat mein zyada gaadi chalaate hain, unke liye glare aur halos ko bhi dhyan mein rakhna zaroori hai."*

**Image prompt**
> Driver's point of view from inside a car at night on a two-lane Punjab highway after light rain. Wet asphalt reflects the lights; raindrops sit on the windshield. Two oncoming headlights and several sodium-orange streetlamps each bloom into large soft halos with starburst rays, simulating post-surgery glare. The dark dashboard silhouette sits at the bottom of the frame. Moody, cinematic, deep navy and amber palette.

**Video prompt**
> Slow forward driving motion. The oncoming headlights approach and swell, and their halos and starburst rays expand and flicker. Raindrops on the windshield catch the light. The lane markings stream past. Steady camera, no shake.

## 7 · lifestyle (0:43–0:50)
VO: *"Isliye lens, aapki aankh ki jaanch, aapke kaam aur aapki dincharya dekhkar chuna jaana chahiye."*

**Image prompt**
> Mr. Singh (68, Punjabi Sikh, navy turban, white beard, white kurta) sits on a wooden chair by a sunlit window in his home in Batala, reading a Punjabi newspaper. A steel tumbler of chai rests on a side table and a smartphone lies beside it. Warm golden morning light, sheer curtains, soft dust in the light beams. Lived-in, dignified, peaceful.

**Video prompt**
> Mr. Singh lowers the newspaper, glances at the phone, then looks up toward the window with a gentle, contented smile. Slow push-in. Sunbeams and floating dust drift naturally.

## 8 · right (0:50–0:56)
VO: *"Sahi lens wahi hai, jo aapki aankhon ke liye sahi ho — na ki sirf sabse mehenga."*

**Image prompt**
> Extreme macro close-up of Mr. Singh's right eye after surgery, the same eye as shot 1: now crystal clear, with a deep black pupil, a vivid warm-brown iris with sharp detail, a bright natural catchlight, and the crow's-feet lifted by a smile. Warm golden light. Mirror the composition of shot 1 exactly so the before/after cut lands.

**Video prompt**
> Very slow push-in. The eye crinkles into a smile, the pupil contracts slightly in the light, and the catchlight glints. Hopeful and bright.

## 9 · cta (0:56–1:03)
VO: *"…yeh jaanne ke liye comment mein LENS likhiye."*

**Image prompt**
> A single clear intraocular lens floating in mid-air at the centre of the frame against a deep navy-blue void. Soft magenta-pink rim light outlines its haptic loops. A faint bokeh of tiny floating particles surrounds it, and refractions sparkle through the optic. Minimal, premium, macro product hero shot.

**Video prompt**
> The lens rotates slowly through about 90 degrees on its vertical axis, so the pink rim light travels across its edges. Particles drift gently upward. Slow push-in. Seamless and loopable.

---

## Credit estimate (invideo, Kling 3.0, no sound)
- 1080p: 4.48 credits/s → 9 × 8 s ≈ **323 credits**
- 720p: 3.36 credits/s → 9 × 8 s ≈ **242 credits**
- Keyframe images cost extra. Budget about 20% for retakes.

---

# Round 2: surgery & story shots (A–E)

Same workflow and global style as above: make the keyframe image first, then animate it image-to-video. Settings: 9:16, 1080p, 5 s, sound off. For the surgery shots (B, C), add this to the global negative prompt:

> blood, gore, red fluid, needle stabbing the eye, scalpel cutting, large incision, open wound, bloodshot eye, swollen eyelid, distorted iris, double pupil, misshapen eyeball, cartoon, CGI look

## A · Cataract eye: line 1, second half ("…ਲੈਂਜ਼ ਚੁਣਨ ਤੋਂ ਪਹਿਲਾਂ… ਇਹ ਜ਼ਰੂਰ ਸੁਣੋ")

**Image prompt**
> Extreme macro close-up of the right eye of Mr. Singh, a 68-year-old Punjabi Sikh man with a navy turban edge just visible at the top of frame. Warm brown iris with detailed crypts and fibres; the pupil filled by a dense, pearly, milky-white mature cataract that looks hazy and opaque, clearly cloudy. Grey lower lashes, fine wrinkles and crow's-feet, a few silver eyebrow hairs. A soft window catchlight at upper left sits on the cornea, but the light scatters dully inside the cloudy lens. Shallow depth of field: the iris is razor sharp and the skin falls off softly. Muted warm skin tones with a cool teal shadow grade. Quiet, slightly melancholic. 100mm macro, f/4, photoreal medical documentary still, 9:16.

**Video prompt**
> Very slow, smooth push-in toward the cloudy pupil. At about 2 seconds the man blinks once, slowly and naturally, eyelids closing fully and reopening. Tiny involuntary eye movements; the catchlight shimmers faintly. Camera otherwise locked, no shake. Calm, contemplative pace.

## B · Phaco surgery, removing the cloudy lens: line 2 ("ਧੁੰਦਲੇ ਲੈਂਜ਼ ਨੂੰ ਕੱਢ ਕੇ")

**Image prompt**
> View straight down through an ophthalmic operating microscope during modern cataract surgery. The eye fills the frame, held open by a thin stainless-steel wire eyelid speculum, with a sterile blue drape around it. The iris is dilated wide; inside the pupil sits the cloudy, milky-white cataract lens. A slim titanium phacoemulsification probe with a silicone sleeve enters from the right through a tiny 2 mm clear-corneal incision at the edge of the cornea; a fine second instrument (chopper) enters from the left. Bright, even coaxial microscope light gives the characteristic warm orange "red reflex" glow behind the lens. The cornea is perfectly clear and glossy. Clean sterile field, no blood, highly realistic surgical footage look, crisp focus, 9:16.

**Video prompt**
> The probe tip gently moves inside the pupil and the cloudy white lens material breaks into small soft fragments that are smoothly drawn into the probe tip. Over 5 seconds the pupil progressively changes from milky white to a clear, glowing orange-red reflex. Instruments move slowly and precisely, in small controlled motions. Camera completely steady with a very slight slow zoom. No blood, no sudden movements.

## C · New lens unfolding inside the eye: line 2 ("ਨਵਾਂ ਲੈਂਜ਼ ਪਾਇਆ ਜਾਂਦਾ ਹੈ… ਆਈ-ਓ-ਐੱਲ")

**Image prompt**
> Operating-microscope view through a wide, clear, dilated pupil with a glowing orange-red reflex. The fine tip of a slim transparent lens injector cartridge rests at the clear-corneal incision on the right edge of the cornea. Emerging from it, a folded, crystal-clear acrylic intraocular lens has two thin curved C-shaped haptic arms just starting to spread. Light refracts through the folded optic, creating soft rainbow edges. The iris is warm brown and sharply detailed, the cornea glossy. Clean, sterile, no blood, soft blue-white microscope light mixed with the warm reflex. Photoreal surgical macro, 9:16.

**Video prompt**
> The folded lens slowly glides into the pupil and gracefully unfolds like a flower opening: the optic flattens into a perfect clear circle and the two haptic arms unfurl and settle, centring the lens behind the pupil. The light through the optic sharpens into a clean bright reflex. Slow, smooth, satisfying motion. Camera locked with a gentle slow push-in. No blood, no fast movement.

## D · Surgeon in the operating theatre: line 7 ("ਤੁਹਾਡੀ ਅੱਖ ਦੀ ਜਾਂਚ…")

**Image prompt**
> A modern ophthalmic operating theatre in Punjab. An Indian eye surgeon in his early 30s, with a neat dark beard visible around the edges of a light-blue surgical mask, wearing navy scrubs and a navy surgical cap, sits at a ceiling-mounted operating microscope with both eyes to the eyepieces. Beside him, a phacoemulsification machine's touchscreen glows with soft teal and white readouts; a scrub nurse in green is softly out of focus in the background. Cool teal ambient light with a warm key light on his face, dust-free and immaculate. Low angle from beside the monitor, shallow depth of field, cinematic, photoreal, 9:16.

**Video prompt**
> Slow dolly-in from behind the phaco machine toward the surgeon. He makes small, precise adjustments to the microscope focus knob with gloved fingers, then lifts his eyes from the eyepieces for a moment, calm and focused, and looks back in. The monitor readouts flicker subtly. Smooth, steady camera, no shake, quiet confident mood.

## E · Patch-removal reveal: line 8 ("ਸਹੀ ਲੈਂਜ਼ ਉਹੀ ਹੈ…")

**Image prompt**
> A bright, clean post-operative room at an eye hospital. Mr. Singh (68, Punjabi Sikh, navy-blue turban, full white beard, white cotton kurta) sits on the edge of a clinic chair. A female nurse in a light-blue uniform gently lifts a clear plastic protective eye shield away from his right eye; his adult daughter in a soft peach salwar kameez stands beside him, hand on his shoulder, watching hopefully. Warm daylight through a window, soft background bokeh, natural skin texture. Medium close-up favouring his face, photoreal, 9:16.

**Video prompt**
> The nurse fully removes the eye shield. Mr. Singh blinks twice slowly, looks around the room as his eyes adjust, then turns to his daughter and breaks into a wide, emotional smile; she smiles back with teary eyes. Slow push-in toward his face. Natural, gentle movement, warm and uplifting.

## Mr. Singh consistency
For A and E, upload the Mr. Singh portrait (the first frame of the existing hook clip) as the character/face reference. That way it's the same man who appears in the hook.
