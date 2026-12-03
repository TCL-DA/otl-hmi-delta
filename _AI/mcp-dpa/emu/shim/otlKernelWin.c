/*
 * otlKernelWin.dll — DLL đệm cho bộ mô phỏng Delta HMIApp (DIAScreen 1.8).
 *
 * Vì sao có file này
 * ------------------
 * Driver truyền thông của panel (vd. ModbusSlaveRTU.dll bản OnLine) KHÔNG tự mở
 * cổng COM; nó gọi 4 hàm COMM_* của hmiKernelWin.dll. Ta vá tên DLL nhập trong
 * driver từ "hmiKernelWin.dll" thành "otlKernelWin.dll" (cùng 16 ký tự), rồi DLL
 * này thay 4 hàm COMM_* bằng NAMED PIPE  \\.\pipe\otl_hmi_com<N>.
 * Toàn bộ logic Modbus slave gốc của Delta (khung RTU, CRC, mã hàm, ánh xạ bộ
 * nhớ) giữ nguyên — ta chỉ thay "sợi cáp".
 *
 * Các hàm sc_* (đồng hồ, ngủ, ưu tiên luồng, tạo luồng) được chuyển thẳng sang
 * hmiKernelWin.dll thật bằng lệnh nhảy (jmp), nên giữ đúng mọi quy ước gọi.
 *
 * Ngữ nghĩa đo được bằng dịch ngược (02/10/2026):
 *   COMM_Create(unsigned *out, int commNo, CommConfig *cfg, MsgQueue *mq) -> 0 = OK
 *   COMM_ReadData(handle, buf, size, unsigned *nread) -> luôn 0; *nread = số byte
 *       (driver slave gọi size=1 liên tục; hết khung khi im lặng > gap ms)
 *   COMM_WriteData(handle, buf, size, unsigned *nwritten, unsigned timeout) -> 0
 *   COMM_Release(handle) -> 0
 * Mã lỗi gốc: 8 = handle rỗng, 6 = sai kiểu cổng, 16 = không mở được.
 *
 * Biên dịch bằng MinGW 4.8.1 32-bit đi kèm DIAScreen (xem build.cmd).
 */
#include <windows.h>
#include <stdarg.h>
#include <stdio.h>

#define OTL_MAGIC 0x504C544Fu /* 'OTLP' */

typedef struct OtlPort {
    unsigned magic;
    int comm_no;
    HANDLE pipe;
    int connected;
    unsigned long rx, tx;
    char name[96];
} OtlPort;

/* Con trỏ tới hàm thật trong hmiKernelWin.dll — dùng bởi các stub jmp bên dưới. */
void *p_sc_getTimeStamp = 0;
void *p_sc_sleep = 0;
void *p_sc_setPriority = 0;
void *p_sc_createThread2 = 0;

static int g_trace = 0; /* 1 = in từng khung ra OutputDebugString */

static void dbg(const char *fmt, ...)
{
    char b[600];
    va_list ap;
    va_start(ap, fmt);
    _vsnprintf(b, sizeof(b) - 1, fmt, ap);
    va_end(ap);
    b[sizeof(b) - 1] = 0;
    OutputDebugStringA(b);
}

static void dump(const char *tag, int comm, const unsigned char *d, unsigned n)
{
    char b[600];
    unsigned i, k = 0;
    if (!g_trace)
        return;
    k = (unsigned)_snprintf(b, 64, "[otlKernel] COM%d %s %u:", comm, tag, n);
    for (i = 0; i < n && k + 4 < sizeof(b); i++)
        k += (unsigned)_snprintf(b + k, 4, " %02X", d[i]);
    b[k] = 0;
    OutputDebugStringA(b);
}

static void resolve(void)
{
    HMODULE real = GetModuleHandleA("hmiKernelWin.dll");
    if (!real)
        real = LoadLibraryA("hmiKernelWin.dll");
    if (!real) {
        dbg("[otlKernel] KHONG tim thay hmiKernelWin.dll");
        return;
    }
    p_sc_getTimeStamp = (void *)GetProcAddress(real, "?sc_getTimeStamp@@YAKXZ");
    p_sc_sleep = (void *)GetProcAddress(real, "sc_sleep");
    p_sc_setPriority = (void *)GetProcAddress(real, "?sc_setPriority@@YAHIHPAX@Z");
    p_sc_createThread2 = (void *)GetProcAddress(
        real, "?sc_createThread2@@YAPAVHMIThread@@PBDP6AXPAX@ZII1I@Z");
    dbg("[otlKernel] resolve: ts=%p sleep=%p prio=%p thread=%p", p_sc_getTimeStamp,
        p_sc_sleep, p_sc_setPriority, p_sc_createThread2);
}

/* Stub chuyển tiếp: nhảy thẳng sang hàm thật, giữ nguyên ngăn xếp + quy ước gọi. */
__asm__(".text\n"
        ".globl _fwd_sc_getTimeStamp\n_fwd_sc_getTimeStamp:\n\tjmp *_p_sc_getTimeStamp\n"
        ".globl _fwd_sc_sleep\n_fwd_sc_sleep:\n\tjmp *_p_sc_sleep\n"
        ".globl _fwd_sc_setPriority\n_fwd_sc_setPriority:\n\tjmp *_p_sc_setPriority\n"
        ".globl _fwd_sc_createThread2\n_fwd_sc_createThread2:\n\tjmp *_p_sc_createThread2\n");

static int ensure_connected(OtlPort *p)
{
    if (p->connected)
        return 1;
    if (ConnectNamedPipe(p->pipe, NULL)) {
        p->connected = 1;
    } else {
        DWORD e = GetLastError();
        if (e == ERROR_PIPE_CONNECTED) {
            p->connected = 1;
        } else if (e == ERROR_NO_DATA) {
            /* client cũ đã đóng: đặt lại để nghe client mới */
            DisconnectNamedPipe(p->pipe);
        }
    }
    if (p->connected)
        dbg("[otlKernel] COM%d: board mo phong da noi vao %s", p->comm_no, p->name);
    return p->connected;
}

static void drop(OtlPort *p)
{
    DisconnectNamedPipe(p->pipe);
    if (p->connected)
        dbg("[otlKernel] COM%d: board mo phong ngat", p->comm_no);
    p->connected = 0;
}

int __cdecl shim_create(unsigned *out, int comm_no, void *cfg, void *mq)
{
    OtlPort *p;
    char env[32];
    (void)cfg;
    (void)mq;
    if (out)
        *out = 0;
    if (GetEnvironmentVariableA("OTL_EMU_TRACE", env, sizeof(env)) && env[0] == '1')
        g_trace = 1;
    /*
     * Trễ khởi động: InitThd gọi COMM_Create TRƯỚC khi tạo PollingThd/ControlThread...
     * Đo 02/10/2026: nếu các luồng hỏi dữ liệu chạy lúc luồng main còn dựng màn đầu,
     * HMIApp sập 0xC0000005 ở HMIApp+0x143403 (PollingThd gọi hàm ảo trên phần tử
     * chưa dựng xong). Trễ vài giây ở đây cho màn dựng xong trước.
     */
    {
        DWORD ms = 4000;
        if (GetEnvironmentVariableA("OTL_EMU_START_DELAY_MS", env, sizeof(env)))
            ms = (DWORD)atoi(env);
        if (ms) {
            dbg("[otlKernel] COM%d: tre khoi dong %lu ms cho man dung xong", comm_no, ms);
            Sleep(ms);
        }
    }
    p = (OtlPort *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, sizeof(OtlPort));
    if (!p)
        return 16;
    p->magic = OTL_MAGIC;
    p->comm_no = comm_no;
    _snprintf(p->name, sizeof(p->name) - 1, "\\\\.\\pipe\\otl_hmi_com%d", comm_no);
    p->pipe = CreateNamedPipeA(p->name, PIPE_ACCESS_DUPLEX,
                               PIPE_TYPE_BYTE | PIPE_READMODE_BYTE | PIPE_NOWAIT, 1, 8192,
                               8192, 0, NULL);
    if (p->pipe == INVALID_HANDLE_VALUE) {
        dbg("[otlKernel] COM%d: tao pipe %s LOI %lu", comm_no, p->name, GetLastError());
        HeapFree(GetProcessHeap(), 0, p);
        return 16;
    }
    dbg("[otlKernel] COM%d: cho board mo phong o %s", comm_no, p->name);
    if (out)
        *out = (unsigned)p;
    return 0;
}

int __cdecl shim_read(unsigned h, unsigned char *buf, unsigned size, unsigned *nread)
{
    OtlPort *p = (OtlPort *)h;
    DWORD n = 0;
    if (nread)
        *nread = 0;
    if (!p || p->magic != OTL_MAGIC)
        return 8;
    if (!ensure_connected(p)) {
        Sleep(5); /* chưa có ai nối: đừng quay vòng 100% CPU */
        return 0;
    }
    if (!ReadFile(p->pipe, buf, size, &n, NULL)) {
        DWORD e = GetLastError();
        if (e == ERROR_BROKEN_PIPE || e == ERROR_PIPE_NOT_CONNECTED)
            drop(p);
        n = 0;
    }
    if (n) {
        p->rx += n;
        dump("RX", p->comm_no, buf, n);
    }
    if (nread)
        *nread = n;
    return 0;
}

int __cdecl shim_write(unsigned h, unsigned char *buf, unsigned size, unsigned *nwritten,
                       unsigned timeout)
{
    OtlPort *p = (OtlPort *)h;
    unsigned done = 0;
    DWORD t0 = GetTickCount();
    if (nwritten)
        *nwritten = 0;
    if (!p || p->magic != OTL_MAGIC)
        return 8;
    dump("TX", p->comm_no, buf, size);
    if (ensure_connected(p)) {
        while (done < size) {
            DWORD n = 0;
            if (!WriteFile(p->pipe, buf + done, size - done, &n, NULL)) {
                DWORD e = GetLastError();
                if (e == ERROR_BROKEN_PIPE || e == ERROR_PIPE_NOT_CONNECTED || e == ERROR_NO_DATA) {
                    drop(p);
                    break;
                }
            }
            done += n;
            if (done < size) {
                if (GetTickCount() - t0 > (timeout ? timeout : 1000))
                    break;
                Sleep(1);
            }
        }
        p->tx += done;
    }
    if (nwritten)
        *nwritten = size; /* như cổng COM thật: khung đã "lên dây" */
    return 0;
}

int __cdecl shim_release(unsigned h)
{
    OtlPort *p = (OtlPort *)h;
    if (!p || p->magic != OTL_MAGIC)
        return 8;
    dbg("[otlKernel] COM%d: dong (rx=%lu tx=%lu)", p->comm_no, p->rx, p->tx);
    DisconnectNamedPipe(p->pipe);
    CloseHandle(p->pipe);
    p->magic = 0;
    HeapFree(GetProcessHeap(), 0, p);
    return 0;
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)inst;
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(inst);
        resolve();
    }
    return TRUE;
}
