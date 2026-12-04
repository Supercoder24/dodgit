/* PWM produces the pitch in hardware; the display state supplies the beep timing. */
#include <zephyr/kernel.h>
#include <zephyr/drivers/pwm.h>
#include "hit_buzzer.h"

static const struct pwm_dt_spec buzzer = PWM_DT_SPEC_GET(DT_ALIAS(hit_buzzer));
static bool available;
static bool playing;

void hit_buzzer_init(void)
{
    available = device_is_ready(buzzer.dev);
    if (!available) {
        printk("Buzzer PWM not ready; LED/game operation continues\n");
        return;
    }
    int rc = pwm_set_pulse_dt(&buzzer, 0);
    if (rc) {
        printk("Buzzer init failed: %d; LED/game operation continues\n", rc);
        available = false;
        return;
    }
    playing = false;
    printk("Hit buzzer: J10 pin 19 / P0.27, 2500 Hz, 50%% duty\n");
}

void hit_buzzer_update(bool on)
{
    if (!available || on == playing) return;
    int rc = pwm_set_pulse_dt(&buzzer, on ? buzzer.period / 2U : 0);
    if (rc) {
        printk("Buzzer update failed: %d\n", rc);
        /* Try to silence it; never stop the radio/game on an audio failure. */
        (void)pwm_set_pulse_dt(&buzzer, 0);
        available = false;
        return;
    }
    playing = on;
}
