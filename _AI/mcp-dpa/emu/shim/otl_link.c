/*
 * otl_link.dll (đặt tên PLCComm<N>.o trong HMI-000) — driver link cho bộ mô phỏng Delta.
 *
 * Vì sao: project OTL-30A dùng link "RTU (Slave)". Driver slave thật (OnLine\
 * ModbusSlaveRTU.dll) làm HMIApp bộ mô phỏng sập (PollingThd, 02/10/2026), còn
 * DIAScreen không có driver slave cho mô phỏng Offline. Driver giả lập bộ nhớ
 * OffLine\100_Series\ModbusRTU.dll thì chạy ổn.
 *
 * DLL này bọc driver offline đó (giữ nguyên cách Delta giả lập bộ nhớ link) và
 * mở thêm pipe điều khiển  \\.\pipe\otl_hmi_link  để bên ngoài (bản mô phỏng
 * board / firmware) đọc/ghi thẳng thanh ghi W4xxxx và bit B của link — đúng các ô
 * mà board STM32 đọc/ghi qua Modbus khi chạy máy thật.
 *
 * Giao diện driver (dịch ngược 02/10/2026):
 *   int read_command (void *a0, REQ *req, void *a2)   1 = OK, 0 = lỗi
 *   int write_command(void *a0, REQ *req, void *a2)
 *   int force_command(...)  = đặt req->kieu = 1 (bit) rồi gọi write_command
 *   REQ: +4 con trỏ khối địa chỉ, +8 kiểu (1 bit, 2 word, 3 dword, 7 qword),
 *        +0xA ?, +0xC số phần tử, +0x10 con trỏ bộ đệm dữ liệu
 *   REQ+0 = u32 1; REQ+0xA = 0 (dùng khi gom nhiều phần tử)
 *   Khối địa chỉ HMIApp đưa (KHÁC chuỗi HMI.cin ở chỗ bỏ byte link đầu):
 *        W4xxxx: 01 00 <int32 số thanh ghi, vd 40033 = 61 9C FF FF>
 *        Bn    : 01 80 00 00 <uint16 n-1>
 *   (HMI.cin ghi "01" + khối trên: {Link2}1@W40002 = 01 01 00 42 9C FF FF)
 */
#include <windows.h>
#include <stdarg.h>
#include <stdio.h>

typedef int(__cdecl *CMD)(void *, unsigned char *, void *);
static CMD r_read = 0, r_write = 0, r_force = 0;
void *p_ver = 0;
static CRITICAL_SECTION g_cs;
static int g_log_left = 0;
static HMODULE g_self = 0;

static void dbg(const char *fmt, ...)
{
    char b[900];
    va_list ap;
    va_start(ap, fmt);
    _vsnprintf(b, sizeof(b) - 1, fmt, ap);
    va_end(ap);
    b[sizeof(b) - 1] = 0;
    OutputDebugStringA(b);
}

static void hexs(char *dst, int cap, const unsigned char *p, int n)
{
    int k = 0, i;
    dst[0] = 0;
    if (!p)
        return;
    for (i = 0; i < n && k + 4 < cap; i++)
        k += _snprintf(dst + k, 4, "%02x ", p[i]);
    dst[k] = 0;
}

static void log_call(const char *name, void *a0, unsigned char *req, void *a2, int res, int after)
{
    char h1[200], h2[60], h3[200];
    unsigned char *addr;
    unsigned short cnt;
    int sz;
    if (g_log_left <= 0 || !req)
        return;
    g_log_left--;
    hexs(h1, sizeof(h1), req, 0x18);
    addr = *(unsigned char **)(req + 4);
    hexs(h2, sizeof(h2), addr, 8);
    cnt = *(unsigned short *)(req + 0xC);
    sz = req[8] == 7 ? 8 : req[8] == 3 ? 4 : req[8] == 2 ? 2 : 1;
    hexs(h3, sizeof(h3), *(unsigned char **)(req + 0x10), cnt * sz < 32 ? cnt * sz : 32);
    dbg("[otl_link] %s%s a0=%p a2=%p res=%d req=[%s] addr=[%s] data=[%s]", name,
        after ? "<-" : "->", a0, a2, res, h1, h2, h3);
}

/* ---------------------------------------------------------------- driver */
int __cdecl px_read_command(void *a0, unsigned char *req, void *a2)
{
    int r = 0;
    EnterCriticalSection(&g_cs);
    if (r_read)
        r = r_read(a0, req, a2);
    log_call("read", a0, req, a2, r, 1);
    LeaveCriticalSection(&g_cs);
    return r;
}

int __cdecl px_write_command(void *a0, unsigned char *req, void *a2)
{
    int r = 0;
    EnterCriticalSection(&g_cs);
    log_call("write", a0, req, a2, 0, 0);
    if (r_write)
        r = r_write(a0, req, a2);
    LeaveCriticalSection(&g_cs);
    return r;
}

int __cdecl px_force_command(void *a0, unsigned char *req, void *a2)
{
    int r = 0;
    EnterCriticalSection(&g_cs);
    log_call("force", a0, req, a2, 0, 0);
    if (r_force)
        r = r_force(a0, req, a2);
    LeaveCriticalSection(&g_cs);
    return r;
}

__asm__(".text\n.globl _px_get_DLL_version\n_px_get_DLL_version:\n\tjmp *_p_ver\n");

/* ---------------------------------------------------------------- pipe điều khiển
 * Khung yêu cầu (byte, little-endian):
 *   u8 op  'R' đọc | 'W' ghi
 *   u8 loai 0 = word W4xxxx (int32 = số thanh ghi, vd 40015) | 1 = bit B (int32 = n, 1-based)
 *   i32 dia_chi, u16 so_luong, [dữ liệu khi ghi: u16 x n (word) | u8 x n (bit)]
 * Khung trả lời: u8 trang_thai (1 OK) + dữ liệu khi đọc.
 */
#define PIPE_NAME "\\\\.\\pipe\\otl_hmi_link"

static int do_io(int write, int kind, long addr, unsigned short n, unsigned char *buf)
{
    /* Khối địa chỉ THẬT mà HMIApp đưa driver (log 02/10/2026): KHÔNG có byte link đầu
     * như chuỗi trong HMI.cin:  word = [trạm][0x00][int32 số thanh ghi, vd 0xFFFF9C61=40033]
     *                           bit  = [trạm][0x80][u16 0][u16 n-1]                         */
    unsigned char a[8] = {0};
    unsigned char req[0x20];
    int r;
    memset(req, 0, sizeof(req));
    *(unsigned long *)req = 1;
    a[0] = 1; /* trạm */
    if (kind == 0) {
        a[1] = 0x00;
        *(long *)(a + 2) = (long)(short)addr; /* 40015 lưu kiểu int16 mở rộng dấu */
    } else {
        a[1] = 0x80;
        a[2] = 0;
        a[3] = 0;
        *(unsigned short *)(a + 4) = (unsigned short)(addr - 1);
    }
    *(unsigned char **)(req + 4) = a;
    req[8] = kind == 0 ? 2 : 1;
    *(unsigned short *)(req + 0xA) = 0;
    *(unsigned short *)(req + 0xC) = n;
    *(unsigned char **)(req + 0x10) = buf;
    EnterCriticalSection(&g_cs);
    r = write ? (r_write ? r_write(0, req, 0) : 0) : (r_read ? r_read(0, req, 0) : 0);
    LeaveCriticalSection(&g_cs);
    return r;
}

static DWORD WINAPI client_thread(LPVOID arg);

/* Mỗi client 1 luồng (board ảo giữ kết nối lâu + công cụ MCP/test chen vào cùng lúc). */
static DWORD WINAPI pipe_thread(LPVOID unused)
{
    (void)unused;
    for (;;) {
        HANDLE h = CreateNamedPipeA(PIPE_NAME, PIPE_ACCESS_DUPLEX,
                                    PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_WAIT,
                                    PIPE_UNLIMITED_INSTANCES, 65536, 65536, 0, NULL);
        if (h == INVALID_HANDLE_VALUE) {
            Sleep(500);
            continue;
        }
        if (!ConnectNamedPipe(h, NULL) && GetLastError() != ERROR_PIPE_CONNECTED) {
            CloseHandle(h);
            continue;
        }
        CloseHandle(CreateThread(NULL, 0, client_thread, h, 0, NULL));
    }
    return 0;
}

static DWORD WINAPI client_thread(LPVOID arg)
{
    HANDLE h = (HANDLE)arg;
    {
        for (;;) {
            unsigned char in[4096], out[4096];
            DWORD got = 0, put = 0;
            int op, kind, ok, size;
            long addr;
            unsigned short n;
            if (!ReadFile(h, in, sizeof(in), &got, NULL) || got < 8)
                break;
            op = in[0];
            kind = in[1];
            addr = *(long *)(in + 2);
            n = *(unsigned short *)(in + 6);
            size = kind == 0 ? 2 : 1;
            if (n == 0 || n * size > 2000) {
                out[0] = 0;
                WriteFile(h, out, 1, &put, NULL);
                continue;
            }
            if (op == 'R') {
                memset(out + 1, 0, n * size);
                ok = do_io(0, kind, addr, n, out + 1);
                out[0] = (unsigned char)ok;
                WriteFile(h, out, 1 + (ok ? n * size : 0), &put, NULL);
            } else if (op == 'W' && got >= (DWORD)(8 + n * size)) {
                memcpy(out + 1, in + 8, n * size);
                ok = do_io(1, kind, addr, n, out + 1);
                out[0] = (unsigned char)ok;
                WriteFile(h, out, 1, &put, NULL);
            } else {
                out[0] = 0;
                WriteFile(h, out, 1, &put, NULL);
            }
        }
        DisconnectNamedPipe(h);
        CloseHandle(h);
    }
    return 0;
}

static void load_real(void)
{
    char path[MAX_PATH], env[16];
    char *slash;
    HMODULE real;
    GetModuleFileNameA(g_self, path, MAX_PATH);
    slash = strrchr(path, '\\');
    if (!slash)
        slash = strrchr(path, '/');
    if (slash)
        strcpy(slash + 1, "otl_link_real.dll");
    real = LoadLibraryA(path);
    if (!real) {
        dbg("[otl_link] KHONG nap duoc %s (loi %lu)", path, GetLastError());
        return;
    }
    r_read = (CMD)GetProcAddress(real, "read_command");
    r_write = (CMD)GetProcAddress(real, "write_command");
    r_force = (CMD)GetProcAddress(real, "force_command");
    p_ver = (void *)GetProcAddress(real, "get_DLL_version");
    if (GetEnvironmentVariableA("OTL_EMU_LINK_LOG", env, sizeof(env)))
        g_log_left = atoi(env);
    dbg("[otl_link] driver that: %s read=%p write=%p force=%p", path, r_read, r_write, r_force);
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        g_self = inst;
        DisableThreadLibraryCalls(inst);
        InitializeCriticalSection(&g_cs);
        load_real();
        CreateThread(NULL, 0, pipe_thread, NULL, 0, NULL);
    }
    return TRUE;
}
