// The optional WaylandHost extension remains callable on other desktop hosts
// and on Linux builds without the desktop development headers.
#include <stdint.h>
#ifdef __linux__
#include "ui_linux.h"
#endif

#if !defined(UI_LINUX_HAS_SHELL) || !UI_LINUX_HAS_SHELL
void blood_linux_stage_layer(const void *request, uint64_t count) {
    (void)request; (void)count;
}
uint64_t blood_linux_layer_active(uint64_t handle) {
    (void)handle;
    return 0;
}
void blood_linux_title_colors(const char *path) { (void)path; }
void blood_linux_title_recolor(uint64_t handle) { (void)handle; }
void blood_linux_stage_files(const uint8_t *list, uint64_t list_len, const uint8_t *gnome, uint64_t gnome_len) {
    (void)list; (void)list_len; (void)gnome; (void)gnome_len;
}
void blood_linux_window_icon(uint64_t handle, const uint8_t *data, uint64_t len) {
    (void)handle; (void)data; (void)len;
}
uint32_t blood_linux_files_held(void) { return 1u; }
uint64_t blood_linux_files_read(uint64_t handle, uint8_t *out, uint64_t cap) {
    (void)handle; (void)out; (void)cap;
    return 0;
}
#endif
