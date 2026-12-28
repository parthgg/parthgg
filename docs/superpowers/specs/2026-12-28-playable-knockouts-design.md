# Playable knockout version

**Why:** prove the fight feels good in the approved Ember / Lit Shadow look before adding more content.

**In:** Ashwalker vs Gatebreaker, one arena, run / double jump / dodge / light / heavy / rising strike, rising damage and knockback, three lives, two players on one keyboard, computer opponent at three levels, touch controls.
**Out for now:** Tidecaller and Rookwarden as playable, online play, story, unlocks.

**Approaches:** knockouts with rising damage (chosen: floating platforms only matter if you can fall) vs health bars and rounds.

**Shape:** `game/sim.js` is the rules only: fixed 60 steps a second, no drawing, same input gives same result. `game/game.js` draws it, reads input and plays sound, reusing `art-direction/`. Browser-only, no build step.

## Change: Tekken-style combat (requested during the build)
Punch, kick, weapon, block, jump. Strings (punch-punch-punch, punch-punch-kick, kick-kick), a launcher into juggles, a low sweep, high / mid / low hits with standing and crouching block, knockdowns, heavier movement.
Knockouts stay as the way to win: only finishers grow with damage, so combos build the number and finishers send people flying. "Light" and "dodge" buttons are replaced; dodge is now block + direction.

## Change: landscape and grounded physics (requested after first playtest build)
Phones held upright show the game turned on its side; narrow desktop windows letterbox to 16:9.
Removed double jump, wall jump and air dodge. Added: jump crouch and committed arcs, momentum and skidding, squared-up facing with slower back-walk, ledge hang and climb, bodies that rotate from where they were hit, bounce, slide, lie flat and get up, extra force from running blows, spring-driven poses, slow motion on heavy finishers.

## Change: make it fun (playtest feedback: "just punching, kicking, falling down")
- Four playable fighters, each with a power (30 energy) and an ultimate (full energy).
- Tower run: seven repeating floors (swarms, duels, two on one, a giant boss), one of three abilities after each floor, best floor remembered.
- Bombs that can be hit at rivals, healing and energy pickups, perfect blocks, multi-knockout calls, drums that follow the fight.
- The rules now support any number of fighters on two teams. Shades are drawn as flat silhouettes to keep swarms cheap.
