from dataclasses import dataclass


@dataclass
class User:
    id: int
    is_logged_in: bool
    email_verified: bool
    is_blocked: bool
    loyalty_tier: str


@dataclass
class Cart:
    subtotal: float
    items: list[str]
    coupon: str | None = None


def checkout_errors(user: User, cart: Cart) -> list[str]:
    errors = []

    if not user.is_logged_in:
        errors.append("User must be logged in")
    if not user.email_verified:
        errors.append("User email must be verified")
    if user.is_blocked:
        errors.append("User is blocked")
    if cart.subtotal <= 0:
        errors.append("Cart must be positive")
    if len(cart.items) == 0:
        errors.append("Cart must contain items")

    return errors


def can_checkout(user: User, cart: Cart) -> bool:
    return len(checkout_errors(user, cart)) == 0


def calculate_discount(user: User, cart: Cart) -> float:
    discount = 0.0

    if user.loyalty_tier == "gold":
        discount += 0.10
    elif user.loyalty_tier == "silver":
        discount += 0.05

    if cart.coupon == "WELCOME10":
        discount += 0.10

    return min(discount, 0.25)


def calculate_tax(amount: float, state: str) -> float:
    tax_rates = {
        "CA": 0.0925,
        "NY": 0.08875,
        "TX": 0.0625,
    }
    return amount * tax_rates.get(state, 0.05)


def calculate_total(user: User, cart: Cart, state: str) -> float:
    discount = calculate_discount(user, cart)
    discounted_subtotal = cart.subtotal * (1 - discount)
    tax = calculate_tax(discounted_subtotal, state)
    return round(discounted_subtotal + tax, 2)


def should_flag_order(user: User, cart: Cart, total: float) -> bool:
    if total > 1000:
        return True
    if len(cart.items) > 20:
        return True
    if user.loyalty_tier == "new" and total > 300:
        return True
    return False


def place_order(user: User, cart: Cart, state: str) -> dict:
    if not can_checkout(user, cart):
        return {"status": "rejected", "reason": "User cannot checkout"}

    total = calculate_total(user, cart, state)
    flagged = should_flag_order(user, cart, total)

    return {
        "status": "review" if flagged else "confirmed",
        "user_id": user.id,
        "items": cart.items,
        "total": total,
    }


# 👇 DEMO ENTRY POINT
if __name__ == "__main__":
    print("=== DEMO: Order System ===\n")

    # Scenario 1: Normal user
    user1 = User(
        id=1,
        is_logged_in=True,
        email_verified=True,
        is_blocked=False,
        loyalty_tier="gold"
    )

    cart1 = Cart(
        subtotal=120.0,
        items=["book", "pen"],
        coupon="WELCOME10"
    )

    order1 = place_order(user1, cart1, "CA")
    print("Scenario 1 (Gold user with coupon):")
    print(order1, "\n")

    # Scenario 2: Risky order
    user2 = User(
        id=2,
        is_logged_in=True,
        email_verified=True,
        is_blocked=False,
        loyalty_tier="new"
    )

    cart2 = Cart(
        subtotal=500.0,
        items=["laptop", "monitor", "keyboard"]
    )

    order2 = place_order(user2, cart2, "NY")
    print("Scenario 2 (High-value new user):")
    print(order2, "\n")

    # Scenario 3: Invalid checkout
    user3 = User(
        id=3,
        is_logged_in=False,
        email_verified=False,
        is_blocked=False,
        loyalty_tier="silver"
    )

    cart3 = Cart(
        subtotal=50.0,
        items=["notebook"]
    )

    order3 = place_order(user3, cart3, "TX")
    print("Scenario 3 (Not logged in):")
    print(order3, "\n")

    print("=== END DEMO ===")
