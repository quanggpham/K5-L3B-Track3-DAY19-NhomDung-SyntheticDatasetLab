from env import InventoryTask


def solve(task: InventoryTask) -> int:
    """Tính số sản phẩm mỗi người nhận từ các số liệu trong đề."""
    starting_stock = task["boxes"] * task["items_per_box"]
    received_stock = task["received_boxes"] * task["items_per_received_box"]
    remaining_stock = starting_stock + received_stock - task["sold"] - task["reserved"]
    recipients = task["recipients"]
    if remaining_stock < 0 or recipients <= 0:
        raise ValueError("Số sản phẩm còn lại và số người nhận không hợp lệ")

    answer, remainder = divmod(remaining_stock, recipients)
    if remainder:
        raise ValueError("Số sản phẩm còn lại không chia hết cho số người nhận")
    return answer
