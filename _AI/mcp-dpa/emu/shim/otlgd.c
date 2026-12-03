/*
 * OTLGD.dll — lọc font cho bộ mô phỏng Delta (Qt 5.5.1 trong HMIApp.exe).
 *
 * Vì sao: Qt 5.5.1 (qwindows.dll) đọc vùng nhớ chưa khởi tạo khi duyệt họ font
 * ISOC* (ISOCT2, ISOCP...) do AutoCAD/Inventor cài vào Windows -> HMIApp sập
 * ngẫu nhiên 0xC0000005 / 0xC000041D trong 2-3 giây đầu (bắt được bằng
 * emu_debug.py: ESI=ECX=0xBAADF00D, tên font "ISOCT2" trên ngăn xếp).
 *
 * Cách làm: bản sao qwindows.dll của bộ mô phỏng được vá tên DLL nhập
 * "GDI32.dll" -> "OTLGD.dll" (cùng 9 ký tự). DLL này chuyển tiếp 41 hàm GDI
 * nguyên vẹn (forwarder trong .def) và chỉ bọc EnumFontFamiliesExW để bỏ các
 * họ font trong danh sách chặn. Không đụng font của máy, không ảnh hưởng app khác.
 *
 * Danh sách chặn: biến môi trường OTL_EMU_FONT_BLOCK = "ISOC,ABC" (tiền tố,
 * không phân biệt hoa thường). Mặc định "ISOC".
 */
#include <windows.h>

typedef int(CALLBACK *ENUMW)(const LOGFONTW *, const TEXTMETRICW *, DWORD, LPARAM);

typedef struct {
    ENUMW cb;
    LPARAM lp;
} EnumCtx;

/*
 * Hai danh sách (biến môi trường, phân cách dấu phẩy, không phân biệt hoa thường):
 *   OTL_EMU_FONT_ALLOW = "Arial,Tahoma,..."  -> CHỈ cho qua đúng các họ này (khớp nguyên tên)
 *   OTL_EMU_FONT_BLOCK = "ISOC,..."          -> chặn các họ có TIỀN TỐ này
 * Đo 02/10/2026: chặn ISOC* chưa đủ, Qt còn sập ở "UTM Dinh Tran", "Dutch801 XBd BT"...
 * -> nên dùng danh sách CHO PHÉP (font project dùng + font nền Windows).
 */
#define MAXF 64
static WCHAR g_block[MAXF][40], g_allow[MAXF][40];
static int g_nblock = -1, g_nallow = 0;
static LONG g_skipped = 0;

static int parse_list(const char *var, const char *def, WCHAR out[MAXF][40])
{
    char env[2048];
    int n = 0;
    DWORD len = GetEnvironmentVariableA(var, env, sizeof(env));
    const char *s = (len && len < sizeof(env)) ? env : def;
    while (s && *s && n < MAXF) {
        int k = 0;
        while (*s == ',' || *s == ' ')
            s++;
        while (*s && *s != ',' && k < 39)
            out[n][k++] = (WCHAR)(unsigned char)*s++;
        while (k && out[n][k - 1] == ' ')
            k--;
        out[n][k] = 0;
        if (k)
            n++;
    }
    return n;
}

static void load_lists(void)
{
    g_nallow = parse_list("OTL_EMU_FONT_ALLOW", "", g_allow);
    g_nblock = parse_list("OTL_EMU_FONT_BLOCK", "ISOC", g_block);
}

static WCHAR up(WCHAR c)
{
    return (c >= 'a' && c <= 'z') ? (WCHAR)(c - 32) : c;
}

/* exact=1: khớp nguyên tên; exact=0: khớp tiền tố */
static int match(const WCHAR *pat, const WCHAR *face, int exact)
{
    while (*pat && *face) {
        if (up(*pat) != up(*face))
            return 0;
        pat++;
        face++;
    }
    return exact ? (!*pat && !*face) : !*pat;
}

static int blocked(const WCHAR *face)
{
    int i;
    if (g_nblock < 0)
        load_lists();
    if (face[0] == '@') /* font dọc (CJK): bỏ hết */
        return 1;
    if (g_nallow) {
        for (i = 0; i < g_nallow; i++)
            if (match(g_allow[i], face, 1))
                return 0;
        return 1;
    }
    for (i = 0; i < g_nblock; i++)
        if (match(g_block[i], face, 0))
            return 1;
    return 0;
}

static int CALLBACK filt(const LOGFONTW *lf, const TEXTMETRICW *tm, DWORD type, LPARAM lp)
{
    EnumCtx *c = (EnumCtx *)lp;
    if (lf && blocked(lf->lfFaceName)) {
        if (InterlockedIncrement(&g_skipped) <= 3) {
            char msg[128];
            WideCharToMultiByte(CP_ACP, 0, lf->lfFaceName, -1, msg + 24, 100, 0, 0);
            memcpy(msg, "[OTLGD] bo qua font:    ", 24);
            OutputDebugStringA(msg);
        }
        return 1; /* bỏ qua, duyệt tiếp */
    }
    return c->cb(lf, tm, type, c->lp);
}

typedef int(WINAPI *ENUMEX)(HDC, LPLOGFONTW, ENUMW, LPARAM, DWORD);
static ENUMEX g_real_enum = 0;

int WINAPI otl_EnumFontFamiliesExW(HDC hdc, LPLOGFONTW lf, ENUMW proc, LPARAM lp, DWORD flags)
{
    EnumCtx c;
    if (!g_real_enum) {
        HMODULE g = GetModuleHandleA("gdi32.dll");
        if (!g)
            g = LoadLibraryA("gdi32.dll");
        g_real_enum = (ENUMEX)GetProcAddress(g, "EnumFontFamiliesExW");
        if (!g_real_enum)
            return 0;
    }
    if (lf && lf->lfFaceName[0] && blocked(lf->lfFaceName))
        return 1;
    c.cb = proc;
    c.lp = lp;
    return g_real_enum(hdc, lf, filt, (LPARAM)&c, flags);
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH)
        DisableThreadLibraryCalls(inst);
    return TRUE;
}
