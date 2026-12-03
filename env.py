from random import Random

from contract_env import Task


class InventoryTask(Task):
    boxes: int
    items_per_box: int
    received_boxes: int
    items_per_received_box: int
    sold: int
    reserved: int
    recipients: int


def reset(seed: int) -> InventoryTask:
    """Sinh lại cùng một bài toán số nguyên khi dùng cùng seed."""
    rng = Random(seed)
    difficulty = seed % 3

    boxes = rng.randint(7, 32)
    items_per_box = rng.randint(12, 50)
    received_boxes = rng.randint(2, 8) if difficulty >= 1 else 1
    items_per_received_box = rng.randint(10, 35)
    total = boxes * items_per_box + received_boxes * items_per_received_box
    reserved = rng.randint(5, 25) if difficulty == 2 else 0
    recipients = rng.randint(3, 12)

    # Chọn số món mỗi người trước để phép chia luôn hết và lượng bán dương.
    answer = rng.randint(2, (total - reserved - 1) // recipients)
    sold = total - reserved - answer * recipients

    if received_boxes == 1:
        received_text = f"Cửa hàng nhập thêm {items_per_received_box} sản phẩm lẻ. "
    else:
        received_text = (
            f"Cửa hàng nhập thêm {received_boxes} thùng, "
            f"mỗi thùng có {items_per_received_box} sản phẩm. "
        )
    reserved_text = f"Cửa hàng để riêng {reserved} sản phẩm làm mẫu. " if reserved else ""
    question = (
        f"Một cửa hàng có {boxes} thùng hàng, mỗi thùng có {items_per_box} sản phẩm. "
        f"{received_text}Cửa hàng bán {sold} sản phẩm. {reserved_text}"
        f"Số sản phẩm còn lại được chia đều cho {recipients} người. "
        "Mỗi người nhận bao nhiêu sản phẩm?"
    )

    return {
        "task_id": f"inventory-v1-{seed}",
        "seed": seed,
        "question": question,
        "answer": answer,
        "boxes": boxes,
        "items_per_box": items_per_box,
        "received_boxes": received_boxes,
        "items_per_received_box": items_per_received_box,
        "sold": sold,
        "reserved": reserved,
        "recipients": recipients,
    }
