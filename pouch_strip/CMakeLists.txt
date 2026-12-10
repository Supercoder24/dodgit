cmake_minimum_required(VERSION 3.20.0)

# Reuse the original configuration and wiring without editing either file.
set(CONF_FILE "${CMAKE_CURRENT_SOURCE_DIR}/../pouch/prj.conf;${CMAKE_CURRENT_SOURCE_DIR}/prj.conf")
set(DTC_OVERLAY_FILE "${CMAKE_CURRENT_SOURCE_DIR}/../pouch/boards/decawave_dwm3001cdk_nrf52833.overlay;${CMAKE_CURRENT_SOURCE_DIR}/boards/strip.overlay")
list(APPEND ZEPHYR_EXTRA_MODULES ${CMAKE_CURRENT_SOURCE_DIR}/../modules/zephyr-dw3000-decadriver)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(pouch_strip)
zephyr_include_directories(${ZEPHYR_BINARY_DIR}/include/generated/zephyr)
target_include_directories(app PRIVATE ../shared ../pouch/src src)
target_sources(app PRIVATE ../pouch/src/main.c ../pouch/src/display.c ../shared/uwb.c src/strip_display.c)
target_sources(app PRIVATE src/hit_buzzer.c)
# Decorate the existing display calls: keep onboard LEDs, add the strip.
zephyr_ld_options(-Wl,--wrap=display_init -Wl,--wrap=display_update)
