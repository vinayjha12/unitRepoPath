import sys
from pathlib import Path
import pytest
from unittest.mock import MagicMock, patch

# PATH SETUP ??? MUST COME IMMEDIATELY AFTER STANDARD IMPORTS
# This ensures project modules can be imported below

REPO_ROOT = Path(__file__).parent.parent.parent / f"calculator"
# PROJECT_ROOT = Path(f"/home/vvdn/projects/agentic_sfit_latest/cloned_repo_cache/calculator")
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent / "calculator"
sys.path.insert(0, str(PROJECT_ROOT))

# NOW ADD PROJECT-SPECIFIC IMPORTS
from calc import Calculator

# PATCHING RULES - FOLLOW EXACTLY:

# - When using @patch, ALWAYS patch standard library modules correctly:
#   ??? For json.dump/dumps ??? use @patch("json.dumps") or @patch("json.dump")
#   ??? For os.getcwd, os.makedirs ??? @patch("os.getcwd"), @patch("os.makedirs")
#   ??? For open() ??? @patch("builtins.open")

# - NEVER patch as 'utils.mock_dynamic_data.json' or similar
# - NEVER patch your own module for standard library calls unless it explicitly re-exports them

# Correct examples:
# @patch("json.dump")
# @patch("os.makedirs")
# @patch("builtins.open")

# Wrong:
# @patch("utils.mock_dynamic_data.json")
# @patch("utils.mock_dynamic_data.open")

# PATCHING EXAMPLES FOR THIS MODULE:
# - To mock json.dump: @patch("json.dump")
# - To mock file writing: @patch("builtins.open")
# - To mock os.makedirs: @patch("os.makedirs")
# - Never use @patch("utils.mock_dynamic_data.json")

# Synthetic Data for the purpose of application workflow testing has been provided under the filename (mock_dynamic_data) located in this location below.
# f"Synthetic Data is provided at {./icotera/utils/mock_dynamic_data.py}"


@pytest.fixture
def calc():
    """Fixture to create a Calculator instance with a patched Tkinter."""
    with patch('calc.tk') as mock_tk:
        calculator = Calculator()
        # Mock the label widgets to have a config method
        calculator.total_label = MagicMock()
        calculator.label = MagicMock()
        calculator.window = MagicMock()
        yield calculato

class TestCalculator:
    def test_init(self, calc):
        assert calc.total_expression == ""
        assert calc.current_expression == ""
        assert isinstance(calc.digits, dict)
        assert isinstance(calc.operations, dict)
        
        # Check that GUI creation methods were called
        calc.window.geometry.assert_called_with("375x667")
        calc.window.resizable.assert_called_with(0, 0)
        calc.window.title.assert_called_with("Calculator")
        assert calc.display_frame is not None
        assert calc.buttons_frame is not None
        assert calc.total_label is not None
        assert calc.label is not None

    def test_add_to_expression(self, calc):
        calc.add_to_expression(5)
        assert calc.current_expression == "5"
        calc.label.config.assert_called_with(text="5")

        calc.add_to_expression(8)
        assert calc.current_expression == "58"
        calc.label.config.assert_called_with(text="58")

    def test_append_operator(self, calc):
        calc.current_expression = "123"
        calc.append_operator("+")
        
        assert calc.total_expression == "123+"
        assert calc.current_expression == ""
        calc.total_label.config.assert_called()
        calc.label.config.assert_called_with(text="")

    def test_clear(self, calc):
        calc.current_expression = "123"
        calc.total_expression = "456+"
        
        calc.clear()
        
        assert calc.current_expression == ""
        assert calc.total_expression == ""
        calc.label.config.assert_called_with(text="")
        calc.total_label.config.assert_called()

    def test_evaluate_simple_addition(self, calc):
        calc.current_expression = "5"
        calc.append_operator("+")
        calc.current_expression = "3"
        
        calc.evaluate()
        
        assert calc.current_expression == "8"
        assert calc.total_expression == ""
        calc.label.config.assert_called_with(text="8")

    def test_evaluate_complex_expression(self, calc):
        calc.current_expression = "7"
        calc.append_operator("*")
        calc.current_expression = "8"
        calc.append_operator("-")
        calc.current_expression = "6"
        
        calc.evaluate()
        
        assert calc.current_expression == "50"
        assert calc.total_expression == ""

    def test_evaluate_division_by_zero(self, calc):
        calc.current_expression = "10"
        calc.append_operator("/")
        calc.current_expression = "0"
        
        calc.evaluate()
        
        assert calc.current_expression == "Error"
        calc.label.config.assert_called_with(text="Error")

    def test_evaluate_invalid_expression(self, calc):
        calc.current_expression = "5"
        calc.append_operator("*")
        # No second operand
        
        calc.evaluate()
        
        assert calc.current_expression == "Error"
        calc.label.config.assert_called_with(text="Error")

    def test_square(self, calc):
        calc.current_expression = "9"
        calc.square()
        assert calc.current_expression == "81"
        calc.label.config.assert_called_with(text="81")

    def test_sqrt(self, calc):
        calc.current_expression = "16"
        calc.sqrt()
        assert calc.current_expression == "4.0"
        calc.label.config.assert_called_with(text="4.0")

    def test_sqrt_of_non_perfect_square(self, calc):
        calc.current_expression = "2"
        calc.sqrt()
        assert calc.current_expression == str(2**0.5)
        calc.label.config.assert_called_with(text=str(2**0.5))

    def test_update_label(self, calc):
        calc.current_expression = "12345"
        calc.update_label()
        calc.label.config.assert_called_with(text="12345")

    def test_update_label_truncates(self, calc):
        calc.current_expression = "1234567890123"
        calc.update_label()
        calc.label.config.assert_called_with(text="12345678901")

    def test_update_total_label(self, calc):
        calc.total_expression = "5*2/10"
        calc.update_total_label()
        # The method replaces operators with spaced versions
        calc.total_label.config.assert_called_with(text="5 \u00D7 2 \u00F7 10")
        
    @patch('calc.tk.Button')
    def test_create_clear_button(self, mock_button, calc):
        calc.create_clear_button()
        mock_button.assert_called()
        call_args = mock_button.call_args[1]
        assert call_args['text'] == "C"
        assert call_args['command'] == calc.clear
        mock_button.return_value.grid.assert_called_with(row=0, column=1, sticky="nsew")

    @patch('calc.tk.Button')
    def test_create_equals_button(self, mock_button, calc):
        calc.create_equals_button()
        mock_button.assert_called()
        call_args = mock_button.call_args[1]
        assert call_args['text'] == "="
        assert call_args['command'] == calc.evaluate
        mock_button.return_value.grid.assert_called_with(row=4, column=3, columnspan=2, sticky="nsew")

    @patch('calc.tk.Button')
    def test_create_square_button(self, mock_button, calc):
        calc.create_square_button()
        mock_button.assert_called()
        call_args = mock_button.call_args[1]
        assert call_args['text'] == "x\u00b2"
        assert call_args['command'] == calc.square
        mock_button.return_value.grid.assert_called_with(row=0, column=2, sticky="nsew")

    @patch('calc.tk.Button')
    def test_create_sqrt_button(self, mock_button, calc):
        calc.create_sqrt_button()
        mock_button.assert_called()
        call_args = mock_button.call_args[1]
        assert call_args['text'] == "\u221ax"
        assert call_args['command'] == calc.sqrt
        mock_button.return_value.grid.assert_called_with(row=0, column=3, sticky="nsew")

    @patch('calc.tk.Button')
    def test_create_digit_buttons(self, mock_button, calc):
        calc.create_digit_buttons()
        # Number of digits including '.'
        assert mock_button.call_count == len(calc.digits)
        
        # Check one specific button call
        args_list = mock_button.call_args_list
        # Find call for digit '7'
        call_for_7 = next((c for c in args_list if c[1]['text'] == '7'), None)
        assert call_for_7 is not None
        assert callable(call_for_7[1]['command'])

        mock_button.return_value.grid.assert_called()
        
    @patch('calc.tk.Button')
    def test_create_operator_buttons(self, mock_button, calc):
        calc.create_operator_buttons()
        assert mock_button.call_count == len(calc.operations)

        # Check one specific button call for '+'
        args_list = mock_button.call_args_list
        call_for_plus = next((c for c in args_list if c[1]['text'] == '+'), None)
        assert call_for_plus is not None
        assert callable(call_for_plus[1]['command'])

        mock_button.return_value.grid.assert_called()

    def test_bind_keys(self, calc):
        calc.bind_keys()
        
        # Verify that bind was called for Return key
        calc.window.bind.assert_any_call("<Return>", pytest.approx(lambda: None))

        # Verify that bind was called for digits
        num_digits_bound = 0
        num_ops_bound = 0
        for call in calc.window.bind.call_args_list:
            key = call.args[0]
            if key in [str(d) for d in calc.digits.keys()]:
                num_digits_bound += 1
            if key in calc.operations.keys():
                num_ops_bound += 1

        assert num_digits_bound == len(calc.digits)
        assert num_ops_bound == len(calc.operations)