#include <assert.h>
#include <stdio.h>
#include "strip_patterns.h"

static void expect(const struct strip_color *p, int count, uint8_t r, uint8_t g, uint8_t b)
{
    for (int i = 0; i < STRIP_PIXELS; ++i) {
        assert(p[i].r == (i < count ? r : 0));
        assert(p[i].g == (i < count ? g : 0));
        assert(p[i].b == (i < count ? b : 0));
    }
}
int main(void)
{
    struct strip_state s = {.slot=-1, .phase=POUCH_JOINING};
    struct strip_color p[STRIP_PIXELS];
    strip_render(&s, POUCH_JOINING, 3, -1, 0, p);
    expect(p, 1, STRIP_LEVEL, STRIP_LEVEL, 0);
    strip_render(&s, POUCH_JOINING, 3, -1, 7*STRIP_STEP_MS, p);
    expect(p, 8, STRIP_LEVEL, STRIP_LEVEL, 0);
    strip_render(&s, POUCH_JOINING, 3, -1, 9*STRIP_STEP_MS, p);
    expect(p, 0, 0, 0, 0);
    for (int slot=0; slot<8; ++slot) {
        strip_render(&s, POUCH_JOINED, 3, slot, 2000+slot*10, p);
        expect(p, slot+1, STRIP_LEVEL, 0, STRIP_LEVEL);
    }
    strip_render(&s, POUCH_ACTIVE, 3, 7, 2200, p);
    expect(p, 8, STRIP_LEVEL, 0, STRIP_LEVEL); /* identity remains briefly visible */
    strip_render(&s, POUCH_ACTIVE, 3, 7, 5000, p);
    expect(p, 8, 0, STRIP_LEVEL, 0);
    /* Exactly three white ON phases, separated by OFF, before the new color. */
    for (int life = 2; life >= 1; --life) {
        int64_t start = life == 2 ? 5010 : 6220;
        int white_phases = 0;
        for (int half = 0; half < 6; ++half) {
            strip_render(&s, POUCH_ACTIVE, life, 7, start + half * STRIP_HIT_FLASH_MS, p);
            assert(strip_hit_on(&s, start + half * STRIP_HIT_FLASH_MS) == (half % 2 == 0));
            assert(strip_hit_on(&s, start + (half + 1) * STRIP_HIT_FLASH_MS - 1) == (half % 2 == 0));
            if (half % 2 == 0) {
                expect(p, 8, STRIP_LEVEL, STRIP_LEVEL, STRIP_LEVEL);
                white_phases++;
            } else expect(p, 0, 0, 0, 0);
        }
        assert(white_phases == 3);
        strip_render(&s, POUCH_ACTIVE, life, 7, start + STRIP_HIT_EFFECT_MS - 1, p);
        expect(p, 0, 0, 0, 0);
        strip_render(&s, POUCH_ACTIVE, life, 7, start + STRIP_HIT_EFFECT_MS, p);
        assert(!strip_hit_on(&s, start + STRIP_HIT_EFFECT_MS));
        expect(p, 8, life == 1 ? STRIP_LEVEL : 0, 0, life == 2 ? STRIP_LEVEL : 0);
    }
    strip_render(&s, POUCH_ACTIVE, 0, 7, 7430, p);
    assert(!strip_hit_on(&s, 7430));
    expect(p, 8, STRIP_LEVEL, STRIP_LEVEL, STRIP_LEVEL); /* elimination is steady white */
    strip_render(&s, POUCH_ACTIVE, 0, 7, 7430+7*STRIP_STEP_MS, p);
    expect(p, 8, STRIP_LEVEL, STRIP_LEVEL, STRIP_LEVEL);
    strip_render(&s, POUCH_ACTIVE, 0, 7, 7430+9*STRIP_STEP_MS, p);
    expect(p, 8, STRIP_LEVEL, STRIP_LEVEL, STRIP_LEVEL);
    assert(!strip_hit_on(&s, 7430+9*STRIP_STEP_MS));
    strip_render(&s, POUCH_ACTIVE, 3, 7, 9000, p);
    expect(p, 8, 0, STRIP_LEVEL, 0);
    strip_render(&s, POUCH_JOINING, 3, -1, 9010, p);
    expect(p, 1, STRIP_LEVEL, STRIP_LEVEL, 0);
    strip_render(&s, POUCH_JOINED, 3, 0, 9020, p);
    expect(p, 1, STRIP_LEVEL, 0, STRIP_LEVEL);
    strip_render(&s, POUCH_ACTIVE, 2, 0, 9030, p);
    expect(p, 8, STRIP_LEVEL, STRIP_LEVEL, STRIP_LEVEL); /* hit overrides identity */
    strip_render(&s, POUCH_ACTIVE, 3, 0, 9040, p);
    assert(!strip_hit_on(&s, 9040));
    expect(p, 8, 0, STRIP_LEVEL, 0); /* reset cancels an unfinished effect */
    strip_render(&s, POUCH_ACTIVE, 2, 0, 9050, p);
    expect(p, 8, STRIP_LEVEL, STRIP_LEVEL, STRIP_LEVEL);
    strip_render(&s, POUCH_JOINING, 2, -1, 9060, p);
    assert(!strip_hit_on(&s, 9060));
    expect(p, 1, STRIP_LEVEL, STRIP_LEVEL, 0); /* disconnect cancels the effect */
    strip_render(&s, POUCH_JOINED, 1, 1, 9070, p);
    expect(p, 2, STRIP_LEVEL, 0, STRIP_LEVEL); /* rejoining with fewer lives is not a hit */
    puts("Strip patterns passed: rollcall, 8 player IDs, lives, 3 synchronized white flashes/beeps, elimination, reset, reconnect.");
}
