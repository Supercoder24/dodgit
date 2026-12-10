/*
 * dodgit - ball hardware: LEDs, button, self-test results. See hw.h.
 * Aliases come from the decawave_dwm3001cdk board DTS and the overlay in ball/boards/: `sw0` is the external
 * button (header J10 pin 15 = nRF P0.28 to GND), unrelated to the board's hardware RESET button.
 */
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>
#include "hw.h"
#include "led_patterns.h"
#include "settings.h"

#define BUTTON_DEBOUNCE_MS 20 /* the raw level must differ from the debounced one this long */

static const struct gpio_dt_spec leds[] = {
    GPIO_DT_SPEC_GET(DT_ALIAS(led0), gpios), /* D9  green */
    GPIO_DT_SPEC_GET(DT_ALIAS(led1), gpios), /* D12 red   */
    GPIO_DT_SPEC_GET(DT_ALIAS(led2), gpios), /* D11 red   */
    GPIO_DT_SPEC_GET(DT_ALIAS(led3), gpios), /* D10 blue  */
};
static const struct gpio_dt_spec button = GPIO_DT_SPEC_GET(DT_ALIAS(sw0), gpios);

static uint8_t leds_shown = LED_NONE;
static volatile bool button_ready; /* hw_init() configured the pin (the scanning thread starts before main()) */

void leds_show(uint8_t mask)
{
  if (mask == leds_shown)
  {
    return;
  }
  leds_shown = mask;
  for (int i = 0; i < ARRAY_SIZE(leds); i++)
  {
    gpio_pin_set_dt(&leds[i], (mask >> i) & 1);
  }
}

bool hw_init(void)
{
  for (int i = 0; i < ARRAY_SIZE(leds); i++)
  {
    if (!gpio_is_ready_dt(&leds[i]) || gpio_pin_configure_dt(&leds[i], GPIO_OUTPUT_INACTIVE) < 0)
    {
      printk("LED %d init failed\n", i);
      return false;
    }
  }
  if (!gpio_is_ready_dt(&button) || gpio_pin_configure_dt(&button, GPIO_INPUT) < 0)
  {
    printk("Button init failed\n");
    return false;
  }
  button_ready = true;
  return true;
}

/* The button state machine. In the firmware it runs from the accelerometer thread every 5 ms (button_scan),
 * because the main loop only gets to look at the button once per pass and a pass takes ~210 ms when the
 * ball is Unheld (a ranging round): a press shorter than ~0.6 s fell between two looks and was lost. The
 * scan counts events instead of returning them, so button_poll() can never miss one or see it twice, and
 * needs no lock (each counter has one writer). Without a scanning thread (the host simulation) button_poll()
 * runs the scan itself on every call. */
static volatile uint32_t short_count, hold_count; /* events produced by button_scan() */
static volatile bool bg_scan;                     /* button_scan() is called by another thread */

void button_scan(void)
{
  static bool stable;         /* debounced level, true = pressed */
  static int64_t change_start = -1; /* since when the raw level differs from the debounced one */
  static int64_t press_start;
  static bool hold_fired;

  if (!button_ready)
  {
    return;
  }
  bool raw = gpio_pin_get_dt(&button) > 0;
  int64_t now = k_uptime_get();

  if (raw != stable)
  {
    if (change_start < 0)
    {
      change_start = now;
    }
    if (now - change_start >= BUTTON_DEBOUNCE_MS)
    {
      stable = raw;
      change_start = -1;
      if (stable)
      {
        press_start = now;
        hold_fired = false;
      }
      else if (!hold_fired)
      {
        short_count++;
      }
    }
  }
  else
  {
    change_start = -1;
  }

  if (stable && !hold_fired && now - press_start >= BUTTON_HOLD_MS)
  {
    hold_fired = true;
    hold_count++;
  }
}

void button_scan_in_background(void)
{
  bg_scan = true;
}

enum btn_event button_poll(void)
{
  static uint32_t short_seen, hold_seen;

  if (!bg_scan)
  {
    button_scan();
  }
  if (hold_count != hold_seen)
  {
    hold_seen = hold_count;
    return BTN_HOLD;
  }
  if (short_count != short_seen)
  {
    short_seen = short_count;
    return BTN_SHORT;
  }
  return BTN_NONE;
}

void self_test_pass_blink(void)
{
  for (int i = 0; i < 3; i++)
  {
    leds_show(LED_GREEN);
    k_msleep(100);
    leds_show(LED_NONE);
    k_msleep(150);
  }
}

void self_test_fail_halt(const char *what, int rc)
{
  printk("Halting: %s failed (%d)\n", what, rc);
  while (1)
  {
    leds_show(LED_RED);
    k_msleep(250);
    leds_show(LED_NONE);
    k_msleep(250);
  }
}
