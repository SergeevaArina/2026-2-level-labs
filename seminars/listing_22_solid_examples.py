"""
Programming 2026.

Seminar 16.

SOLID - examples.
"""

# pylint: disable=too-few-public-methods,missing-class-docstring,missing-function-docstring
# pylint: disable=function-redefined,broad-exception-raised
# mypy: disable-error-code="no-redef,override,call-arg"

# ======================----------======================
#        S - Single Responsibility Principle.
# ======================----------======================

# A class or module should have only one reason to change,
# meaning it handles a single focused job.
# Separate unrelated concerns like data validation,
# database storage, and email sending


# ===================---Incorrect---===================


class CoffeeMachine:
    def make_drink(self) -> None:
        print("Brewing an espresso")

    def process_payment(self, card: str) -> None:
        print(f"Processing payment from {card}")


# ===================----Correct----===================


class CoffeeMachine:
    def make_drink(self) -> None:
        print("Brewing an espresso")


class PaymentTerminal:
    def process_payment(self, card: str) -> None:
        print(f"Processing payment from {card}")


# ======================----------======================
#                O - Open/Closed Principle.
# ======================----------======================

# Modules should be open for extension but closed for modification.
# Add new behavior using interfaces, polymorphism, or composition
# instead of altering tested existing code


# ===================---Incorrect---===================


class CoffeeMachine:
    def make_drink(self, drink: str) -> None:
        if drink == "espresso":
            print("Brewing an espresso")
        elif drink == "latte":
            print("Brewing a latte")


# ===================----Correct----===================


class Drink:
    def prepare(self) -> None:
        pass


class Espresso(Drink):
    def prepare(self) -> None:
        print("Brewing an espresso")


class Latte(Drink):
    def prepare(self) -> None:
        print("Brewing a latte")


class CoffeeMachine:
    def make_drink(self, drink: Drink) -> None:
        drink.prepare()


# ======================----------======================
#         L — Liskov Substitution Principle.
# ======================----------======================

# Child classes should seamlessly replace their parent classes
# without breaking the app.
# Any override must follow the parent's rules
# instead of throwing unexpected exceptions or doing nothing.


class Drink:
    def prepare(self) -> None:
        pass


class Espresso(Drink):
    def prepare(self) -> None:
        print("Brewing an espresso")


class CoffeeMachine:
    def make_drink(self, drink: Drink) -> None:
        drink.prepare()


def serve(machine: CoffeeMachine, drink: Drink) -> None:
    machine.make_drink(drink)


# ===================---Incorrect---===================


class CatCoffeeMachine(CoffeeMachine):
    def make_drink(self, drink: Drink) -> None:
        raise Exception("I can't brew drinks I have paws")


# serve(CatCoffeeMachine(), Espresso())  # Raises Exception

# ===================----Correct----===================


class CatCoffeeMachine(CoffeeMachine):
    def make_drink(self, drink: Drink) -> None:
        print("At least I know how to push buttons")
        drink.prepare()


# serve(CatCoffeeMachine(), Espresso())  # Works seamlessly


# ======================----------======================
#        I - Interface Segregation Principle.
# ======================----------======================

# Clients should not be forced to depend
# on methods they do not use.
# Split large, general-purpose interfaces into smaller,
# role-specific ones.


# ===================---Incorrect---===================


class SuperMachineInterface:
    def make_drink(self, drink: str) -> None:
        pass

    def froth_milk(self) -> None:
        pass


class CheapCoffeeMachine(SuperMachineInterface):
    def make_drink(self, drink: str) -> None:
        print(f"Brewing {drink}")

    def froth_milk(self) -> None:
        raise NotImplementedError("Cannot froth milk")


# ===================----Correct----===================


class CoffeeBrewer:
    def make_drink(self, drink: str) -> None:
        pass


class MilkFrother:
    def froth_milk(self) -> None:
        pass


class CheapCoffeeMachine(CoffeeBrewer):
    def make_drink(self, drink: str) -> None:
        print(f"Brewing {drink}")


class ExpensiveCoffeeMachine(CoffeeBrewer, MilkFrother):
    def make_drink(self, drink: str) -> None:
        print(f"Brewing an excellent {drink}")

    def froth_milk(self) -> None:
        print("Frothing milk")


# ======================----------======================
#        D - Dependency Inversion Principle.
# ======================----------======================

# High-level modules and low-level modules
# should not depend directly on each other;
# instead, both should depend on abstractions.
# Pass dependencies from the outside
# rather than creating them inside a class,
# so components can be easily swapped without breaking the code.


# ===================----Incorrect---===================
class BladeGrinder:
    def grind(self) -> None:
        print("Grinding coffee beans using blades")


class CoffeeMachine:
    def __init__(self) -> None:
        self.grinder = BladeGrinder()

    def make_drink(self) -> None:
        self.grinder.grind()
        print("Brewing an espresso")


# ===================----Correct----===================


class Grinder:
    def grind(self) -> None:
        pass


class BladeGrinder(Grinder):
    def grind(self) -> None:
        print("Grinding coffee beans using blades")


class BurrGrinder(Grinder):
    def grind(self) -> None:
        print("Grinding coffee beans using burrs")


class CoffeeMachine:
    def __init__(self, grinder: Grinder) -> None:
        self.grinder = grinder

    def make_drink(self) -> None:
        self.grinder.grind()
        print("Brewing an espresso")


# blade_coffee_machine = CoffeeMachine(BladeGrinder())
# blade_coffee_machine.make_drink()
# burr_coffee_machine = CoffeeMachine(BurrGrinder())
# burr_coffee_machine.make_drink()
