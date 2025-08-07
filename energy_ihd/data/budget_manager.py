"""
Budget management system for tracking energy spending against targets.
Supports multiple time periods and provides progress monitoring.
"""

import json
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from pathlib import Path

from .data_fetcher import EnergyReading
from ..utils.logger import setup_logger


@dataclass
class Budget:
    """Budget configuration for a specific time period."""
    period: str  # "daily", "weekly", "monthly", "yearly"
    amount: float  # Target amount in currency
    fuel_type: str = "electricity"  # "electricity", "gas", or "combined"
    created_date: datetime = None
    last_modified: datetime = None
    
    def __post_init__(self):
        if self.created_date is None:
            self.created_date = datetime.now()
        if self.last_modified is None:
            self.last_modified = datetime.now()


@dataclass
class BudgetStatus:
    """Current budget status and progress information."""
    period: str
    budget_amount: float
    current_spending: float
    percentage_used: float
    days_remaining: int
    projected_spending: float
    status: str  # "on_track", "warning", "over_budget"
    last_updated: datetime


class BudgetManager:
    """
    Manages energy budgets and tracks spending against targets.
    Provides alerts and progress monitoring functionality.
    """
    
    def __init__(self, config_manager):
        self.logger = setup_logger(f"{__name__}.BudgetManager")
        self.config_manager = config_manager
        
        # Storage paths
        self.data_dir = Path(config_manager.get_setting("data_directory", "data"))
        self.data_dir.mkdir(exist_ok=True)
        self.budgets_file = self.data_dir / "budgets.json"
        self.spending_file = self.data_dir / "spending_history.json"
        
        # Budget storage
        self.budgets: Dict[str, Budget] = {}
        self.spending_history: List[Dict] = []
        
        # Load existing data
        self._load_budgets()
        self._load_spending_history()
        
        # Alert thresholds
        self.warning_threshold = config_manager.get_setting("budget_warning_threshold", 80)  # 80%
        self.critical_threshold = config_manager.get_setting("budget_critical_threshold", 100)  # 100%
        
        self.logger.info("BudgetManager initialized")
    
    def set_budget(self, period: str, amount: float, fuel_type: str = "electricity") -> bool:
        """
        Set budget for specified period.
        
        Args:
            period: "daily", "weekly", "monthly", "yearly"
            amount: Budget amount in currency
            fuel_type: Type of fuel to budget for
        """
        try:
            if amount <= 0:
                self.logger.error("Budget amount must be positive")
                return False
            
            budget = Budget(
                period=period,
                amount=amount,
                fuel_type=fuel_type,
                last_modified=datetime.now()
            )
            
            self.budgets[period] = budget
            self._save_budgets()
            
            self.logger.info(f"Budget set: ${amount:.2f}/{period} for {fuel_type}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error setting budget: {e}")
            return False
    
    def get_budget(self, period: str) -> Optional[Budget]:
        """Get budget configuration for period."""
        return self.budgets.get(period)
    
    def update_usage(self, reading: EnergyReading) -> None:
        """Update spending history with new usage reading."""
        try:
            # Calculate cost since last update
            spending_entry = {
                "timestamp": reading.timestamp.isoformat(),
                "electricity_cost": reading.electricity_cost_per_hour / 120,  # Per 30 seconds
                "gas_cost": reading.gas_cost_per_hour / 120,
                "electricity_kwh": reading.electricity_kw / 120,
                "gas_units": reading.gas_flow_rate / 120
            }
            
            self.spending_history.append(spending_entry)
            
            # Trim old entries (keep last 1000)
            if len(self.spending_history) > 1000:
                self.spending_history = self.spending_history[-1000:]
            
            self._save_spending_history()
            
        except Exception as e:
            self.logger.error(f"Error updating usage: {e}")
    
    def get_current_status(self, period: str = "daily") -> Optional[BudgetStatus]:
        """Get current budget status for specified period."""
        try:
            budget = self.budgets.get(period)
            if not budget:
                return None
            
            # Calculate current spending for period
            now = datetime.now()
            start_date = self._get_period_start_date(period, now)
            current_spending = self._calculate_spending(start_date, now, budget.fuel_type)
            
            # Calculate percentage used
            percentage_used = (current_spending / budget.amount) * 100 if budget.amount > 0 else 0
            
            # Calculate days remaining in period
            period_end = self._get_period_end_date(period, now)
            days_remaining = (period_end - now).days
            
            # Project spending to end of period
            if days_remaining > 0:
                days_elapsed = (now - start_date).days + 1
                daily_average = current_spending / max(days_elapsed, 1)
                projected_spending = daily_average * ((period_end - start_date).days + 1)
            else:
                projected_spending = current_spending
            
            # Determine status
            if percentage_used >= self.critical_threshold:
                status = "over_budget"
            elif percentage_used >= self.warning_threshold:
                status = "warning"
            else:
                status = "on_track"
            
            return BudgetStatus(
                period=period,
                budget_amount=budget.amount,
                current_spending=current_spending,
                percentage_used=percentage_used,
                days_remaining=max(days_remaining, 0),
                projected_spending=projected_spending,
                status=status,
                last_updated=now
            )
            
        except Exception as e:
            self.logger.error(f"Error getting budget status: {e}")
            return None
    
    def get_all_statuses(self) -> Dict[str, BudgetStatus]:
        """Get current status for all configured budgets."""
        statuses = {}
        
        for period in self.budgets.keys():
            status = self.get_current_status(period)
            if status:
                statuses[period] = status
        
        return statuses
    
    def check_budget_alerts(self) -> List[Dict]:
        """Check for budget alerts and return list of alerts."""
        alerts = []
        
        for period, budget in self.budgets.items():
            status = self.get_current_status(period)
            if not status:
                continue
            
            if status.status == "over_budget":
                alerts.append({
                    "level": "critical",
                    "period": period,
                    "message": f"Budget exceeded! Spent ${status.current_spending:.2f} of ${budget.amount:.2f}",
                    "percentage": status.percentage_used
                })
            elif status.status == "warning":
                alerts.append({
                    "level": "warning", 
                    "period": period,
                    "message": f"Budget warning: {status.percentage_used:.0f}% used ({period})",
                    "percentage": status.percentage_used
                })
        
        return alerts
    
    def _calculate_spending(self, start_date: datetime, end_date: datetime, fuel_type: str) -> float:
        """Calculate total spending for date range and fuel type."""
        total_spending = 0.0
        
        for entry in self.spending_history:
            entry_time = datetime.fromisoformat(entry["timestamp"])
            
            if start_date <= entry_time <= end_date:
                if fuel_type == "electricity":
                    total_spending += entry.get("electricity_cost", 0)
                elif fuel_type == "gas":
                    total_spending += entry.get("gas_cost", 0)
                elif fuel_type == "combined":
                    total_spending += entry.get("electricity_cost", 0) + entry.get("gas_cost", 0)
        
        return total_spending
    
    def _get_period_start_date(self, period: str, reference_date: datetime) -> datetime:
        """Get start date for budget period."""
        if period == "daily":
            return reference_date.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == "weekly":
            # Start of week (Monday)
            days_since_monday = reference_date.weekday()
            start = reference_date - timedelta(days=days_since_monday)
            return start.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == "monthly":
            return reference_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        elif period == "yearly":
            return reference_date.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            return reference_date
    
    def _get_period_end_date(self, period: str, reference_date: datetime) -> datetime:
        """Get end date for budget period."""
        if period == "daily":
            return reference_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == "weekly":
            # End of week (Sunday)
            days_until_sunday = 6 - reference_date.weekday()
            end = reference_date + timedelta(days=days_until_sunday)
            return end.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == "monthly":
            # Last day of month
            next_month = reference_date.replace(day=28) + timedelta(days=4)
            end_of_month = next_month - timedelta(days=next_month.day)
            return end_of_month.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == "yearly":
            return reference_date.replace(month=12, day=31, hour=23, minute=59, second=59, microsecond=999999)
        else:
            return reference_date
    
    def _load_budgets(self):
        """Load budgets from storage file."""
        try:
            if self.budgets_file.exists():
                with open(self.budgets_file, 'r') as f:
                    data = json.load(f)
                    
                for period, budget_data in data.items():
                    budget_data['created_date'] = datetime.fromisoformat(budget_data['created_date'])
                    budget_data['last_modified'] = datetime.fromisoformat(budget_data['last_modified'])
                    self.budgets[period] = Budget(**budget_data)
                    
                self.logger.info(f"Loaded {len(self.budgets)} budgets from storage")
                
        except Exception as e:
            self.logger.error(f"Error loading budgets: {e}")
    
    def _save_budgets(self):
        """Save budgets to storage file."""
        try:
            data = {}
            for period, budget in self.budgets.items():
                budget_dict = asdict(budget)
                budget_dict['created_date'] = budget.created_date.isoformat()
                budget_dict['last_modified'] = budget.last_modified.isoformat()
                data[period] = budget_dict
            
            with open(self.budgets_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Error saving budgets: {e}")
    
    def _load_spending_history(self):
        """Load spending history from storage file."""
        try:
            if self.spending_file.exists():
                with open(self.spending_file, 'r') as f:
                    self.spending_history = json.load(f)
                    
                self.logger.info(f"Loaded {len(self.spending_history)} spending entries")
                
        except Exception as e:
            self.logger.error(f"Error loading spending history: {e}")
    
    def _save_spending_history(self):
        """Save spending history to storage file."""
        try:
            with open(self.spending_file, 'w') as f:
                json.dump(self.spending_history, f)
                
        except Exception as e:
            self.logger.error(f"Error saving spending history: {e}")
    
    def save_data(self):
        """Save all budget data to storage."""
        self._save_budgets()
        self._save_spending_history()