import random
import uuid

class OperationDataGenerator:
    @staticmethod
    def get_deposit_amount() -> int:
        return random.randint(1000, 9000)

    @staticmethod
    def get_deposit_boundary_amounts() -> list[int]:
        return [1000, 9000]

    @staticmethod
    def get_invalid_deposit_amounts() -> list[int]:
        return [
            random.randint(1, 999),
            random.randint(9001, 10000)
        ]
    @staticmethod
    def get_wrong_password() -> str:
        return f"wrong_password_{uuid.uuid4().hex}"
    @staticmethod
    def get_overflow_account_id() -> int:
        return random.randint(2_147_483_648, 9_999_999_999)

    @staticmethod
    def get_nonexistent_account_id() -> int:
        return random.randint(1_000_000_000, 2_000_000_000)

    @staticmethod
    def get_transfer_amount() -> int:
        return random.randint(500, 10000)

    @staticmethod
    def get_credit_amount() -> int:
        return random.randint(5000, 15000)

    @staticmethod
    def get_credit_term_months() -> int:
        return 12

    @staticmethod
    def get_repay_amount_exceeding_balance(
            available_balance: int
    ) -> int:
        return available_balance + random.randint(1, 9999)

    @staticmethod
    def get_repay_amount_exceeding_debt(
            debt_amount: int
    ) -> int:
        return debt_amount + random.randint(1, 1000)

    @staticmethod
    def get_repay_amount_less_than_debt(debt_amount: int) -> int:
        return debt_amount - random.randint(1, 1000)

    @staticmethod
    def get_nonexistent_credit_id() -> int:
        return random.randint(1_000_000_000, 2_000_000_000)