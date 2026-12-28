// What the window needs from each system and Dado does not reach: "above the others", the keyboard
// left where it was, the place and size, and the pipe to the tool. Given to the C compiler with
// `-include`, so that it stands before sokol_app.h.
#ifndef DADO_SHADER_PLATFORM_H
#define DADO_SHADER_PLATFORM_H
#if !defined(__APPLE__)
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#define GL_GLEXT_PROTOTYPES
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <X11/Xutil.h>
#include <GL/glcorearb.h>
// sokol_app maps its window itself; what must be on a window before it is mapped is set here.
static int view_map_window(Display *d, Window w);
#define XMapWindow(d, w) view_map_window(d, w)
#else
#import <Cocoa/Cocoa.h>
#include <OpenGL/gl3.h>
#endif

#include <dirent.h>
#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

static struct { bool top, accessory, placed; int x, y, width, height, frames; } P;

// sokol_app.h's own functions, which it declares after this header.
const void *sapp_x11_get_display(void);
const void *sapp_x11_get_window(void);
const void *sapp_macos_get_window(void);

#if !defined(__APPLE__)

static Window had_focus;
static int focus_tries;

static void net_message(Display *d, Window w, const char *kind, long a, long b, long c) {
    XEvent e = {0};
    e.xclient.type = ClientMessage;
    e.xclient.window = w;
    e.xclient.message_type = XInternAtom(d, kind, False);
    e.xclient.format = 32;
    e.xclient.data.l[0] = a;
    e.xclient.data.l[1] = b;
    e.xclient.data.l[2] = c;
    XSendEvent(d, DefaultRootWindow(d), False, SubstructureRedirectMask | SubstructureNotifyMask, &e);
}

static void above(Display *d, Window w, bool on) {
    net_message(d, w, "_NET_WM_STATE", on ? 1 : 0, (long)XInternAtom(d, "_NET_WM_STATE_ABOVE", False), 0);
    if (on) XRaiseWindow(d, w);
    XFlush(d);
}

static int view_map_window(Display *d, Window w) {
    if (P.top) {
        Atom a = XInternAtom(d, "_NET_WM_STATE_ABOVE", False);
        XChangeProperty(d, w, XInternAtom(d, "_NET_WM_STATE", False), XA_ATOM, 32, PropModeReplace, (unsigned char *)&a, 1);
    }
    long none = 0;     // a user time of zero asks the window manager not to give this window the keyboard
    XChangeProperty(d, w, XInternAtom(d, "_NET_WM_USER_TIME", False), XA_CARDINAL, 32, PropModeReplace, (unsigned char *)&none, 1);
    XSizeHints h = {0};
    h.flags = USPosition | PPosition | PWinGravity;
    h.win_gravity = StaticGravity;   // the position is the picture's, not the frame's
    h.x = P.x;
    h.y = P.y;
    XSetWMNormalHints(d, w, &h);
    XMoveWindow(d, w, P.x, P.y);
    int r = (XMapWindow)(d, w);     // the name in brackets is Xlib's own, not the line above the header
    XMoveWindow(d, w, P.x, P.y);
    return r;
}

static bool display_and_place(void) {
    Display *d = XOpenDisplay(NULL);
    if (!d) return false;
    int revert;
    XGetInputFocus(d, &had_focus, &revert);
    if (!P.placed) {
        P.x = DisplayWidth(d, DefaultScreen(d)) - P.width - 24;
        P.y = DisplayHeight(d, DefaultScreen(d)) - P.height - 64;
    }
    if (P.x > DisplayWidth(d, DefaultScreen(d)) - 64) P.x = DisplayWidth(d, DefaultScreen(d)) - P.width;
    if (P.y > DisplayHeight(d, DefaultScreen(d)) - 64) P.y = DisplayHeight(d, DefaultScreen(d)) - P.height;
    if (P.x < 0) P.x = 0;
    if (P.y < 0) P.y = 0;
    XCloseDisplay(d);
    return true;
}

static void window_ready(void) {
    Display *d = (Display *)sapp_x11_get_display();
    Window w = (Window)(uintptr_t)sapp_x11_get_window();
    above(d, w, P.top);
    if (getenv("WAYLAND_DISPLAY") && P.top)
        fprintf(stderr, "dado shader: Wayland has no request to stay above other windows, so the editor may cover this one\n");
}

// A window manager that gave the new window the keyboard anyway is asked to give it back, once,
// in the first moments. It is never taken back after that: the person may have clicked.
static void window_tick(void) {
    if (P.frames > 30 || focus_tries || had_focus == None || had_focus == PointerRoot) return;
    Display *d = (Display *)sapp_x11_get_display();
    Window w = (Window)(uintptr_t)sapp_x11_get_window(), now;
    int revert;
    XGetInputFocus(d, &now, &revert);
    if (now != w) return;
    XWindowAttributes a;
    if (XGetWindowAttributes(d, had_focus, &a) && a.map_state == IsViewable) {
        XSetInputFocus(d, had_focus, RevertToParent, CurrentTime);
        net_message(d, had_focus, "_NET_ACTIVE_WINDOW", 2, CurrentTime, (long)w);
    }
    focus_tries = 1;
}

static void window_keep_above(bool on) {
    above((Display *)sapp_x11_get_display(), (Window)(uintptr_t)sapp_x11_get_window(), on);
}

static void window_closing(void) {
    Display *d = (Display *)sapp_x11_get_display();
    Window w = (Window)(uintptr_t)sapp_x11_get_window(), child;
    int x, y;
    XTranslateCoordinates(d, w, DefaultRootWindow(d), 0, 0, &x, &y, &child);
    P.x = x;
    P.y = y;
}

// The window becomes `w` by `h` (CSS px) and is moved left or up only as far as keeps it on the screen.
static void window_resize(int w, int h, float dpi) {
    Display *d = (Display *)sapp_x11_get_display();
    Window win = (Window)(uintptr_t)sapp_x11_get_window(), child;
    int pw = (int)(w * dpi + 0.5f), ph = (int)(h * dpi + 0.5f), x, y;
    XTranslateCoordinates(d, win, DefaultRootWindow(d), 0, 0, &x, &y, &child);
    int sw = DisplayWidth(d, DefaultScreen(d)), sh = DisplayHeight(d, DefaultScreen(d));
    int nx = x + pw > sw ? sw - pw : x, ny = y + ph > sh ? sh - ph : y;
    if (nx < 0) nx = 0;
    if (ny < 0) ny = 0;
    XResizeWindow(d, win, pw, ph);
    if (nx != x || ny != y) XMoveWindow(d, win, nx, ny);
    XFlush(d);
}

static int quiet_x_errors(Display *d, XErrorEvent *e) { (void)d; (void)e; return 0; }

#else

static NSRunningApplication *had_focus;

static bool display_and_place(void) {
    CFDictionaryRef session = CGSessionCopyCurrentDictionary();
    if (!session) return false;
    CFRelease(session);
    had_focus = [[NSWorkspace sharedWorkspace] frontmostApplication];
    return true;
}

static NSWindow *the_window(void) { return (__bridge NSWindow *)sapp_macos_get_window(); }

static void window_keep_above(bool on) {
    [the_window() setLevel:on ? NSFloatingWindowLevel : NSNormalWindowLevel];
}

static void give_focus_back(void) {
    if (!had_focus || had_focus.terminated || [had_focus isEqual:[NSRunningApplication currentApplication]]) return;
#if __MAC_OS_X_VERSION_MAX_ALLOWED >= 140000
    if (@available(macOS 14.0, *)) {
        [NSApp yieldActivationToApplication:had_focus];
        [had_focus activateWithOptions:0];
        return;
    }
#endif
    [had_focus activateWithOptions:NSApplicationActivateIgnoringOtherApps];
}

static void window_ready(void) {
    NSWindow *w = the_window();
    if (P.accessory) [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
    // Over an editor that has a full-screen Space of its own.
    w.collectionBehavior = NSWindowCollectionBehaviorCanJoinAllSpaces | NSWindowCollectionBehaviorFullScreenAuxiliary;
    w.hidesOnDeactivate = NO;
    window_keep_above(P.top);
    NSScreen *screen = [NSScreen mainScreen];
    NSRect area = screen.visibleFrame, frame = w.frame;
    NSPoint at = NSMakePoint(NSMaxX(area) - frame.size.width - 16, NSMinY(area) + 16);
    if (P.placed) {
        NSRect saved = NSMakeRect(P.x, P.y, frame.size.width, frame.size.height);
        for (NSScreen *s in [NSScreen screens])
            if (NSContainsRect(s.visibleFrame, saved)) at = saved.origin;
    }
    [w setFrameOrigin:at];
    [w orderFrontRegardless];
    give_focus_back();
}

// sokol activates the application as it opens; the second look catches what came after the first.
static void window_tick(void) {
    if (P.frames == 3 && [NSApp isActive]) give_focus_back();
}

static void window_closing(void) {
    NSRect f = the_window().frame;
    P.x = (int)f.origin.x;
    P.y = (int)f.origin.y;
}

// The top left corner stays where it is while the window grows or shrinks.
static void window_resize(int w, int h, float dpi) {
    (void)dpi;
    NSWindow *win = the_window();
    NSRect was = win.frame;
    NSRect next = [win frameRectForContentRect:NSMakeRect(0, 0, w, h)];
    next.origin = NSMakePoint(was.origin.x, NSMaxY(was) - next.size.height);
    NSRect area = win.screen.visibleFrame;
    if (NSMaxX(next) > NSMaxX(area)) next.origin.x = NSMaxX(area) - next.size.width;
    if (next.origin.y < NSMinY(area)) next.origin.y = NSMinY(area);
    [win setFrame:next display:YES];
}

#endif


// --- the tool behind the window ---------------------------------------------------------------

static FILE *vp_to, *vp_from;
static pid_t vp_child;

static void vp_start(char **argv) {
    int in[2], out[2];
    signal(SIGPIPE, SIG_IGN);
    if (pipe(in) || pipe(out)) { perror("pipe"); exit(1); }
    vp_child = fork();
    if (vp_child == 0) {
        dup2(in[0], 0);
        dup2(out[1], 1);
        close(in[0]); close(in[1]); close(out[0]); close(out[1]);
        execvp(argv[0], argv);
        perror(argv[0]);
        _exit(127);
    }
    close(in[0]);
    close(out[1]);
    vp_to = fdopen(in[1], "w");
    vp_from = fdopen(out[0], "r");
}

static void vp_send(const void *p, int64_t n) {
    fwrite(p, 1, (size_t)n, vp_to);
    fflush(vp_to);
}

// The next answer: its length, 0 for `ERR`, -1 when the tool is gone.
static int64_t vp_reply_size(void) {
    char line[64];
    if (!fgets(line, sizeof line, vp_from)) return -1;
    return strncmp(line, "OK ", 3) ? 0 : (int64_t)strtoull(line + 3, NULL, 10);
}

static bool vp_reply(void *p, int64_t n) { return fread(p, 1, (size_t)n, vp_from) == (size_t)n; }

static void vp_stop(void) {
    if (vp_to) fclose(vp_to);
    if (vp_child > 0) waitpid(vp_child, NULL, 0);
}

// The newest write among the shader and its neighbours, with their sizes: what a save changes.
static int64_t vp_stamp(const char *watch) {
    char dir[4096];
    snprintf(dir, sizeof dir, "%s", watch);
    char *slash = strrchr(dir, '/');
    if (slash) *slash = 0; else strcpy(dir, ".");
    DIR *d = opendir(dir);
    if (!d) return 0;
    uint64_t sum = 0;
    for (struct dirent *e; (e = readdir(d));) {
        size_t n = strlen(e->d_name);
        if (n < 7 || strcmp(e->d_name + n - 7, ".dadogl") || e->d_name[0] == '.') continue;
        char path[4600];
        snprintf(path, sizeof path, "%s/%s", dir, e->d_name);
        struct stat st;
        if (stat(path, &st)) continue;
#if defined(__APPLE__)
        uint64_t ns = st.st_mtimespec.tv_sec * 1000000000LL + st.st_mtimespec.tv_nsec;
#else
        uint64_t ns = st.st_mtim.tv_sec * 1000000000LL + st.st_mtim.tv_nsec;
#endif
        sum = sum * 31 + ns + st.st_size;
    }
    closedir(d);
    return (int64_t)sum;
}

// A byte offset into the bound buffer, as GL takes it: a pointer.
static void *vp_offset(int64_t at) { return (void *)(intptr_t)at; }

// --- what Dado calls --------------------------------------------------------------------------

// The display is there and the window has a place to open at; false when there is no display.
static bool vp_open(bool top, bool accessory, bool placed, int x, int y, int width, int height) {
    P.top = top;
    P.accessory = accessory;
    P.placed = placed;
    P.x = x;
    P.y = y;
    P.width = width;
    P.height = height;
    if (!display_and_place()) return false;
#if !defined(__APPLE__)
    XSetErrorHandler(quiet_x_errors);
#endif
    return true;
}
static void vp_ready(void) { window_ready(); }
static void vp_tick(int frames) { P.frames = frames; window_tick(); }
static void vp_above(bool on) { P.top = on; window_keep_above(on); }
static void vp_resize(int w, int h, float dpi) { window_resize(w, h, dpi); }
static void vp_closing(void) { window_closing(); }
static int vp_x(void) { return P.x; }
static int vp_y(void) { return P.y; }
#endif
