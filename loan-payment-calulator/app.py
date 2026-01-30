from decimal import Decimal, ROUND_HALF_UP, getcontext

# Set precision high enough for monthly calculations
getcontext().prec = 12


def to_decimal(value: str | int | float) -> Decimal:
    return Decimal(str(value))


def amortization_schedule(
    principal: float,  # $20,000
    annual_rate: float,  # 5
    years: float,  # 5
    monthly_payment: float | None = None,
    print_table: bool = True,
):
    # Convert inputs to Decimal
    principal = to_decimal(principal)
    annual_rate = to_decimal(annual_rate)
    years = to_decimal(years)

    # Convert annual percentage rate (APR) into a monthly decimal rate
    # 5 -> 0.05
    monthly_rate = annual_rate / to_decimal("12") / to_decimal("100")

    # Maximum number of payments based on the loan term
    max_months = int(years * to_decimal("12"))

    # If the user did NOT provide a monthly payment,
    # calculate the standard amortized loan payment
    if monthly_payment is None:
        if monthly_rate == 0:
            monthly_payment = principal / to_decimal(max_months)
        else:
            one = to_decimal("1")

            # (1 + r)
            rate_plus_one = one + monthly_rate

            # (1 + r) ^ n
            rate_factor = rate_plus_one ** to_decimal(max_months)

            # r * (1 + r) ^ n
            numerator = monthly_rate * rate_factor

            # (1 + r) ^ n - 1
            denominator = rate_factor - one

            # Final monthly payment calculation
            monthly_payment = principal * (numerator / denominator)
    print(monthly_payment)
    # Convert monthly_payment to Decimal
    monthly_payment = to_decimal(monthly_payment)

    # Display loan information
    print("\nLoan Information")
    print("-" * 20)
    print(f"Principal (Amount without interest) : $ {principal:,.02f}")
    print(f"% APR (Annual Percentage Rate)      : % {annual_rate}")
    print(f"Loan Term (Years)                   :   {years}")
    print(f"Target Monthly Payment              : $ {monthly_payment:,.02f}")

    # Remaining loan balance starts as
    # the full principal
    balance = principal

    # Running totals
    total_paid = to_decimal("0.00")
    total_interest = to_decimal("0.00")
    month = 0

    # Print table header if enabled
    if print_table:
        print(
            f"{'Month':>5} | {'Payment':>10} | {'Principal':>10} | "
            f"{'Interest':>10} | {'Balance':>12}"
        )
        print("-" * 60)

    # Loop until the loan is fully paid off
    while balance > 0 and month < max_months:
        month += 1

        # Interest for the current month
        interest = to_decimal("0.00")
        if monthly_rate != 0:
            interest = (balance * monthly_rate).quantize(
                to_decimal("0.01"), rounding=ROUND_HALF_UP
            )

        # Actual payment cannot exceed
        # remaining balance + interest
        payment = min(monthly_payment, balance + interest).quantize(
            to_decimal("0.01"), rounding=ROUND_HALF_UP
        )

        # Portion that goes toward principal
        principal_paid = (payment - interest).quantize(
            to_decimal("0.01"), rounding=ROUND_HALF_UP
        )

        # Reduce balance
        balance = (balance - principal_paid).quantize(
            to_decimal("0.01"), rounding=ROUND_HALF_UP
        )
        if balance <= to_decimal("0.01"):
            balance = to_decimal("0.00")

        # Accumulate totals
        total_paid += payment
        total_interest += interest

        # Print row
        if print_table:
            print(
                f"{month:5d} | "
                f"{payment:10.2f} | "
                f"{principal_paid:10.2f} | "
                f"{interest:10.2f} | "
                f"{balance:12.2f}"
            )

    # Final summary
    print("\nLoan Summary")
    print("-" * 20)
    print(f"Total months   : {month}")
    print(f"Total paid     : {total_paid:.02f}")
    print(f"Total interest : {total_interest:.02f}")


# Example usage
amortization_schedule(
    principal=20_000, annual_rate=5, years=5, monthly_payment=None, print_table=True
)
