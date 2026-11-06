/*
 * pam_bde_touchpad.c - PAM module wrapping the BDE touchpad auth helper.
 *
 * Execs /usr/local/bin/bde-touchpad-auth and maps its exit code:
 *   0  -> PAM_SUCCESS  (granted, sufficient skips password)
 *   1  -> PAM_AUTH_ERR (denied, fall through to password)
 *   2  -> PAM_AUTH_ERR (unavailable, fall through to password)
 *
 * The helper reads PAM_USER, BDE_STATE_DIR, BDE_TOUCHPAD_DEV from the
 * environment, so we export PAM_USER before exec.
 */

#define PAM_SM_AUTH

#include <security/pam_modules.h>
#include <security/pam_ext.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>

PAM_EXTERN int pam_sm_authenticate(pam_handle_t *pamh, int flags,
                                   int argc, const char **argv)
{
    (void)flags; (void)argc; (void)argv;

    const char *user = NULL;
    if (pam_get_user(pamh, &user, NULL) != PAM_SUCCESS || !user)
        return PAM_AUTH_ERR;

    setenv("PAM_USER", user, 1);

    pid_t pid = fork();
    if (pid == 0) {
        execl("/usr/local/bin/bde-touchpad-auth", "bde-touchpad-auth", NULL);
        _exit(127);
    }
    if (pid < 0)
        return PAM_AUTH_ERR;

    int status = 0;
    if (waitpid(pid, &status, 0) < 0)
        return PAM_AUTH_ERR;

    if (WIFEXITED(status)) {
        int code = WEXITSTATUS(status);
        if (code == 0)
            return PAM_SUCCESS;
    }
    return PAM_AUTH_ERR;
}

PAM_EXTERN int pam_sm_setcred(pam_handle_t *pamh, int flags,
                              int argc, const char **argv)
{
    (void)pamh; (void)flags; (void)argc; (void)argv;
    return PAM_SUCCESS;
}
