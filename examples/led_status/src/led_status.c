#include "led_status.h"

#include <errno.h>
#include <stdbool.h>
#include <stdint.h>

#include <zephyr/device.h>
#include <zephyr/devicetree.h>
#include <zephyr/drivers/led_strip.h>
#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>

LOG_MODULE_REGISTER(led_status, LOG_LEVEL_INF);

#define LED_STATUS_PIXEL_COUNT 8
#define LED_STATUS_BRIGHTNESS 51U
#define LED_STATUS_SCROLL_INTERVAL_MS 150
#define LED_STATUS_FLASH_INTERVAL_MS 120

#define LED_STATUS_LIVES_3_COUNT 8
#define LED_STATUS_LIVES_2_COUNT 6
#define LED_STATUS_LIVES_1_COUNT 3

/* Set to 1 if LED 0 is at the far end of the stick instead of DIN. */
#define LED_STATUS_REVERSE_DIRECTION 0

#define LED_STATUS_HIT_FLASHES 3
#define LED_STATUS_HIT_PHASES (LED_STATUS_HIT_FLASHES * 2)

BUILD_ASSERT(LED_STATUS_REVERSE_DIRECTION == 0 ||
	     LED_STATUS_REVERSE_DIRECTION == 1,
	     "LED_STATUS_REVERSE_DIRECTION must be 0 or 1");

enum led_status_mode {
	LED_STATUS_MODE_OFF,
	LED_STATUS_MODE_CONNECTED,
	LED_STATUS_MODE_SCROLLING,
	LED_STATUS_MODE_LIVES,
	LED_STATUS_MODE_HIT_FLASH,
};

static const struct device *const led_strip =
	DEVICE_DT_GET(DT_NODELABEL(led_strip));

static struct k_work_delayable display_work;
K_MUTEX_DEFINE(display_mutex);
static struct led_rgb pixels[LED_STATUS_PIXEL_COUNT];
static enum led_status_mode display_mode = LED_STATUS_MODE_OFF;
static struct led_rgb scroll_color;
static uint8_t scroll_index;
static uint8_t connected_position;
static uint8_t displayed_lives;
static uint8_t hit_phase;
static uint8_t hit_lives_remaining;
static bool initialized;

static void set_all_pixels(struct led_rgb color)
{
	for (size_t i = 0; i < LED_STATUS_PIXEL_COUNT; i++) {
		pixels[i] = color;
	}
}

static void set_pixel(size_t index, struct led_rgb color)
{
#if LED_STATUS_REVERSE_DIRECTION
	index = LED_STATUS_PIXEL_COUNT - 1U - index;
#endif
	pixels[index] = color;
}

static void start_scrolling(struct led_rgb color)
{
	/* Both searching and eliminated use this same pattern and timing. */
	display_mode = LED_STATUS_MODE_SCROLLING;
	scroll_color = color;
	scroll_index = 0;
}

static struct led_rgb lives_color(uint8_t lives)
{
	switch (lives) {
	case 3:
		return (struct led_rgb) {
			.r = 0,
			.g = LED_STATUS_BRIGHTNESS,
			.b = 0,
		};
	case 2:
		return (struct led_rgb) {
			.r = LED_STATUS_BRIGHTNESS,
			.g = LED_STATUS_BRIGHTNESS,
			.b = 0,
		};
	default:
		return (struct led_rgb) {
			.r = LED_STATUS_BRIGHTNESS,
			.g = 0,
			.b = 0,
		};
	}
}

static size_t lives_pixel_count(uint8_t lives)
{
	switch (lives) {
	case 3:
		return LED_STATUS_LIVES_3_COUNT;
	case 2:
		return LED_STATUS_LIVES_2_COUNT;
	default:
		return LED_STATUS_LIVES_1_COUNT;
	}
}

static void render_frame(void)
{
	set_all_pixels((struct led_rgb) { 0 });

	switch (display_mode) {
	case LED_STATUS_MODE_CONNECTED:
		set_pixel(connected_position,
			  (struct led_rgb) {
				  .b = LED_STATUS_BRIGHTNESS,
			  });
		break;
	case LED_STATUS_MODE_SCROLLING:
		set_pixel(scroll_index, scroll_color);
		break;
	case LED_STATUS_MODE_LIVES: {
		struct led_rgb color = lives_color(displayed_lives);
		size_t count = lives_pixel_count(displayed_lives);

		for (size_t i = 0; i < count; i++) {
			set_pixel(i, color);
		}
		break;
	}
	case LED_STATUS_MODE_HIT_FLASH:
		if ((hit_phase % 2U) == 0U) {
			set_all_pixels((struct led_rgb) {
				.r = LED_STATUS_BRIGHTNESS,
				.g = LED_STATUS_BRIGHTNESS,
				.b = LED_STATUS_BRIGHTNESS,
			});
		}
		break;
	case LED_STATUS_MODE_OFF:
	default:
		break;
	}
}

static void schedule_display(k_timeout_t delay)
{
	k_work_reschedule(&display_work, delay);
}

static void display_work_handler(struct k_work *work)
{
	ARG_UNUSED(work);

	k_mutex_lock(&display_mutex, K_FOREVER);
	if (!initialized) {
		k_mutex_unlock(&display_mutex);
		return;
	}

	render_frame();
	int rc = led_strip_update_rgb(led_strip, pixels, LED_STATUS_PIXEL_COUNT);

	if (rc < 0) {
		LOG_ERR("Failed to update LED strip: %d", rc);
	}

	switch (display_mode) {
	case LED_STATUS_MODE_SCROLLING:
		scroll_index = (scroll_index + 1U) % LED_STATUS_PIXEL_COUNT;
		schedule_display(K_MSEC(LED_STATUS_SCROLL_INTERVAL_MS));
		break;
	case LED_STATUS_MODE_HIT_FLASH:
		hit_phase++;
		if (hit_phase < LED_STATUS_HIT_PHASES) {
			schedule_display(K_MSEC(LED_STATUS_FLASH_INTERVAL_MS));
			break;
		}

		if (hit_lives_remaining == 0U) {
			start_scrolling((struct led_rgb) {
				.r = LED_STATUS_BRIGHTNESS,
			});
		} else {
			display_mode = LED_STATUS_MODE_LIVES;
			displayed_lives = hit_lives_remaining;
		}

		render_frame();
		rc = led_strip_update_rgb(led_strip, pixels,
					 LED_STATUS_PIXEL_COUNT);
		if (rc < 0) {
			LOG_ERR("Failed to update LED strip: %d", rc);
		}
		if (display_mode == LED_STATUS_MODE_SCROLLING) {
			scroll_index = (scroll_index + 1U) %
				       LED_STATUS_PIXEL_COUNT;
			schedule_display(K_MSEC(LED_STATUS_SCROLL_INTERVAL_MS));
		}
		break;
	case LED_STATUS_MODE_OFF:
	case LED_STATUS_MODE_CONNECTED:
	case LED_STATUS_MODE_LIVES:
	default:
		break;
	}

	k_mutex_unlock(&display_mutex);
}

static int schedule_state_change(void)
{
	if (!initialized) {
		return -EACCES;
	}

	schedule_display(K_NO_WAIT);
	return 0;
}

int led_status_init(void)
{
	if (!device_is_ready(led_strip)) {
		LOG_ERR("LED strip device is not ready");
		return -ENODEV;
	}

	k_mutex_lock(&display_mutex, K_FOREVER);
	if (initialized) {
		k_mutex_unlock(&display_mutex);
		return 0;
	}

	k_work_init_delayable(&display_work, display_work_handler);
	display_mode = LED_STATUS_MODE_OFF;
	initialized = true;
	schedule_display(K_NO_WAIT);
	k_mutex_unlock(&display_mutex);
	return 0;
}

int led_status_roll_call_searching(void)
{
	k_mutex_lock(&display_mutex, K_FOREVER);
	if (!initialized) {
		k_mutex_unlock(&display_mutex);
		return -EACCES;
	}

	start_scrolling((struct led_rgb) {
		.b = LED_STATUS_BRIGHTNESS,
	});
	int rc = schedule_state_change();
	k_mutex_unlock(&display_mutex);
	return rc;
}

int led_status_roll_call_connected(int player_number)
{
	if (player_number < 1 || player_number > LED_STATUS_PIXEL_COUNT) {
		return -EINVAL;
	}

	k_mutex_lock(&display_mutex, K_FOREVER);
	if (!initialized) {
		k_mutex_unlock(&display_mutex);
		return -EACCES;
	}

	display_mode = LED_STATUS_MODE_CONNECTED;
	connected_position = (uint8_t)(player_number - 1);
	int rc = schedule_state_change();
	k_mutex_unlock(&display_mutex);
	return rc;
}

int led_status_show_lives(int lives)
{
	if (lives < 0 || lives > 3) {
		return -EINVAL;
	}

	k_mutex_lock(&display_mutex, K_FOREVER);
	if (!initialized) {
		k_mutex_unlock(&display_mutex);
		return -EACCES;
	}

	if (lives == 0) {
		start_scrolling((struct led_rgb) {
			.r = LED_STATUS_BRIGHTNESS,
		});
	} else {
		display_mode = LED_STATUS_MODE_LIVES;
		displayed_lives = (uint8_t)lives;
	}

	int rc = schedule_state_change();
	k_mutex_unlock(&display_mutex);
	return rc;
}

int led_status_hit(int lives_remaining)
{
	if (lives_remaining < 0 || lives_remaining > 3) {
		return -EINVAL;
	}

	k_mutex_lock(&display_mutex, K_FOREVER);
	if (!initialized) {
		k_mutex_unlock(&display_mutex);
		return -EACCES;
	}

	display_mode = LED_STATUS_MODE_HIT_FLASH;
	hit_phase = 0;
	hit_lives_remaining = (uint8_t)lives_remaining;
	int rc = schedule_state_change();
	k_mutex_unlock(&display_mutex);
	return rc;
}

int led_status_off(void)
{
	k_mutex_lock(&display_mutex, K_FOREVER);
	if (!initialized) {
		k_mutex_unlock(&display_mutex);
		return -EACCES;
	}

	display_mode = LED_STATUS_MODE_OFF;
	int rc = schedule_state_change();
	k_mutex_unlock(&display_mutex);
	return rc;
}
