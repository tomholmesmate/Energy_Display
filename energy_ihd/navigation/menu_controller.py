"""
Menu and navigation controller for Energy IHD interface.
Handles touch input, button navigation, and menu hierarchy.
"""

import logging
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum

from ..utils.logger import setup_logger


class InputType(Enum):
    """Types of input events."""
    TOUCH = "touch"
    BUTTON_UP = "button_up"
    BUTTON_DOWN = "button_down"
    BUTTON_SELECT = "button_select"
    BUTTON_BACK = "button_back"
    BUTTON_MENU = "button_menu"
    SWIPE_LEFT = "swipe_left"
    SWIPE_RIGHT = "swipe_right"
    SWIPE_UP = "swipe_up"
    SWIPE_DOWN = "swipe_down"


@dataclass
class InputEvent:
    """Input event data structure."""
    input_type: InputType
    x: Optional[int] = None  # Touch coordinates
    y: Optional[int] = None
    data: Optional[Dict] = None  # Additional event data


@dataclass
class MenuItem:
    """Menu item configuration."""
    id: str
    title: str
    action: Optional[str] = None  # Action to execute
    submenu: Optional[List['MenuItem']] = None
    enabled: bool = True
    visible: bool = True
    icon: Optional[str] = None
    description: Optional[str] = None


class MenuController:
    """
    Main menu and navigation controller.
    Manages menu hierarchy, input handling, and action callbacks.
    """
    
    def __init__(self, config_manager):
        self.logger = setup_logger(f"{__name__}.MenuController")
        self.config_manager = config_manager
        
        # Menu state
        self.menu_stack: List[List[MenuItem]] = []
        self.current_menu: List[MenuItem] = []
        self.selected_index = 0
        self.in_menu_mode = False
        
        # Action callbacks
        self.callbacks: Dict[str, Callable] = {}
        
        # Input handling
        self.input_buffer: List[InputEvent] = []
        
        # Touch regions for main screen
        self.touch_regions = self._setup_touch_regions()
        
        # Initialize menu structure
        self._build_menu_structure()
        
        self.logger.info("MenuController initialized")
    
    def _setup_touch_regions(self) -> Dict[str, Dict]:
        """
        Define touch regions for main screen interaction.
        
        NOTE: Coordinates are percentage-based (0-100) for portability
        between different display sizes.
        """
        return {
            "refresh_button": {"x": 5, "y": 85, "width": 20, "height": 10, "action": "refresh_data"},
            "menu_button": {"x": 30, "y": 85, "width": 20, "height": 10, "action": "open_main_menu"},
            "mode_button": {"x": 55, "y": 85, "width": 20, "height": 10, "action": "toggle_mode"},
            "power_display": {"x": 25, "y": 20, "width": 50, "height": 20, "action": "show_power_detail"},
            "budget_area": {"x": 10, "y": 50, "width": 80, "height": 15, "action": "show_budget_detail"},
            "time_period_tabs": {"x": 0, "y": 70, "width": 100, "height": 8, "action": "cycle_time_period"}
        }
    
    def _build_menu_structure(self):
        """Build the main menu structure."""
        self.main_menu = [
            MenuItem(
                id="usage_history",
                title="Usage History",
                submenu=[
                    MenuItem("history_today", "Today Detail", action="show_history_today"),
                    MenuItem("history_week", "This Week", action="show_history_week"),
                    MenuItem("history_month", "This Month", action="show_history_month"),
                    MenuItem("history_year", "This Year", action="show_history_year"),
                    MenuItem("export_data", "Export Data", action="export_usage_data")
                ]
            ),
            MenuItem(
                id="budget_management",
                title="Budget Management",
                submenu=[
                    MenuItem("set_daily_budget", "Set Daily Budget", action="set_budget_daily"),
                    MenuItem("set_weekly_budget", "Set Weekly Budget", action="set_budget_weekly"),
                    MenuItem("set_monthly_budget", "Set Monthly Budget", action="set_budget_monthly"),
                    MenuItem("set_yearly_budget", "Set Yearly Budget", action="set_budget_yearly"),
                    MenuItem("budget_alerts", "Budget Alerts", action="show_budget_alerts"),
                    MenuItem("budget_history", "Budget History", action="show_budget_history")
                ]
            ),
            MenuItem(
                id="display_settings",
                title="Display Settings",
                submenu=[
                    MenuItem("brightness", "Brightness", action="adjust_brightness"),
                    MenuItem("night_mode", "Night Mode", action="toggle_night_mode"),
                    MenuItem("screen_timeout", "Screen Timeout", action="set_screen_timeout"),
                    MenuItem("units", "Display Units", action="change_display_units")
                ]
            ),
            MenuItem(
                id="system_settings",
                title="System Settings",
                submenu=[
                    MenuItem("wifi_setup", "WiFi Setup", action="configure_wifi"),
                    MenuItem("data_source", "Data Source", action="configure_data_source"),
                    MenuItem("sound_settings", "Sound", action="configure_sound"),
                    MenuItem("language", "Language", action="select_language"),
                    MenuItem("calibration", "Touch Calibration", action="calibrate_touch")
                ]
            ),
            MenuItem(
                id="about_help",
                title="About & Help",
                submenu=[
                    MenuItem("system_info", "System Info", action="show_system_info"),
                    MenuItem("help", "User Guide", action="show_help"),
                    MenuItem("factory_reset", "Factory Reset", action="factory_reset"),
                    MenuItem("update_firmware", "Check Updates", action="check_updates")
                ]
            )
        ]
        
        self.current_menu = self.main_menu
    
    def register_callback(self, action: str, callback: Callable):
        """Register callback function for menu action."""
        self.callbacks[action] = callback
        self.logger.debug(f"Registered callback for action: {action}")
    
    def handle_input_event(self, event: InputEvent) -> bool:
        """
        Handle input event and return True if handled.
        
        Args:
            event: Input event to process
            
        Returns:
            bool: True if event was handled, False otherwise
        """
        try:
            if event.input_type == InputType.TOUCH:
                return self._handle_touch_input(event)
            elif event.input_type in [InputType.BUTTON_UP, InputType.BUTTON_DOWN]:
                return self._handle_button_navigation(event)
            elif event.input_type == InputType.BUTTON_SELECT:
                return self._handle_select_action()
            elif event.input_type == InputType.BUTTON_BACK:
                return self._handle_back_action()
            elif event.input_type == InputType.BUTTON_MENU:
                return self._handle_menu_toggle()
            elif event.input_type in [InputType.SWIPE_LEFT, InputType.SWIPE_RIGHT]:
                return self._handle_swipe_navigation(event)
            else:
                self.logger.debug(f"Unhandled input type: {event.input_type}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error handling input event: {e}")
            return False
    
    def _handle_touch_input(self, event: InputEvent) -> bool:
        """Handle touch screen input."""
        if not event.x or not event.y:
            return False
        
        # Convert touch coordinates to percentages
        # NOTE: This would need actual display dimensions in real implementation
        touch_x_pct = (event.x / 400) * 100  # Assuming 400px width
        touch_y_pct = (event.y / 300) * 100  # Assuming 300px height
        
        if self.in_menu_mode:
            return self._handle_menu_touch(touch_x_pct, touch_y_pct)
        else:
            return self._handle_main_screen_touch(touch_x_pct, touch_y_pct)
    
    def _handle_main_screen_touch(self, x_pct: float, y_pct: float) -> bool:
        """Handle touch input on main screen."""
        for region_name, region in self.touch_regions.items():
            if (region["x"] <= x_pct <= region["x"] + region["width"] and
                region["y"] <= y_pct <= region["y"] + region["height"]):
                
                self.logger.debug(f"Touch detected in region: {region_name}")
                return self._execute_action(region["action"])
        
        return False
    
    def _handle_menu_touch(self, x_pct: float, y_pct: float) -> bool:
        """Handle touch input in menu mode."""
        # Calculate which menu item was touched
        # This is a simplified calculation - real implementation would be more sophisticated
        menu_item_height = 80 / len(self.current_menu) if self.current_menu else 80
        
        for i, item in enumerate(self.current_menu):
            item_y_start = 10 + (i * menu_item_height)
            item_y_end = item_y_start + menu_item_height
            
            if item_y_start <= y_pct <= item_y_end and 10 <= x_pct <= 90:
                self.selected_index = i
                return self._handle_select_action()
        
        return False
    
    def _handle_button_navigation(self, event: InputEvent) -> bool:
        """Handle up/down button navigation in menus."""
        if not self.in_menu_mode or not self.current_menu:
            return False
        
        if event.input_type == InputType.BUTTON_UP:
            self.selected_index = (self.selected_index - 1) % len(self.current_menu)
        elif event.input_type == InputType.BUTTON_DOWN:
            self.selected_index = (self.selected_index + 1) % len(self.current_menu)
        
        self.logger.debug(f"Menu navigation: selected index {self.selected_index}")
        return True
    
    def _handle_select_action(self) -> bool:
        """Handle select/enter action on current menu item."""
        if not self.in_menu_mode or not self.current_menu:
            return False
        
        if 0 <= self.selected_index < len(self.current_menu):
            selected_item = self.current_menu[self.selected_index]
            
            if not selected_item.enabled:
                return True  # Item disabled, but input was handled
            
            if selected_item.submenu:
                # Navigate to submenu
                self.menu_stack.append(self.current_menu)
                self.current_menu = selected_item.submenu
                self.selected_index = 0
                self.logger.debug(f"Navigated to submenu: {selected_item.title}")
                return True
            
            elif selected_item.action:
                # Execute action
                self.logger.debug(f"Executing action: {selected_item.action}")
                return self._execute_action(selected_item.action)
        
        return False
    
    def _handle_back_action(self) -> bool:
        """Handle back/escape action."""
        if self.in_menu_mode:
            if self.menu_stack:
                # Go back to parent menu
                self.current_menu = self.menu_stack.pop()
                self.selected_index = 0
                self.logger.debug("Navigated back to parent menu")
                return True
            else:
                # Exit menu mode
                self.in_menu_mode = False
                self.logger.debug("Exited menu mode")
                return self._execute_action("exit_menu")
        
        return False
    
    def _handle_menu_toggle(self) -> bool:
        """Handle menu button press."""
        if self.in_menu_mode:
            return self._handle_back_action()
        else:
            return self._execute_action("open_main_menu")
    
    def _handle_swipe_navigation(self, event: InputEvent) -> bool:
        """Handle swipe gestures for time period navigation."""
        if self.in_menu_mode:
            return False
        
        if event.input_type == InputType.SWIPE_LEFT:
            return self._execute_action("next_time_period")
        elif event.input_type == InputType.SWIPE_RIGHT:
            return self._execute_action("prev_time_period")
        
        return False
    
    def _execute_action(self, action: str, *args, **kwargs) -> bool:
        """Execute registered callback action."""
        if action == "open_main_menu":
            self.in_menu_mode = True
            self.current_menu = self.main_menu
            self.selected_index = 0
            self.logger.debug("Opened main menu")
            return True
        
        elif action == "exit_menu":
            self.in_menu_mode = False
            self.logger.debug("Closed menu")
            return True
        
        elif action in self.callbacks:
            try:
                result = self.callbacks[action](*args, **kwargs)
                self.logger.debug(f"Executed callback for action: {action}")
                return result if result is not None else True
            except Exception as e:
                self.logger.error(f"Error executing callback for {action}: {e}")
                return False
        
        else:
            self.logger.warning(f"No callback registered for action: {action}")
            return False
    
    def get_current_menu_state(self) -> Dict:
        """Get current menu state for display rendering."""
        return {
            "in_menu_mode": self.in_menu_mode,
            "current_menu": [
                {
                    "id": item.id,
                    "title": item.title,
                    "enabled": item.enabled,
                    "visible": item.visible,
                    "icon": item.icon,
                    "has_submenu": item.submenu is not None
                }
                for item in self.current_menu if item.visible
            ],
            "selected_index": self.selected_index,
            "breadcrumb": self._get_breadcrumb_trail()
        }
    
    def _get_breadcrumb_trail(self) -> List[str]:
        """Get breadcrumb trail for current menu position."""
        # This would track the menu navigation path
        # For now, return a simple placeholder
        if not self.in_menu_mode:
            return []
        
        trail = ["Main Menu"]
        # In real implementation, would build from menu_stack
        return trail
    
    def set_menu_item_enabled(self, item_id: str, enabled: bool):
        """Enable or disable a specific menu item."""
        def find_and_update_item(menu_items: List[MenuItem]):
            for item in menu_items:
                if item.id == item_id:
                    item.enabled = enabled
                    return True
                if item.submenu and find_and_update_item(item.submenu):
                    return True
            return False
        
        if find_and_update_item(self.main_menu):
            self.logger.debug(f"Menu item {item_id} enabled: {enabled}")
        else:
            self.logger.warning(f"Menu item {item_id} not found")
    
    def add_menu_item(self, parent_id: str, new_item: MenuItem):
        """Add new menu item to specified parent menu."""
        def find_and_add_item(menu_items: List[MenuItem]):
            for item in menu_items:
                if item.id == parent_id:
                    if item.submenu is None:
                        item.submenu = []
                    item.submenu.append(new_item)
                    return True
                if item.submenu and find_and_add_item(item.submenu):
                    return True
            return False
        
        if find_and_add_item(self.main_menu):
            self.logger.debug(f"Added menu item {new_item.id} to {parent_id}")
        else:
            self.logger.warning(f"Parent menu item {parent_id} not found")
    
    def simulate_input(self, input_type: InputType, **kwargs):
        """
        Simulate input event for testing purposes.
        
        Args:
            input_type: Type of input to simulate
            **kwargs: Additional parameters (x, y for touch, etc.)
        """
        event = InputEvent(input_type=input_type, **kwargs)
        return self.handle_input_event(event)