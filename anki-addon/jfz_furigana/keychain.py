"""macOS login Keychain. No passwords in preferences, arguments, or files."""
from ctypes import (CDLL, c_void_p, c_uint32, c_char_p, c_int32, POINTER,
                    byref, string_at)

SERVICE = b"JFZ Study Companion - Kanji reviews"


def keychain(account, action="read", value=None):
    security = CDLL("/System/Library/Frameworks/Security.framework/Security")
    core = CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
    core.CFRelease.argtypes = [c_void_p]
    core.CFRelease.restype = None
    ptr, size, data = c_void_p, c_uint32, c_char_p

    def call(name, signature, *args):
        f = getattr(security, name)
        f.argtypes = signature
        f.restype = c_int32
        return f(*args)

    account = account.encode("ascii")
    ident = (None, len(SERVICE), SERVICE, len(account), account)
    fields = [ptr, size, data, size, data]
    item, length, buf = ptr(), size(), ptr()
    read = action == "read"
    status = call("SecKeychainFindGenericPassword", fields + [POINTER(size), POINTER(ptr), POINTER(ptr)],
                  *ident, byref(length) if read else None, byref(buf) if read else None, byref(item))
    try:
        if action == "write":
            secret = value.encode("ascii")
            if status == -25300:  # errSecItemNotFound
                status = call("SecKeychainAddGenericPassword", fields + [size, data, POINTER(ptr)],
                              *ident, len(secret), secret, None)
            elif not status:
                status = call("SecKeychainItemModifyAttributesAndData", [ptr, ptr, size, data],
                              item, None, len(secret), secret)
        elif action == "delete":
            if status == -25300:
                return
            if not status:
                status = call("SecKeychainItemDelete", [ptr], item)
        if status:
            raise OSError("Keychain unavailable")
        if read:
            return string_at(buf, length.value).decode("ascii")
    finally:
        if buf:
            call("SecKeychainItemFreeContent", [ptr, ptr], None, buf)
        if item:
            core.CFRelease(item)
