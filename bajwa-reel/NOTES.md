# Bajwa Hospital (Batala) – Cataract lens reel

**Reel:** `bajwa-reel/out/bajwa-hospital-cataract-lens-reel.mp4` — 1080×1920, 30fps, 65s, Hindi voiceover, Roman-Hindi subtitles, ambient pad, end card.

**Modelled on:** instagram.com/reel/DgNE3GnhJ5i (@drmurkute.eyecare) — a 51s Hindi doctor-education reel: 11 slow push-in AI clips, no on-screen text, handle watermark, and a 'comment PREMIUM' call to action. This reel keeps the format and topic, with new wording and visuals.

**Hospital details (from bajwahospital.in):** Bajwa Hospital, 377 Qadian Road, Urban Estate, Batala, Punjab 143505 · 98140 99455 · Dr. R.S. Bajwa (phaco surgeon, 40+ yrs) · Dr. Suraj Bajwa (phaco & medical retina). Logo and doctor photos are from the site.

**Before posting:** have a Bajwa ophthalmologist approve the medical claims. The voice is Google TTS; a recorded doctor voiceover would land better. Swap the subtitles if needed.

## Script

| # | Hindi VO | English | Optional photoreal AI-clip prompt (Kling/Veo/Sora) |
|---|---|---|---|
| 1 | अगर आपके घर में किसी का मोतियाबिंद का ऑपरेशन होने वाला है, तो लेंस चुनने से पहले यह ज़रूर सुनिए। | If someone at home is getting cataract surgery, listen to this before choosing the lens. | Extreme macro close-up of an elderly Indian man's brown eye, milky-white cataract clouding the pupil, soft clinical light, slow push-in, 9:16, photoreal |
| 2 | ऑपरेशन में धुंधले लेंस को निकालकर, आँख में एक नया लेंस लगाया जाता है, जिसे आई ओ एल कहते हैं। | The cloudy lens is removed and a new artificial lens — an IOL — is placed in the eye. | Macro shot of a clear foldable intraocular lens held in surgical forceps over an eye, gentle rack focus, cool blue operating-room light, 9:16 |
| 3 | मोनोफोकल, टोरिक, मल्टीफोकल, कई तरह के लेंस आते हैं, और सबसे महंगा लेंस हमेशा सबसे सही नहीं होता। | Monofocal, toric, multifocal — and the most expensive lens isn't always the right one. | Three intraocular lenses (plain, toric with axis dots, diffractive multifocal rings) on a frosted glass surface, slow dolly, studio lighting, 9:16 |
| 4 | अगर रेटिना या ग्लूकोमा जैसी कोई समस्या है, तो कई बार साधारण मोनोफोकल लेंस ही बेहतर रहता है। | With retina problems or glaucoma, a standard monofocal lens is often the better choice. | Fundus photograph of a human retina, orange-red with branching vessels and bright optic disc, slow zoom toward the macula, 9:16 |
| 5 | अगर आँख में सिलेंडर नंबर ज़्यादा है, तो टोरिक लेंस से चश्मे पर निर्भरता कम हो सकती है। | With a high cylinder number, a toric lens can reduce dependence on glasses. | Eye chart seen through astigmatic blur, letters stretched horizontally, slowly snapping into sharp focus, 9:16 |
| 6 | और जो लोग रात में ज़्यादा गाड़ी चलाते हैं, उनके लिए ग्लेयर और हेलोज़ को भी ध्यान में रखना ज़रूरी है। | If you drive a lot at night, glare and halos must be considered too. | POV from a car windshield at night in light rain, oncoming headlights and streetlamps with strong halos and starburst glare, 9:16 |
| 7 | इसलिए लेंस, आपकी आँख की जाँच, आपके काम और आपकी दिनचर्या देखकर चुना जाना चाहिए। | So the lens should be chosen based on your eye exam, your work and your daily routine. | Indian grandfather in Batala reading a newspaper by a window, then checking his phone, warm natural light, 9:16 |
| 8 | सही लेंस वही है, जो आपकी आँखों के लिए सही हो, न कि सिर्फ़ सबसे महंगा। | The right lens is the one right for your eyes — not just the most expensive. | Close-up of the same elderly man's clear brown eye, crisp and bright, smiling crow's-feet, slow push-in, 9:16 |
| 9 | लेंस चुनने से पहले डॉक्टर से कौन से सवाल पूछने चाहिए, यह जानने के लिए कमेंट में लेंस लिखिए। | Want the questions to ask your doctor before choosing a lens? Comment LENS. | Glowing intraocular lens rotating slowly against a dark navy background with soft pink rim light, 9:16 |

## Re-render

```bash
cd bajwa-reel && npm i
npx remotion studio            # preview / edit
npx remotion render BajwaEyeReel out/bajwa-hospital-cataract-lens-reel.mp4
```

Voice lines live in `public/vo_*.mp3`; scene timing follows `public/script.json` durations automatically.
