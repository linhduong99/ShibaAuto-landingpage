# Shiba Auto — Landing Page

Trang giới thiệu Shiba Auto, auto cho Mộng Kiếm Hiệp, Mộng Chí Tôn, Võ Lâm Chân Mệnh, Võ Lâm Cửu Mệnh.

HTML, CSS và JS nằm chung trong `index.html`, không cần build. Ảnh giao diện nằm ở `shots/`, phải đưa lên hosting cùng `index.html`. Font lấy từ Google Fonts qua CDN.

## Chạy thử

Mở trực tiếp `index.html` bằng trình duyệt, hoặc chạy một web server tĩnh:

```powershell
python -m http.server 8000
```

Rồi vào http://localhost:8000

## Ảnh giao diện

`shots/` là ảnh chụp giao diện thật của dashboard với tài khoản mẫu, không phải tài khoản thật. Khi giao diện auto đổi thì chụp lại:

```powershell
pip install playwright pillow      # lần đầu, máy cần có Chrome
python tools/capture.py            # đọc ../VLCM-auto; thư mục khác thì truyền đường dẫn vào sau
```

Mỗi màn có hai ảnh: `<tên>.webp` cho máy tính, `<tên>-m.webp` cho điện thoại. Tên nhân vật, số liệu mẫu sửa trong `tools/capture.py`.

## Liên hệ & SEO

- Các nút liên hệ và mã QR trỏ về nhóm Zalo `https://zalo.me/g/cuyyjpst6ssfei4cwmlu`.
- Mã QR ở khối liên hệ là SVG inline (`<svg class="qr">`) mã hoá đúng link trên. Đổi nhóm thì tạo QR mới (vd. npm `qrcode`: `QRCode.toString(url,{type:'svg'})`) và thay thẻ đó.
- SEO: `title`, `description`, `keywords`, Open Graph, JSON-LD (`SoftwareApplication` + `FAQPage`). Sửa câu hỏi ở mục Hỏi đáp thì sửa cả `FAQPage`.

## Tuỳ biến

- **Màu sắc**: sửa các biến trong `:root` ở đầu phần `<style>`.
- **Danh sách tính năng**: `<section id="tinhnang">`.
- **Giá**: để "liên hệ" trong mục Hỏi đáp, không ghi số cụ thể.

## Favicon

Favicon và logo (ở nav) dùng chung ảnh đầu Shiba, nhúng thẳng vào `index.html` dưới dạng base64:

- **Favicon** 64×64, nằm trong thẻ `<link rel="icon">`
- **Logo** 96×96, khai báo một lần trong CSS `.logo .mark` rồi dùng ở nav (38px)

| File | Dùng để làm gì |
| --- | --- |
| `icon-source.png` | Ảnh gốc 1254×1254, nền trong suốt |
| `make-favicon.ps1` | Script tạo lại toàn bộ icon từ ảnh gốc |
| `apple-touch-icon.png` | 180×180, cho iPhone/iPad khi lưu ra màn hình chính |
| `shiba-icon-512.png` | 512×512, để dành cho `og:image` khi share link |

Muốn đổi icon khác: thay `icon-source.png` rồi chạy

```powershell
powershell -ExecutionPolicy Bypass -File make-favicon.ps1
```

Script tự cắt viền trong suốt, chừa 6% padding, xuất các kích thước, ghi base64 mới vào cả favicon và logo trong `index.html`, rồi đọc ngược lại để kiểm tra ảnh giải mã được.

## Triển khai

Tên miền: **https://shiba-auto.com** (đã ghi trong `canonical`, `og:url`, `og:image`, `twitter:image`, JSON-LD, `robots.txt`, `sitemap.xml`).

| File | Dùng để làm gì |
| --- | --- |
| `CNAME` | Báo GitHub Pages tên miền riêng `shiba-auto.com` |
| `robots.txt` | Cho phép bot tìm kiếm vào trang, chỉ đường tới sitemap |
| `sitemap.xml` | Danh sách URL gửi cho Google / Bing; đổi `lastmod` khi sửa nội dung lớn |

### GitHub Pages

1. Repo → **Settings → Pages**: Source chọn nhánh `main`, folder `/ (root)`.
2. Ô **Custom domain** điền `shiba-auto.com` (file `CNAME` đã có sẵn), bấm Save.
3. DNS xong và GitHub cấp chứng chỉ thì tích **Enforce HTTPS**.

### Bản ghi DNS (tạo ở nơi mua tên miền)

| Loại | Tên / Host | Giá trị |
| --- | --- | --- |
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| AAAA | `@` | `2606:50c0:8000::153` |
| AAAA | `@` | `2606:50c0:8001::153` |
| AAAA | `@` | `2606:50c0:8002::153` |
| AAAA | `@` | `2606:50c0:8003::153` |
| CNAME | `www` | `linhduong99.github.io` |

Xoá các bản ghi A / CNAME mặc định (trang đỗ của nhà đăng ký) trước khi thêm. DNS thường nhận sau vài phút đến vài giờ.

### Sau khi trang chạy

- Thêm trang vào [Google Search Console](https://search.google.com/search-console) (loại Domain, xác minh bằng bản ghi TXT), rồi gửi `https://shiba-auto.com/sitemap.xml`.
- Làm tương tự với [Bing Webmaster Tools](https://www.bing.com/webmasters) (có thể nhập thẳng từ Search Console).

Các file PNG ở thư mục gốc không bắt buộc phải lên hosting — thiếu chúng thì trang vẫn chạy, chỉ mất icon khi lưu ra màn hình chính iPhone. Riêng `apple-touch-icon.png` và `shiba-icon-512.png` (ảnh share link) nên để cùng cấp với `index.html`.
