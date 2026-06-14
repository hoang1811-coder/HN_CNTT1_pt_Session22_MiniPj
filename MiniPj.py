import logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

devices = [
    {'id': 'M01', 'location': 'Mechanical Shop A',
        'old_index': 1200, 'new_index': 4500, 'status': 'Normal'},
    {'id': 'M02', 'location': 'Assembly Line B',
        'old_index': 2300, 'new_index': 8500, 'status': 'Overload'}
]


def show_devices(devices_list):
    logger.debug(
        f"Đang truy vấn danh sách thiết bị. Hiện có {len(devices_list)} thiết bị.")

    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return

    print("\n--- DANH SÁCH THIẾT BỊ GIÁM SÁT ---")
    print(f"{'MÃ TB':<7} | {'VỊ TRÍ PHÂN XƯỞNG':<25} | {'CHỈ SỐ CŨ':>10} | {'CHỈ SỐ MỚI':>10} | {'TRẠNG THÁI':<10}")
    print("-" * 75)
    for device in devices_list:
        print(f"{device['id']:<7} | {device['location']:<25} | {device['old_index']:>10.1f} | {device['new_index']:>10.1f} | {device['status']:<10}")
    print("-" * 75)


def update_indices(devices_list):
    logger.debug("Bắt đầu quy trình cập nhật chỉ số điện (check-in).")
    print("\n--- CẬP NHẬT CHỈ SỐ ĐIỆN ---")
    while True:
        device_id = input("Nhập mã thiết bị: ").strip()
        if not device_id:
            print("Mã thiết bị không được để trống!")
            continue

        is_exist = None
        for device in devices_list:
            if device["id"] == device_id:
                is_exist = device
                break

        if is_exist == None:
            print(
                "[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
            logger.error("[Lỗi]: Kỹ thuật viên nhập mã thiết bị không tồn tại")
            return
        break

    while True:
        try:
            old_index_input = input("Nhập chỉ số cũ: ")
            new_index_input = input("Nhập chỉ số mới: ")

            old_index = float(old_index_input)
            new_index = float(new_index_input)

            if old_index < 0 or new_index < 0:
                print(
                    "[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                logger.error(
                    "[Lỗi]: Kỹ thuật viên nhập số âm tại ô chỉ số điện.")
                continue

            if new_index < old_index:
                print(
                    "[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                logger.error("[Lỗi]: Chỉ số mới nhỏ hơn chỉ số cũ.")
                continue

            device["old_index"] = old_index
            device["new_index"] = new_index
            print(
                f"[Thành công]: Thiết bị {device} đã được cập nhật số liệu mới.")
            logger.info(
                f"[Thành công]: Đã check-in số liệu cho thiết bị {device_id}.")
            break
        except ValueError:
            print(
                "[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
            logger.error(
                "[Lỗi]: Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện.")


def trigger_overload_alert(devices_list):
    logger.debug("Bắt đầu xử lý kích hoạt trạng thái quá tải.")
    print("\n--- KÍCH HOẠT TRẠNG THÁI CẢNH BÁO ---")
    while True:
        device_id = input("Nhập mã thiết bị cần duyệt: ").strip()
        if not device_id:
            print("Mã thiết bị không được để trống!")
            continue

        found_device = None
        for device in devices_list:
            if device["id"] == device_id:
                found_device = device
                break

        if found_device == None:
            print(
                "[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
            logger.error(
                f"[Lỗi]: Không tìm thấy thiết bị {device_id} để kích hoạt quá tải.")
            return
        break
    consumption = found_device["new_index"] - found_device["old_index"]
    print(
        f"Tìm thấy thiết bị tại: {found_device["location"]}. (Lượng tiêu thụ: {consumption} kWh)")
    if consumption > 5000:
        if device["status"] == "Normal":
            device["status"] = "Overload"
            logger.warning(
                f"[Cảnh báo]: Thiết bị {device_id} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!")
            print(
                f"[Thành công]: Thiết bị {device_id} đã được kích hoạt trạng thái OVERLOAD")
        else:
            print(
                "[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!")
            logger.warning(
                f"[Cảnh báo]: Thiết bị {device_id} đã ở trạng thái OVERLOAD từ trước.")


def calculate_energy_financials(devices_list):
    logger.debug(
        f"Đang tính toán chi phí năng lượng cho {len(devices_list)} thiết bị")
    if not devices_list:
        return (0.0, 0.0, 0.0)

    total_kwh = sum(device["new_index"] - device["old_index"]
                    for device in devices_list)
    base_rate = 3000

    if total_kwh >= 50000:
        discount_percentage = 3
    else:
        discount_percentage = 0

    total_cost_before_discount = total_kwh * base_rate
    total_cost_after_discount = total_cost_before_discount * \
        (1 - discount_percentage / 100)
    return (total_kwh, discount_percentage, total_cost_after_discount)


def main():
    while True:
        print("\n==================================================")
        print("  SMART ENERGY MONITOR - PHÒNG CƠ ĐIỆN  ")
        print("==================================================")
        print("1. Xem danh sách thiết bị giám sát")
        print("2. Cập nhật chỉ số điện tiêu thụ (Check-in)")
        print("3. Kích hoạt trạng thái cảnh báo quá tải")
        print("4. Tính tổng lượng điện & Chi phí năng lượng")
        print("5. Thoát chương trình")
        print("==================================================")
        try:
            choice_input = input("Mời chọn chức năng (1-5): ").strip()
            if not choice_input:
                continue
            choice = int(choice_input)

            if choice == "1":
                show_devices(devices)
            elif choice == "2":
                update_indices(devices)
            elif choice == "3":
                trigger_overload_alert(devices)
            elif choice == "4":
                print("\n--- BÁO CÁO TÀI CHÍNH NĂNG LƯỢNG ---")
                total_kwh, discount, final_cost = calculate_energy_financials(
                    devices)
                print(
                    f"+ Tổng lượng điện tiêu thụ thực tế: {total_kwh:,.1f} kWh")
                print(f"+ Tỷ lệ chiết khấu áp dụng từ nhà nước: {discount}%")
                print(
                    f"+ Tổng chi phí năng lượng phải trả sau chiết khấu: {final_cost:,.0f} VND")
            elif choice == "5":
                print("Cảm ơn bạn đã sử dụng phần mềm Smart Energy Monitor!")
                break
            else:
                print(
                    "[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
                logger.error("[Lỗi]: Người dùng nhập số ngoài phạm vi menu")
        except ValueError:
            print(
                "[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
            logger.error(
                "[Lỗi]: Người dùng nhập sai định dạng menu (Không phải số nguyên)")


if __name__ == "__main__":
    main()