/* Add-on display backend. Original pouch sources remain unchanged. */
#include <zephyr/kernel.h>
#include <zephyr/drivers/led_strip.h>
#include <string.h>
#include "display.h"
#include "strip_patterns.h"
#include "hit_buzzer.h"

static const struct device *const strip = DEVICE_DT_GET(DT_CHOSEN(zephyr_led_strip));
BUILD_ASSERT(DT_PROP(DT_CHOSEN(zephyr_led_strip), chain_length) == STRIP_PIXELS);
static struct strip_state state;
static struct strip_color shown[STRIP_PIXELS];
static bool has_frame;
static int64_t retry_at;
static bool reported_error;

bool __real_display_init(void);
void __real_display_update(enum pouch_phase phase, uint8_t lives, int64_t now_ms);

bool __wrap_display_init(void)
{
    if (!__real_display_init()) return false;
    if (!device_is_ready(strip)) {
        printk("LED strip on J10 pin 15 (P0.28) is not ready\n");
        return false;
    }
    struct led_rgb off[STRIP_PIXELS] = {0};
    int rc = led_strip_update_rgb(strip, off, STRIP_PIXELS);
    if (rc) {
        printk("LED strip init failed: %d\n", rc);
        return false;
    }
    state = (struct strip_state){.slot = -1, .phase = POUCH_JOINING};
    hit_buzzer_init();
    has_frame = false;
    printk("LED strip: 8 WS2812 pixels on J10 pin 15 (P0.28)\n");
    return true;
}

void __wrap_display_update(enum pouch_phase phase, uint8_t lives, int64_t now_ms)
{
    /* Existing D9/D10 and other onboard LEDs retain their original patterns. */
    __real_display_update(phase, lives, now_ms);
    struct strip_color frame[STRIP_PIXELS];
    strip_render(&state, phase, lives, uwb_pouch_slot(), now_ms, frame);
    hit_buzzer_update(strip_hit_on(&state, now_ms));
    if (now_ms < retry_at || (has_frame && !memcmp(shown, frame, sizeof(frame)))) return;
    struct led_rgb pixels[STRIP_PIXELS];
    for (size_t i = 0; i < STRIP_PIXELS; ++i) {
        pixels[i] = (struct led_rgb){.r = frame[i].r, .g = frame[i].g, .b = frame[i].b};
    }
    /* Called by main after the radio reply, only when a frame changes. Eight
     * pixels take roughly 384 us over hardware SPI, plus reset timing. */
    int rc = led_strip_update_rgb(strip, pixels, STRIP_PIXELS);
    if (rc) {
        if (!reported_error) printk("LED strip update failed: %d\n", rc);
        reported_error = true;
        retry_at = now_ms + 1000;
        return;
    }
    memcpy(shown, frame, sizeof(frame));
    has_frame = true;
    reported_error = false;
}
