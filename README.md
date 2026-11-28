# TcpIp.py

Công cụ dòng lệnh (CLI) viết bằng Python giúp kiểm tra khả năng kết nối và thu thập thông tin chẩn đoán cơ bản của một website theo từng tầng mạng (**DNS → TCP → TLS → HTTP**), sau đó xuất kết quả dưới dạng **JSON**.

## Tính năng chính

- **Chuẩn hóa URL tự động:** Hỗ trợ nhập tên miền rút gọn (tự động mặc định `https://`) hoặc URL đầy đủ (`http://`, `https://`), tự xác định cổng mặc định (`80` hoặc `443`).
- **Kiểm tra phân giải DNS:** Lấy danh sách các địa chỉ IP được phân giải từ tên miền.
- **Kiểm tra kết nối TCP:** Xác minh khả năng thiết lập kết nối TCP tới máy chủ đích trong thời gian chờ cấu hình.
- **Kiểm tra thông tin TLS/SSL (với HTTPS):** Thu thập phiên bản giao thức TLS, bộ mã hóa (`cipher`) và thông tin cơ bản của chứng chỉ số (`subject`, `issuer`, ngày hết hạn `not_after`).
- **Kiểm tra phản hồi HTTP:** Gửi một yêu cầu `HEAD` nhẹ nhàng để kiểm tra mã trạng thái HTTP (`status` và `reason`) mà không tải toàn bộ nội dung trang.
- **Đầu ra chuẩn JSON:** Dễ dàng đọc trực tiếp hoặc tích hợp vào các pipeline, script tự động hóa.

## Yêu cầu hệ thống

- **Python 3.9+** (sử dụng thư viện chuẩn của Python, không cần cài đặt thêm gói bên ngoài).

## Cài đặt

Tải trực tiếp file `TcpIp.py` về máy hoặc clone repository của bạn:

```bash
git clone https://github.com/TranHieu-1405/TcpIp.py
cd ~/Downloads
ls -la TcpIp.py
python3 TcpIp.py example.com
```

## Cách sử dụng

Chạy script từ terminal với tên miền hoặc URL cần kiểm tra:

```bash
python TcpIp.py example.com
```

### Các tùy chọn dòng lệnh

| Tham số / Cờ | Mô tả | Mặc định |
| :--- | :--- | :--- |
| `url` | Tên miền hoặc URL website cần kiểm tra (bắt buộc). | - |
| `--timeout` | Thời gian chờ kết nối tính bằng giây (phải lớn hơn `0`). | `5.0` |
| `-h`, `--help` | Hiển thị hướng dẫn sử dụng. | - |

### Ví dụ

1. **Kiểm tra nhanh một tên miền (mặc định HTTPS, timeout 5s):**
   ```bash
   python TcpIp.py google.com
   ```

2. **Kiểm tra một URL cụ thể kèm đường dẫn và tùy chỉnh timeout:**
   ```bash
   python TcpIp.py https://example.com/status --timeout 10
   ```

3. **Kiểm tra một dịch vụ chạy HTTP trên cổng tùy chỉnh:**
   ```bash
   python TcpIp.py http://localhost:8080
   ```

4. **Lưu kết quả ra file JSON:**
   ```bash
   python TcpIp.py example.com > report.json
   ```

## Ví dụ kết quả đầu ra

```json
{
  "url": "https://example.com/",
  "hostname": "example.com",
  "port": 443,
  "dns": {
    "addresses": [
      "93.184.216.34"
    ],
    "error": null
  },
  "tcp": {
    "connected": true,
    "peer": "93.184.216.34",
    "error": null
  },
  "tls": {
    "version": "TLSv1.3",
    "cipher": "TLS_AES_256_GCM_SHA384",
    "certificate": {
      "subject": [
        [
          [
            "commonName",
            "www.example.org"
          ]
        ]
      ],
      "issuer": [
        [
          [
            "organizationName",
            "DigiCert Inc"
          ]
        ]
      ],
      "not_after": "Jan 15 23:59:59 2027 GMT"
    },
    "error": null
  },
  "http": {
    "status": 200,
    "reason": "OK",
    "error": null
  }
}
```

## Quy ước xử lý

- Chỉ hỗ trợ hai giao thức `http://` và `https://`.
- Không chấp nhận URL có chứa thông tin xác thực dạng `username:password@host`.
- Nếu bước phân giải **DNS** thất bại, các bước kiểm tra **TCP**, **TLS** và **HTTP** sẽ được bỏ qua tự động.
