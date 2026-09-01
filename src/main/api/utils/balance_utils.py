class BalanceUtils:
    @staticmethod
    def get_balance_after_deposit(initial_balance: float, deposit_amount: float) -> float:
        return initial_balance + deposit_amount

    @staticmethod
    def get_balance_after_transfer_sender(
            initial_balance: float,
            transfer_amount: float
    ) -> float:
        return initial_balance - transfer_amount

    @staticmethod
    def get_balance_after_transfer_receiver(
            initial_balance: float,
            transfer_amount: float
    ) -> float:
        return initial_balance + transfer_amount

    @staticmethod
    def get_balance_after_credit(
            initial_balance: float,
            credit_amount: float
    ) -> float:
        return initial_balance + credit_amount

    @staticmethod
    def get_balance_after_repay(
            initial_balance: float,
            repay_amount: float
    ) -> float:
        return initial_balance - repay_amount
    @staticmethod
    def get_balance_after_deposit_and_transfer(
            initial_balance: float,
            deposit_amount: float,
            transfer_amount: float
    ) -> float:
        return initial_balance + deposit_amount - transfer_amount

    @staticmethod
    def get_credit_balance_after_request(
            credit_amount: float
    ) -> float:
        return -credit_amount

    @staticmethod
    def get_balance_after_credit_deposit_and_repay(
            initial_balance: float,
            credit_amount: float,
            deposit_amount: float,
            repay_amount: float
    ) -> float:
        return initial_balance + credit_amount + deposit_amount - repay_amount

