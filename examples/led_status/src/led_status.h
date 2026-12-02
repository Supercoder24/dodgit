/*
 * Status indicators for the 8-pixel WS2812 stick.
 *
 * The calls update the requested display state and return quickly. Scrolling
 * and hit flashes are advanced later by Zephyr's system work queue.
 */
#ifndef LED_STATUS_H
#define LED_STATUS_H

int led_status_init(void);

/* Show a blue pixel scrolling repeatedly from the DIN end of the stick. */
int led_status_roll_call_searching(void);

/* Show one blue pixel at player_number (1 is the first LED in the strip). */
int led_status_roll_call_connected(int player_number);

/* Display 3/2/1 lives as green/yellow/red; zero starts the red scroll. */
int led_status_show_lives(int lives);

/* Flash white three times, then display lives_remaining (zero starts red). */
int led_status_hit(int lives_remaining);

/* Cancel any animation and turn the complete strip off. */
int led_status_off(void);

#endif /* LED_STATUS_H */
