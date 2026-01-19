"""
Finance Manager - Gold Tier Accounting Integration
Handles bank transaction analysis, revenue tracking, and financial reporting.
"""

import csv
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class Transaction:
    """Represents a single bank transaction."""
    date: datetime
    description: str
    amount: float
    category: str
    type: str  # 'credit' or 'debit'
    merchant: str
    status: str

    @property
    def is_revenue(self) -> bool:
        """Check if transaction is revenue."""
        return self.type == 'credit' and self.amount > 0

    @property
    def is_expense(self) -> bool:
        """Check if transaction is expense."""
        return self.type == 'debit' and self.amount < 0

    @property
    def abs_amount(self) -> float:
        """Return absolute value of amount."""
        return abs(self.amount)


@dataclass
class FinancialSummary:
    """Summary of financial metrics."""
    total_revenue: float
    total_expenses: float
    net_income: float
    transaction_count: int
    revenue_count: int
    expense_count: int
    top_expense_categories: Dict[str, float]
    subscriptions: List[Dict]
    anomalies: List[str]
    period_start: datetime
    period_end: datetime


class FinanceManager:
    """
    Manages financial data analysis and reporting.

    Gold Tier Feature: Provides comprehensive accounting integration
    for the CEO Briefing and business analytics.
    """

    # Subscription patterns from hackathon guide
    SUBSCRIPTION_PATTERNS = {
        'adobe.com': 'Adobe Creative Cloud',
        'notion': 'Notion',
        'slack': 'Slack',
        'zoom': 'Zoom',
        'linkedin': 'LinkedIn',
        'github': 'GitHub',
        'netflix': 'Netflix',
        'spotify': 'Spotify',
        'aws': 'AWS',
        'google cloud': 'Google Cloud',
    }

    def __init__(self, vault_path: Path):
        """Initialize Finance Manager with vault path."""
        self.vault_path = Path(vault_path)
        self.accounting_dir = self.vault_path / "Accounting"
        self.transactions_file = self.accounting_dir / "Bank_Transactions.csv"
        self.transactions: List[Transaction] = []

    def load_transactions(self, days_back: Optional[int] = None) -> List[Transaction]:
        """
        Load transactions from CSV file.

        Args:
            days_back: Optional number of days to look back. If None, loads all.

        Returns:
            List of Transaction objects.
        """
        if not self.transactions_file.exists():
            logger.error(f"Transactions file not found: {self.transactions_file}")
            return []

        transactions = []
        cutoff_date = None
        if days_back:
            cutoff_date = datetime.now() - timedelta(days=days_back)

        try:
            with open(self.transactions_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        trans_date = datetime.strptime(row['date'], '%Y-%m-%d')

                        # Filter by date if specified
                        if cutoff_date and trans_date < cutoff_date:
                            continue

                        transaction = Transaction(
                            date=trans_date,
                            description=row['description'],
                            amount=float(row['amount']),
                            category=row['category'],
                            type=row['type'],
                            merchant=row['merchant'],
                            status=row['status']
                        )
                        transactions.append(transaction)
                    except (ValueError, KeyError) as e:
                        logger.warning(f"Skipping invalid transaction row: {e}")
                        continue

            self.transactions = transactions
            logger.info(f"Loaded {len(transactions)} transactions")
            return transactions

        except Exception as e:
            logger.error(f"Error loading transactions: {e}")
            return []

    def analyze_period(self, days_back: int = 30) -> FinancialSummary:
        """
        Analyze financial data for a given period.

        Args:
            days_back: Number of days to analyze (default: 30)

        Returns:
            FinancialSummary with key metrics.
        """
        transactions = self.load_transactions(days_back=days_back)

        if not transactions:
            # Return empty summary
            return FinancialSummary(
                total_revenue=0.0,
                total_expenses=0.0,
                net_income=0.0,
                transaction_count=0,
                revenue_count=0,
                expense_count=0,
                top_expense_categories={},
                subscriptions=[],
                anomalies=[],
                period_start=datetime.now() - timedelta(days=days_back),
                period_end=datetime.now()
            )

        # Calculate basic metrics
        revenue_transactions = [t for t in transactions if t.is_revenue]
        expense_transactions = [t for t in transactions if t.is_expense]

        total_revenue = sum(t.amount for t in revenue_transactions)
        total_expenses = abs(sum(t.amount for t in expense_transactions))
        net_income = total_revenue - total_expenses

        # Categorize expenses
        expense_by_category = defaultdict(float)
        for t in expense_transactions:
            expense_by_category[t.category] += t.abs_amount

        # Sort and get top categories
        top_categories = dict(
            sorted(expense_by_category.items(), key=lambda x: x[1], reverse=True)[:5]
        )

        # Identify subscriptions
        subscriptions = self._identify_subscriptions(expense_transactions)

        # Detect anomalies
        anomalies = self._detect_anomalies(transactions, subscriptions)

        # Determine period
        period_start = min(t.date for t in transactions) if transactions else datetime.now()
        period_end = max(t.date for t in transactions) if transactions else datetime.now()

        return FinancialSummary(
            total_revenue=total_revenue,
            total_expenses=total_expenses,
            net_income=net_income,
            transaction_count=len(transactions),
            revenue_count=len(revenue_transactions),
            expense_count=len(expense_transactions),
            top_expense_categories=top_categories,
            subscriptions=subscriptions,
            anomalies=anomalies,
            period_start=period_start,
            period_end=period_end
        )

    def _identify_subscriptions(self, expense_transactions: List[Transaction]) -> List[Dict]:
        """
        Identify recurring subscription payments.

        Args:
            expense_transactions: List of expense transactions.

        Returns:
            List of subscription dictionaries.
        """
        subscriptions = []

        for transaction in expense_transactions:
            # Check if merchant matches subscription patterns
            merchant_lower = transaction.merchant.lower()
            description_lower = transaction.description.lower()

            for pattern, name in self.SUBSCRIPTION_PATTERNS.items():
                if pattern in merchant_lower or pattern in description_lower:
                    subscriptions.append({
                        'name': name,
                        'merchant': transaction.merchant,
                        'amount': transaction.abs_amount,
                        'date': transaction.date,
                        'category': transaction.category
                    })
                    break

        return subscriptions

    def _detect_anomalies(
        self,
        transactions: List[Transaction],
        subscriptions: List[Dict]
    ) -> List[str]:
        """
        Detect financial anomalies and issues.

        Based on hackathon guide:
        - No usage in 30+ days
        - Cost increased > 20%
        - Duplicate functionality

        Args:
            transactions: All transactions.
            subscriptions: Identified subscriptions.

        Returns:
            List of anomaly descriptions.
        """
        anomalies = []

        # Check for duplicate subscriptions (similar categories)
        category_counts = defaultdict(int)
        for sub in subscriptions:
            category_counts[sub['category']] += 1

        for category, count in category_counts.items():
            if count > 1:
                anomalies.append(
                    f"Duplicate subscriptions: {count} subscriptions in '{category}' category"
                )

        # Check for high-cost subscriptions (>$100/month)
        for sub in subscriptions:
            if sub['amount'] > 100:
                anomalies.append(
                    f"High-cost subscription: {sub['name']} costs ${sub['amount']:.2f}/month"
                )

        # Check for banking fees
        fee_transactions = [t for t in transactions if 'fee' in t.category.lower()]
        if fee_transactions:
            total_fees = sum(t.abs_amount for t in fee_transactions)
            if total_fees > 50:
                anomalies.append(
                    f"High banking fees: ${total_fees:.2f} in fees this period"
                )

        return anomalies

    def generate_financial_report(self, days_back: int = 30) -> str:
        """
        Generate a formatted financial report for the specified period.

        Args:
            days_back: Number of days to analyze.

        Returns:
            Formatted markdown report string.
        """
        summary = self.analyze_period(days_back=days_back)

        report = f"""# Financial Report
**Period:** {summary.period_start.strftime('%Y-%m-%d')} to {summary.period_end.strftime('%Y-%m-%d')}

## Summary
- **Total Revenue:** ${summary.total_revenue:,.2f}
- **Total Expenses:** ${summary.total_expenses:,.2f}
- **Net Income:** ${summary.net_income:,.2f}
- **Transactions:** {summary.transaction_count} ({summary.revenue_count} revenue, {summary.expense_count} expenses)

## Top Expense Categories
"""

        for category, amount in summary.top_expense_categories.items():
            percentage = (amount / summary.total_expenses * 100) if summary.total_expenses > 0 else 0
            report += f"- **{category}:** ${amount:,.2f} ({percentage:.1f}%)\n"

        if summary.subscriptions:
            report += f"\n## Active Subscriptions ({len(summary.subscriptions)})\n"
            total_sub_cost = sum(s['amount'] for s in summary.subscriptions)
            report += f"**Monthly Total:** ${total_sub_cost:,.2f}\n\n"

            for sub in summary.subscriptions:
                report += f"- **{sub['name']}:** ${sub['amount']:.2f}/month via {sub['merchant']}\n"

        if summary.anomalies:
            report += f"\n## ⚠️ Anomalies Detected ({len(summary.anomalies)})\n"
            for anomaly in summary.anomalies:
                report += f"- {anomaly}\n"

        report += f"\n---\n*Generated by Finance Manager on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"

        return report

    def get_revenue_by_client(self, days_back: int = 30) -> Dict[str, float]:
        """
        Calculate revenue breakdown by client.

        Args:
            days_back: Number of days to analyze.

        Returns:
            Dictionary mapping client names to revenue amounts.
        """
        transactions = self.load_transactions(days_back=days_back)
        revenue_transactions = [t for t in transactions if t.is_revenue]

        client_revenue = defaultdict(float)
        for t in revenue_transactions:
            client_revenue[t.merchant] += t.amount

        return dict(client_revenue)


def main():
    """Test the Finance Manager."""
    from pathlib import Path

    # Test with default vault path
    vault_path = Path(__file__).parent.parent.parent.parent / "vault"

    manager = FinanceManager(vault_path)

    # Generate 14-day report
    print("=" * 70)
    print("FINANCE MANAGER TEST - 14 DAY REPORT")
    print("=" * 70)
    print(manager.generate_financial_report(days_back=14))

    print("\n" + "=" * 70)
    print("REVENUE BY CLIENT")
    print("=" * 70)
    revenue_by_client = manager.get_revenue_by_client(days_back=14)
    for client, revenue in sorted(revenue_by_client.items(), key=lambda x: x[1], reverse=True):
        print(f"{client}: ${revenue:,.2f}")


if __name__ == "__main__":
    main()
