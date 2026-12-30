"""The seven riders. Everything that makes one person different from another is here."""
# macro: 0..1 sliders. face: MakeHuman target -> amount. wear: asset folder -> options (tint = cloth colour, sRGB 0..1)
C = {
 'jaggi': dict(
   macro=dict(gender=1, age=.5, muscle=.72, weight=.6, height=.56, proportions=.6, race=(.12, .8, .08)),
   face={'nose/nose-hump-incr': .45, 'nose/nose-scale-vert-incr': .3, 'chin/chin-width-incr': .4, 'head/head-square': .3},
   skin='young_caucasian_male', tone=(.66, .47, .35), brow='eyebrow006', hair=None, turban=(.78, .36, .03), beard=dict(len=.034, n=13000, col=(.018, .012, .009)),
   wear={'male_casualsuit05': {}, 'toigo_ankle_boots_male': {'tint': (.035, .022, .015)}}, stand='wide'),
 'meera': dict(
   macro=dict(gender=0, age=.47, muscle=.6, weight=.45, height=.55, proportions=.7, race=(.2, .65, .15)),
   face={'nose/nose-scale-horiz-incr': .2, 'mouth/mouth-lowerlip-volume-incr': .4, 'cheek/{}-cheek-bones-incr': .4, 'eyes/{}-eye-scale-incr': .35},
   skin='toigo_light_skin_female_bronze', tone=(.64, .455, .335), brow='eyebrow010', hair='braid01', haircol=(.03, .02, .016),
   wear={'elvs_hooded_sweat_jacket1': {'tint': (.80, .22, .03)}, 'punkduck_female_tight_jeans': {}, 'punkduck_running_shoes_01': {}}, stand='hip'),
 'kabir': dict(
   macro=dict(gender=1, age=.45, muscle=.62, weight=.4, height=.6, proportions=.75, race=(.2, .55, .25)),
   face={'nose/nose-width2-incr': .25, 'head/head-oval': .4, 'mouth/mouth-scale-horiz-incr': .2, 'chin/chin-prominent-incr': .2},
   skin='young_caucasian_male2', tone=(.60, .42, .31), brow='eyebrow007', hair='short02', haircol=(.022, .016, .012), beard=dict(col=(.03, .02, .015), paint=.5),
   wear={'elvs_male_shirt_untucked_bd1': {'tint': (.022, .07, .085)}, 'mindfront_male_trousers_1': {}, 'culturalibre_sneakers': {}}, stand='relax'),
 'zoya': dict(
   macro=dict(gender=0, age=.44, muscle=.5, weight=.38, height=.62, proportions=.8, race=(.12, .85, .03)),
   face={'nose/nose-hump-incr': .25, 'nose/nose-width1-decr': .3, 'mouth/mouth-upperlip-volume-incr': .3, 'eyes/{}-eye-scale-incr': .3, 'head/head-diamond': .3},
   skin='young_asian_female', tone=(.60, .43, .325), brow='eyebrow009', hair='long01', haircol=(.028, .016, .012),
   wear={'mindfront_knitted_sweater_02': {'tint': (.33, .03, .05)}, 'punkduck_female_tight_jeans': {'tint': (.035, .035, .045)}, 'mindfront_shoes_biker_boots_female': {}}, stand='cross'),
 'bunty': dict(
   macro=dict(gender=1, age=.6, muscle=.45, weight=.92, height=.45, proportions=.3, race=(.2, .65, .15)),
   face={'head/head-fat-incr': .6, 'nose/nose-scale-horiz-incr': .4, 'chin/chin-height-decr': .2, 'nose/nose-volume-incr': .3},
   skin='middleage_caucasian_male', tone=(.66, .47, .35), brow='eyebrow011', hair='short04', haircol=(.02, .015, .012), beard=dict(len=.011, n=3500, col=(.02, .014, .01), only='tache'),
   wear={'namuhekam_male_polo_shirt': {'tint': (.018, .075, .035)}, 'punkduck_male_classic_jeans': {}, 'shoes03': {}}, stand='wide'),
 'tara': dict(
   macro=dict(gender=0, age=.5, muscle=.72, weight=.5, height=.52, proportions=.6, race=(.15, .5, .35)),
   face={'mouth/mouth-scale-horiz-incr': .3, 'nose/nose-width3-incr': .3, 'cheek/{}-cheek-bones-incr': .5, 'mouth/mouth-lowerlip-volume-incr': .3},
   skin='toigo_light_skin_female_bronze', tone=(.50, .345, .255), brow='eyebrow012', hair='ponytail01', haircol=(.022, .016, .013),
   wear={'male_worksuit01': {'tint': (.055, .085, .13)}, 'toigo_ankle_boots_male': {}}, stand='hip'),
 'rafiq': dict(
   macro=dict(gender=1, age=.86, muscle=.45, weight=.42, height=.5, proportions=.4, race=(.15, .7, .15)),
   face={'nose/nose-hump-incr': .5, 'nose/nose-scale-vert-incr': .4, 'cheek/{}-cheek-volume-decr': .4, 'eyes/{}-eye-bag-incr': .4},
   skin='old_caucasian_male', tone=(.58, .41, .30), brow='eyebrow011', browcol=(.35, .33, .31), hair='short01', haircol=(.36, .35, .34), beard=dict(len=.016, n=9000, paint=.55, col=(.42, .40, .38)),
   wear={'elvs_male_shirt_untucked_bd1': {'tint': (.27, .17, .075)}, 'toigo_wool_pants': {'tint': (.045, .042, .04)}, 'mindfront_shoes_oxford_male': {}}, stand='relax'),
}
