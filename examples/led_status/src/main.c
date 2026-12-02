#include "led_status.h"

#include <errno.h>
#include <stdbool.h>

#include <zephyr/devicetree.h>
#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>

#if DT_HAS_ALIAS(sw0) && DT_HAS_ALIAS(sw1)
#include <zephyr/drivers/gpio.h>
#define LED_STATUS_HAS_TWO_BUTTONS 1
#else
#define LED_STATUS_HAS_TWO_BUTTONS 0
#endif

LOG_MODULE_REGISTER(led_status_demo, LOG_LEVEL_INF);

#define DEMO_STEP_COUNT 14
#define DEMO_STEP_SECONDS 2

static int enter_demo_step(int step)
{
	const char *state;
	int rc;

	switch (step) {
	case 0:
		state = "roll-call searching (blue scroll)";
		rc = led_status_roll_call_searching();
		break;
	case 1:
	case 2:
	case 3:
	case 4:
		state = "roll-call connected";
		LOG_INF("State: roll-call connected as player %d", step);
		rc = led_status_roll_call_connected(step);
		if (rc < 0) {
			LOG_ERR("Could not set connected state: %d", rc);
		}
		return rc;
	case 5:
		state = "3 lives";
		rc = led_status_show_lives(3);
		break;
	case 6:
		state = "2 lives";
		rc = led_status_show_lives(2);
		break;
	case 7:
		state = "1 life";
		rc = led_status_show_lives(1);
		break;
	case 8:
		state = "eliminated (red scroll)";
		rc = led_status_show_lives(0);
		break;
	case 9:
		state = "hit; 3 lives remaining";
		rc = led_status_hit(3);
		break;
	case 10:
		state = "hit; 2 lives remaining";
		rc = led_status_hit(2);
		break;
	case 11:
		state = "hit; 1 life remaining";
		rc = led_status_hit(1);
		break;
	case 12:
		state = "hit; eliminated";
		rc = led_status_hit(0);
		break;
	case 13:
		state = "all LEDs off (new game)";
		rc = led_status_off();
		break;
	default:
		return -EINVAL;
	}

	if (rc < 0) {
		LOG_ERR("Could not set state '%s': %d", state, rc);
	} else {
		LOG_INF("State: %s", state);
	}

	return rc;
}

#if LED_STATUS_HAS_TWO_BUTTONS
static const struct gpio_dt_spec next_button =
	GPIO_DT_SPEC_GET(DT_ALIAS(sw0), gpios);
static const struct gpio_dt_spec previous_button =
	GPIO_DT_SPEC_GET(DT_ALIAS(sw1), gpios);

static int run_button_demo(void)
{
	int step = 0;
	int previous_next_state;
	int previous_previous_state;

	if (!gpio_is_ready_dt(&next_button) ||
	    !gpio_is_ready_dt(&previous_button)) {
		LOG_ERR("Demo buttons are not ready");
		return -ENODEV;
	}

	int rc = gpio_pin_configure_dt(&next_button, GPIO_INPUT);
	if (rc < 0) {
		LOG_ERR("Could not configure SW1: %d", rc);
		return rc;
	}

	rc = gpio_pin_configure_dt(&previous_button, GPIO_INPUT);
	if (rc < 0) {
		LOG_ERR("Could not configure SW2: %d", rc);
		return rc;
	}

	previous_next_state = gpio_pin_get_dt(&next_button);
	if (previous_next_state < 0) {
		LOG_ERR("Could not read SW1: %d", previous_next_state);
		return previous_next_state;
	}

	previous_previous_state = gpio_pin_get_dt(&previous_button);
	if (previous_previous_state < 0) {
		LOG_ERR("Could not read SW2: %d", previous_previous_state);
		return previous_previous_state;
	}

	rc = enter_demo_step(step);
	if (rc < 0) {
		return rc;
	}

	LOG_INF("Press SW1 for next state or SW2 for previous state");
	while (true) {
		int next_state = gpio_pin_get_dt(&next_button);
		int previous_state = gpio_pin_get_dt(&previous_button);

		if (next_state < 0) {
			LOG_ERR("Could not read SW1: %d", next_state);
			return next_state;
		}

		if (previous_state < 0) {
			LOG_ERR("Could not read SW2: %d", previous_state);
			return previous_state;
		}

		if (next_state && !previous_next_state) {
			step = (step + 1) % DEMO_STEP_COUNT;
		} else if (previous_state && !previous_previous_state) {
			step = (step + DEMO_STEP_COUNT - 1) % DEMO_STEP_COUNT;
		} else {
			k_msleep(20);
			previous_next_state = next_state;
			previous_previous_state = previous_state;
			continue;
		}

		previous_next_state = next_state;
		previous_previous_state = previous_state;
		rc = enter_demo_step(step);
		if (rc < 0) {
			return rc;
		}
		k_msleep(150);
	}
}
#endif

int main(void)
{
	int rc = led_status_init();

	if (rc < 0) {
		LOG_ERR("Could not initialize status LEDs: %d", rc);
		return rc;
	}

#if LED_STATUS_HAS_TWO_BUTTONS
	rc = run_button_demo();
	if (rc < 0) {
		LOG_ERR("Button demo stopped: %d", rc);
	}
#else
	LOG_INF("SW1 and SW2 are not both defined; running timed state demo");
	for (int step = 0; ; step = (step + 1) % DEMO_STEP_COUNT) {
		rc = enter_demo_step(step);
		if (rc < 0) {
			return rc;
		}
		k_sleep(K_SECONDS(DEMO_STEP_SECONDS));
	}
#endif

	return rc;
}
