from order_manager import OrderManager


def format_position(position) -> str:
    return (
        f"{position.symbol} | {position.transaction_type} | qty={position.quantity} "
        f"entry={position.entry_price:.2f} stop={position.stop_loss:.2f} take={position.take_profit:.2f} "
        f"status={position.status}"
    )


def render_console(manager: OrderManager) -> None:
    print("\n=== Kite Trading Bot Console Dashboard ===")
    print(f"Open positions: {len(manager.positions)}")
    for position in manager.positions.values():
        print(format_position(position))
    print("\nRecent logs:")
    for message in manager.logs[-8:]:
        print(f" - {message}")
    print("========================================\n")
