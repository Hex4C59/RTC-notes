#ifndef RTC_LAB_NEW_FILE_H
#define RTC_LAB_NEW_FILE_H

#include <errno.h>
#include <stdio.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#include <sys/stat.h>
#endif

/* Use relative file names in the isolated lab directory. Never truncate a prior result. */
static FILE *lab_new_file(const char *path) {
#ifdef _WIN32
    /* Some MinGW builds link to msvcrt, whose fopen rejects "wbx". */
    int fd = _open(path, _O_WRONLY | _O_CREAT | _O_EXCL | _O_BINARY, _S_IREAD | _S_IWRITE);
    if (fd == -1) return NULL;
    FILE *file = _fdopen(fd, "wb");
    if (!file) {
        int reason = errno;
        _close(fd);
        errno = reason;
    }
    return file;
#else
    return fopen(path, "wbx");
#endif
}
#endif
