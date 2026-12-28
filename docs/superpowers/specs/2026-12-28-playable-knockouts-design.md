# Playable knockout version

**Why:** prove the fight feels good in the approved Ember / Lit Shadow look before adding more content.

**In:** Ashwalker vs Gatebreaker, one arena, run / double jump / dodge / light / heavy / rising strike, rising damage and knockback, three lives, two players on one keyboard, computer opponent at three levels, touch controls.
**Out for now:** Tidecaller and Rookwarden as playable, online play, story, unlocks.

**Approaches:** knockouts with rising damage (chosen: floating platforms only matter if you can fall) vs health bars and rounds.

**Shape:** `game/sim.js` is the rules only: fixed 60 steps a second, no drawing, same input gives same result. `game/game.js` draws it, reads input and plays sound, reusing `art-direction/`. Browser-only, no build step.

## Change: Tekken-style combat (requested during the build)
Punch, kick, weapon, block, jump. Strings (punch-punch-punch, punch-punch-kick, kick-kick), a launcher into juggles, a low sweep, high / mid / low hits with standing and crouching block, knockdowns, heavier movement.
Knockouts stay as the way to win: only finishers grow with damage, so combos build the number and finishers send people flying. "Light" and "dodge" buttons are replaced; dodge is now block + direction.
