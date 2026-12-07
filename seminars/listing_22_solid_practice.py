"""
Programming 2026.

Seminar 16.

SOLID - practice.

Refactor the code below to follow all 5 SOLID principles:
S - Move print_receipt and format_receipt out of Shop into a separate ReceiptPrinter class.
    Receipt formatting and purchase logic have different reasons to change.
O - Replace if/elif discounts in Shop.buy with a Discount base class and subclasses
    (NoDiscount, StudentDiscount, CouponDiscount), so new discounts can be added
    without modifying existing tested code in Shop.buy.
L - Fix SmsSender.send so it honors Sender's contract (accepts messages of any length
    by splitting long messages into chunks instead of raising ValueError)
    and can safely replace EmailSender.
I - Split Payment into Payable and Refundable so CashPayment
    only implements pay.
D - Create a Sender base class inherited by EmailSender and SmsSender, and pass sender
    into Shop.__init__ instead of creating SmsSender() inside.
"""

# pylint: disable=too-few-public-methods, duplicate-code

from typing import Protocol


class Discount:
    """
    Base class for price discounts.
    """

    def apply(self, price: float) -> float:
        """
        Apply a discount to the given price.

        Args:
            price (float): Original item price.

        Returns:
            float: Price after applying the discount.
        """


class StudentDiscount(Discount):
    """
    Applies a 20% student discount.
    """

    def apply(self, price: float) -> float:
        """
        Apply a 20% discount to the given price.

        Args:
            price (float): Original item price.

        Returns:
            float: Discounted price.
        """
        return price * 0.8


class CouponDiscount(Discount):
    """
    Applies a fixed coupon discount.
    """

    def __init__(self, discount: float) -> None:
        """
        Initialize the coupon discount.

        Args:
            discount (float): Discount amount.
        """
        self.discount = discount

    def apply(self, price: float) -> float:
        """
        Subtract the coupon discount from the given price.

        Args:
            price (float): Original item price.

        Returns:
            float: Discounted price.
        """
        return max(0, price - self.discount)


class EmailSender:
    """
    Sends notifications by email.
    """

    def send(self, message: str) -> None:
        """
        Send a notification message by email.

        Args:
            message (str): Notification text to send.
        """
        print(f"Email: {message}")


class SmsSender:
    """
    Sends notifications by SMS.
    """

    MAX_LENGTH = 30

    def send(self, message: str) -> None:
        """
        Send a notification message by SMS.

        Message should not be longer than self.MAX_LENGTH.

        Args:
            message (str): Notification text to send.

        Raises:
            ValueError: If message exceeds MAX_LENGTH.
        """
        if len(message) > self.MAX_LENGTH:
            raise ValueError("SMS message is too long")
        print(f"SMS: {message}")


class Payment(Protocol):
    """
    Base payment interface supporting payment and refund.
    """

    def pay(self, amount: float) -> None:
        """
        Process a payment.

        Args:
            amount (float): Amount to pay.
        """

    def refund(self, amount: float) -> None:
        """
        Process a refund.

        Args:
            amount (float): Amount to refund.
        """


class CashPayment(Payment):
    """
    Processes cash payments.
    """

    def pay(self, amount: float) -> None:
        """
        Process a cash payment.

        Args:
            amount (float): Amount to pay.

        Raises:
            ValueError: If amount is negative.
        """
        if amount < 0:
            raise ValueError("Amount cannot be negative")
        print(f"Paid {amount} in cash")

    def refund(self, amount: float) -> None:
        """
        Reject online refunds for cash payments.

        Args:
            amount (float): Amount to refund.

        Raises:
            NotImplementedError: Cash has no online refund.
        """
        raise NotImplementedError("Cash has no online refund")


class Shop:
    """
    Handles purchases and receipt printing.
    """

    def __init__(self) -> None:
        """
        Initialize the shop with an SMS sender.
        """
        self.sender = SmsSender()

    def buy(self, item: str, price: float, discount_type: str, payment: Payment) -> float:
        """
        Buy an item, process payment, and send a notification.

        Args:
            item (str): Name of the item.
            price (float): Original item price.
            discount_type (str): Discount name ("coupon", "student", or other).
            payment (Payment): Payment method.

        Returns:
            float: Final price after discount.
        """
        if discount_type == "coupon":
            total = CouponDiscount(200).apply(price)
        elif discount_type == "student":
            total = StudentDiscount().apply(price)
        else:
            total = price

        payment.pay(total)
        self.sender.send(f"Bought {item} for {total}")
        return total

    def print_receipt(self, item: str, total: float) -> None:
        """
        Print a purchase receipt.

        Args:
            item (str): Name of the purchased item.
            total (float): Final paid total.
        """
        print(self.format_receipt(item, total))

    def format_receipt(self, item: str, total: float) -> str:
        """
        Format a purchase receipt.

        Args:
            item (str): Name of the purchased item.
            total (float): Final paid total.

        Returns:
            str: Formatted receipt.
        """
        return f"Receipt: {item} - {total}"


def main() -> None:
    """
    Launch listing and demonstrate SOLID.
    """
    shop = Shop()
    total = shop.buy("Book", 100, "coupon", CashPayment())
    shop.print_receipt("Book", total)

    # Uncomment after refactoring to check your solution:
    # book1 = "1984"
    # book2 = "The Ballad of Songbirds and Snakes"

    # shop = Shop(SmsSender())
    # total1 = shop.buy(book1, 100, CouponDiscount(200), CashPayment())
    # assert total1 == 0
    # ReceiptPrinter().print_receipt(book1, total1)

    # total2 = shop.buy(book2, 100, StudentDiscount(), CardPayment())
    # assert total2 == 80
    # ReceiptPrinter().print_receipt(book2, total2)
    # CardPayment().refund(total2)
    # print("===================================")
    # print("Everything works!")


if __name__ == "__main__":
    main()
