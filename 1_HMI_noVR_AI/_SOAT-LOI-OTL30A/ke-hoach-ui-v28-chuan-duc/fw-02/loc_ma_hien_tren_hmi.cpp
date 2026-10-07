#include <cstdio>
#include <cstdint>
inline bool sttIsOperatorVisible(uint16_t code) {
    if (code == 1) return true;
    if (code == 2 || code == 3 || code == 8 || code == 9 || code == 11) return true;
    if (code >= 21 && code <= 44) {
        if (code == 22 || code == 24 || code == 35 || code == 36 ||
            (code >= 38 && code <= 43)) return false;
        return true;
    }
    // 45–47 là bước tiến trình làm nóng (chờ hội tụ / thổi sạch / chế độ chính xác) — vẫn ẩn.
    // 48–50 là CẢNH BÁO (invariant sai, mất lửa giữa chừng, cảm biến nhảy) — phải lên HMI.
    // Trước 04/10/2026 dải làm nóng dừng ở 44 nên cả ba mã bị lọc mất.
    if (code >= 48 && code <= 50) return true;
    if (code >= 51 && code <= 67) {
        if (code == 51 || code == 53 || code == 54 || code == 56 ||
            code == 64 || code == 65) return false;
        return true;
    }
    if (code >= 81 && code <= 95) {
        if (code == 92 || code == 93) return false;
        return true;
    }
    if (code >= 101 && code <= 120) {
        if (code == 111 || code == 112 || code == 113 ||
            code == 114 || code == 115 || code == 116 || code == 117 ||
            code == 119) return false;
        return true;
    }
    if (code >= 121 && code <= 136) {
        if (code == 122 || code == 123 || code == 124 || code == 125 ||
            code == 126 || code == 127 || code == 129 || code == 133 || code == 134)
            return false;
        return true;
    }
    if (code >= 141 && code <= 160) return false;
    if (code >= 161 && code <= 178) {
        if (code == 165 || code == 166 || code == 167 || code == 174) return false;
        return true;
    }
    if (code >= 201 && code <= 217) {
        if (code == 203 || code == 206 || code == 209 || code == 212 || code == 215)
            return false;
        return true;
    }
    if (code >= 221 && code <= 235) {
        if (code == 223 || code == 224 || code == 227 || code == 230 || code == 235)
            return false;
        return true;
    }
    if (code >= 241 && code <= 249) {
        if (code == 242 || code == 243) return false;
        return true;
    }
    if (code >= 261 && code <= 273) {
        if (code == 270) return false;
        return true;
    }
    if (code >= 281 && code <= 297) {
        if (code >= 288) return false;
        return true;
    }
    if (code >= 301 && code <= 320) {
        if (code == 301 || code == 304 || code == 307 || code == 310 ||
            code == 313 || code == 316 || code == 319) return false;
        return true;
    }
    if (code >= 321 && code <= 330) {
        if (code >= 323 && code <= 328) return false;
        return true;
    }
    if (code >= 351 && code <= 364) {
        if (code >= 351 && code <= 361) return false;
        return true;
    }
    if (code >= 381 && code <= 385) return true;
    // CẢ KHỐI 401–430 (lỗi nghiêm trọng) luôn lên HMI, kể cả mã thêm sau này.
    // Trước 04/10/2026 điều kiện dừng ở 412 → 413 (báo cháy RoR), 414 (cắt gas), 417 (kẹt
    // cửa xả)… thêm sau đều bị lọc mất mà không ai hay. Thêm mã mới vào khối này KHÔNG cần
    // sửa chỗ này, nhưng HMI phải có dòng cảnh báo cùng số thì thợ mới thấy chữ.
    if (code >= 401 && code <= 430) return true;
    return false;
}

int main(){for(int c=0;c<=500;c++) if(sttIsOperatorVisible(c)) printf("%d ",c); return 0;}
