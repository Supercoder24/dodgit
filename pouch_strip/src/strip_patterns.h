#ifndef DODGIT_STRIP_PATTERNS_H
#define DODGIT_STRIP_PATTERNS_H
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include "pouch_fsm.h"

#define STRIP_PIXELS 8
#define STRIP_LEVEL 24 /* modest brightness, not full-power RGB */
#define STRIP_STEP_MS 120
#define STRIP_IDENTITY_MS 2000
#define STRIP_HIT_FLASH_MS 200
#define STRIP_HIT_FLASHES 3
#define STRIP_HIT_EFFECT_MS (STRIP_HIT_FLASH_MS * 2 * STRIP_HIT_FLASHES)
struct strip_color { uint8_t r, g, b; };

struct strip_state {
    bool connected;
    int slot;
    uint8_t lives;
    enum pouch_phase phase;
    int64_t phase_start;
    int64_t identity_until;
    int64_t zero_start;
    bool hit_effect;
    int64_t hit_start;
};

/* One timing source gates both the white pixels and the hardware PWM tone. */
static inline bool strip_hit_on(const struct strip_state *s, int64_t now)
{
    int64_t age = now - s->hit_start;
    return s->hit_effect && age >= 0 && age < STRIP_HIT_EFFECT_MS &&
           (age / STRIP_HIT_FLASH_MS) % 2 == 0;
}

static inline void strip_fill(struct strip_color pixels[STRIP_PIXELS], unsigned count,
                               struct strip_color color)
{
    memset(pixels, 0, sizeof(*pixels) * STRIP_PIXELS);
    if (count > STRIP_PIXELS) count = STRIP_PIXELS;
    for (unsigned i = 0; i < count; ++i) pixels[i] = color;
}

/* Fill from the DIN end toward the far end, then blink all eight twice. */
static inline void strip_chase(struct strip_color pixels[STRIP_PIXELS], int64_t elapsed,
                                struct strip_color color)
{
    unsigned step = (unsigned)(elapsed / STRIP_STEP_MS) % 12;
    unsigned count = step < STRIP_PIXELS ? step + 1 : (step % 2 == 0 ? STRIP_PIXELS : 0);
    strip_fill(pixels, count, color);
}

static inline void strip_render(struct strip_state *s, enum pouch_phase phase,
                                 uint8_t lives, int slot, int64_t now,
                                 struct strip_color pixels[STRIP_PIXELS])
{
    const struct strip_color green = {0, STRIP_LEVEL, 0};
    const struct strip_color yellow = {STRIP_LEVEL, STRIP_LEVEL, 0};
    const struct strip_color red = {STRIP_LEVEL, 0, 0};
    const struct strip_color blue = {0, 0, STRIP_LEVEL};
    const struct strip_color purple = {STRIP_LEVEL, 0, STRIP_LEVEL};
    const struct strip_color white = {STRIP_LEVEL, STRIP_LEVEL, STRIP_LEVEL};
    bool connected = (phase == POUCH_JOINED || phase == POUCH_ACTIVE) && slot >= 0;
    if (!connected || !s->connected || slot != s->slot || lives > s->lives || !lives) {
        s->hit_effect = false;
    }
    if (connected && s->connected && slot == s->slot && phase == POUCH_ACTIVE &&
        lives > 0 && lives < s->lives) {
        s->hit_effect = true;
        s->hit_start = now;
    }
    if (s->hit_effect && now - s->hit_start >= STRIP_HIT_EFFECT_MS) s->hit_effect = false;
    if (phase != s->phase) s->phase_start = now;
    if (connected && (!s->connected || slot != s->slot)) s->identity_until = now + STRIP_IDENTITY_MS;
    if (lives < s->lives) s->identity_until = 0; /* hit feedback overrides identity */
    if (!lives && (s->lives || !s->connected)) s->zero_start = now;
    s->connected = connected;
    s->slot = slot;
    s->lives = lives;
    s->phase = phase;

    if (!connected) {
        strip_chase(pixels, now - s->phase_start, yellow);
    } else if (phase == POUCH_ACTIVE && !lives) {
        strip_fill(pixels, STRIP_PIXELS, white);
    } else if (s->hit_effect) {
        /* Timestamp-based: never sleep or delay the pouch's radio replies. */
        bool on = strip_hit_on(s, now);
        strip_fill(pixels, on ? STRIP_PIXELS : 0, white);
    } else if (phase == POUCH_JOINED || now < s->identity_until) {
        strip_fill(pixels, (unsigned)slot + 1, purple);
    } else if (lives >= 3) {
        strip_fill(pixels, 8, green);
    } else if (lives == 2) {
        strip_fill(pixels, 8, blue);
    } else {
        strip_fill(pixels, 8, red);
    }
}
#endif
