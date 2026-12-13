"""Create a private directory on Windows without shell scripts or elevation."""
import ctypes as c
from ctypes import wintypes as w


class SecurityAttributes(c.Structure):
    _fields_ = [("length", w.DWORD), ("descriptor", c.c_void_p), ("inherit", w.BOOL)]


def ensure_private(path):
    kernel = c.WinDLL("kernel32", use_last_error=True)
    adv = c.WinDLL("advapi32", use_last_error=True)
    ptr = c.c_void_p

    def require(ok):
        if not ok:
            raise c.WinError(c.get_last_error())

    # TokenUser starts with a SID pointer. Explicit owner also handles elevated
    # Windows CI workers whose default object owner is the Administrators group.
    token = w.HANDLE()
    kernel.GetCurrentProcess.restype = w.HANDLE
    require(adv.OpenProcessToken(w.HANDLE(kernel.GetCurrentProcess()), 8, c.byref(token)))
    try:
        size = w.DWORD()
        adv.GetTokenInformation(token, 1, None, 0, c.byref(size))
        buf = c.create_string_buffer(size.value)
        require(adv.GetTokenInformation(token, 1, buf, size, c.byref(size)))
        sid = ptr.from_buffer(buf)
        text = w.LPWSTR()
        require(adv.ConvertSidToStringSidW(sid, c.byref(text)))
        try:
            sddl = f"O:{text.value}D:P(A;OICI;FA;;;{text.value})"
        finally:
            kernel.LocalFree(text)
    finally:
        kernel.CloseHandle(token)

    path.parent.mkdir(parents=True, exist_ok=True)
    name = str(path)
    descriptor = ptr()
    require(adv.ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, 1, c.byref(descriptor), None))
    try:
        attrs = SecurityAttributes(c.sizeof(SecurityAttributes), descriptor, False)
        if not kernel.CreateDirectoryW(name, c.byref(attrs)) and c.get_last_error() != 183:
            raise c.WinError(c.get_last_error())
    finally:
        kernel.LocalFree(descriptor)

    if not path.is_dir() or path.lstat().st_file_attributes & 0x400:
        raise PermissionError("Choose a regular private directory without reparse points")
    owner, acl, actual = ptr(), ptr(), ptr()
    # SE_FILE_OBJECT, OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION
    error = adv.GetNamedSecurityInfoW(name, 1, 5, c.byref(owner), None, c.byref(acl), None, c.byref(actual))
    if error:
        raise c.WinError(error)
    try:
        control, revision = w.WORD(), w.DWORD()
        require(adv.GetSecurityDescriptorControl(actual, c.byref(control), c.byref(revision)))
        if not (owner and adv.EqualSid(owner, sid) and control.value & 0x1000 and acl
                and adv.IsValidAcl(acl) and w.WORD.from_address(acl.value + 4).value == 1):
            raise PermissionError("Expected a protected, owner-only directory. Choose a new --home")
        ace = ptr()
        require(adv.GetAce(acl, 0, c.byref(ace)))
        # ACCESS_ALLOWED_ACE, object+container inheritance, full file access, user SID
        if (c.string_at(ace, 2) != b"\x00\x03" or
                w.DWORD.from_address(ace.value + 4).value != 0x1F01FF or
                not adv.EqualSid(ptr(ace.value + 8), sid)):
            raise PermissionError("Unexpected directory ACL. Choose a new --home")
    finally:
        kernel.LocalFree(actual)
