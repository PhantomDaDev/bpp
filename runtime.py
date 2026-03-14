#######################################
# IMPORTS
#######################################

import os
import math
import time as pytime
import json as pyjson
import random as pyrandom
import urllib.request
import urllib.error
from frontend import RTError

try:
  import numpy as np
except ImportError:
  np = None

try:
  import sympy as sp
except ImportError:
  sp = None

try:
  from scipy import stats as scipy_stats
except ImportError:
  scipy_stats = None

#######################################
# RUNTIME RESULT
#######################################

class RTResult:
  def __init__(self):
    self.reset()

  def reset(self):
    self.value = None
    self.error = None
    self.func_return_value = None
    self.loop_should_continue = False
    self.loop_should_break = False

  def register(self, res):
    self.error = res.error
    self.func_return_value = res.func_return_value
    self.loop_should_continue = res.loop_should_continue
    self.loop_should_break = res.loop_should_break
    return res.value

  def success(self, value):
    self.reset()
    self.value = value
    return self

  def success_return(self, value):
    self.reset()
    self.func_return_value = value
    return self
  
  def success_continue(self):
    self.reset()
    self.loop_should_continue = True
    return self

  def success_break(self):
    self.reset()
    self.loop_should_break = True
    return self

  def failure(self, error):
    self.reset()
    self.error = error
    return self

  def should_return(self):
    # Note: this will allow you to continue and break outside the current function
    return (
      self.error or
      self.func_return_value or
      self.loop_should_continue or
      self.loop_should_break
    )

#######################################
# VALUES
#######################################

class Value:
  def __init__(self):
    self.set_pos()
    self.set_context()

  def set_pos(self, pos_start=None, pos_end=None):
    self.pos_start = pos_start
    self.pos_end = pos_end
    return self

  def set_context(self, context=None):
    self.context = context
    return self

  def added_to(self, other):
    return None, self.illegal_operation(other)

  def subbed_by(self, other):
    return None, self.illegal_operation(other)

  def multed_by(self, other):
    return None, self.illegal_operation(other)

  def dived_by(self, other):
    return None, self.illegal_operation(other)

  def powed_by(self, other):
    return None, self.illegal_operation(other)

  def modded_by(self, other):
    return None, self.illegal_operation(other)

  def factorialed(self):
    return None, self.illegal_operation()

  def get_comparison_eq(self, other):
    return None, self.illegal_operation(other)

  def get_comparison_ne(self, other):
    return None, self.illegal_operation(other)

  def get_comparison_lt(self, other):
    return None, self.illegal_operation(other)

  def get_comparison_gt(self, other):
    return None, self.illegal_operation(other)

  def get_comparison_lte(self, other):
    return None, self.illegal_operation(other)

  def get_comparison_gte(self, other):
    return None, self.illegal_operation(other)

  def anded_by(self, other):
    return None, self.illegal_operation(other)

  def ored_by(self, other):
    return None, self.illegal_operation(other)

  def notted(self, other):
    return None, self.illegal_operation(other)

  def execute(self, args):
    return RTResult().failure(self.illegal_operation())

  def copy(self):
    raise Exception('No copy method defined')

  def is_true(self):
    return False

  def illegal_operation(self, other=None):
    if not other: other = self
    return RTError(
      self.pos_start, other.pos_end,
      'Illegal operation',
      self.context
    )

class Number(Value):
  def __init__(self, value):
    super().__init__()
    self.value = value

  def added_to(self, other):
    if isinstance(other, Number):
      return Number(self.value + other.value).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def subbed_by(self, other):
    if isinstance(other, Number):
      return Number(self.value - other.value).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def multed_by(self, other):
    if isinstance(other, Number):
      return Number(self.value * other.value).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def dived_by(self, other):
    if isinstance(other, Number):
      if other.value == 0:
        return None, RTError(
          other.pos_start, other.pos_end,
          'Division by zero',
          self.context
        )

      return Number(self.value / other.value).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def powed_by(self, other):
    if isinstance(other, Number):
      return Number(self.value ** other.value).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def modded_by(self, other):
    if isinstance(other, Number):
      if other.value == 0:
        return None, RTError(
          other.pos_start, other.pos_end,
          'Division by zero',
          self.context
        )
      return Number(self.value % other.value).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def factorialed(self):
    if isinstance(self.value, bool):
      # Booleans are represented as numbers in the language; keep behavior explicit.
      value = int(self.value)
    else:
      value = self.value

    if not isinstance(value, int):
      if isinstance(value, float) and value.is_integer():
        value = int(value)
      else:
        return None, RTError(
          self.pos_start, self.pos_end,
          'Factorial is only defined for integers',
          self.context
        )

    if value < 0:
      return None, RTError(
        self.pos_start, self.pos_end,
        'Factorial is only defined for non-negative integers',
        self.context
      )

    return Number(math.factorial(value)).set_context(self.context), None

  def get_comparison_eq(self, other):
    if isinstance(other, Number):
      return Number(int(self.value == other.value)).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def get_comparison_ne(self, other):
    if isinstance(other, Number):
      return Number(int(self.value != other.value)).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def get_comparison_lt(self, other):
    if isinstance(other, Number):
      return Number(int(self.value < other.value)).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def get_comparison_gt(self, other):
    if isinstance(other, Number):
      return Number(int(self.value > other.value)).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def get_comparison_lte(self, other):
    if isinstance(other, Number):
      return Number(int(self.value <= other.value)).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def get_comparison_gte(self, other):
    if isinstance(other, Number):
      return Number(int(self.value >= other.value)).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def anded_by(self, other):
    if isinstance(other, Number):
      return Number(int(self.value and other.value)).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def ored_by(self, other):
    if isinstance(other, Number):
      return Number(int(self.value or other.value)).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def notted(self):
    return Number(1 if self.value == 0 else 0).set_context(self.context), None

  def copy(self):
    copy = Number(self.value)
    copy.set_pos(self.pos_start, self.pos_end)
    copy.set_context(self.context)
    return copy

  def is_true(self):
    return self.value != 0

  def __str__(self):
    return str(self.value)
  
  def __repr__(self):
    return str(self.value)

Number.null = Number(0)
Number.false = Number(0)
Number.true = Number(1)
Number.math_PI = Number(math.pi)
Number.math_E = Number(math.e)

class String(Value):
  def __init__(self, value):
    super().__init__()
    self.value = value

  def added_to(self, other):
    if isinstance(other, String):
      return String(self.value + other.value).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def multed_by(self, other):
    if isinstance(other, Number):
      return String(self.value * other.value).set_context(self.context), None
    else:
      return None, Value.illegal_operation(self, other)

  def is_true(self):
    return len(self.value) > 0

  def copy(self):
    copy = String(self.value)
    copy.set_pos(self.pos_start, self.pos_end)
    copy.set_context(self.context)
    return copy

  def __str__(self):
    return self.value

  def __repr__(self):
    return f'"{self.value}"'

class List(Value):
  def __init__(self, elements):
    super().__init__()
    self.elements = elements

  def added_to(self, other):
    new_list = self.copy()
    new_list.elements.append(other)
    return new_list, None

  def subbed_by(self, other):
    if isinstance(other, Number):
      new_list = self.copy()
      try:
        new_list.elements.pop(other.value)
        return new_list, None
      except:
        return None, RTError(
          other.pos_start, other.pos_end,
          'Element at this index could not be removed from list because index is out of bounds',
          self.context
        )
    else:
      return None, Value.illegal_operation(self, other)

  def multed_by(self, other):
    if isinstance(other, List):
      new_list = self.copy()
      new_list.elements.extend(other.elements)
      return new_list, None
    else:
      return None, Value.illegal_operation(self, other)

  def dived_by(self, other):
    if isinstance(other, Number):
      try:
        return self.elements[other.value], None
      except:
        return None, RTError(
          other.pos_start, other.pos_end,
          'Element at this index could not be retrieved from list because index is out of bounds',
          self.context
        )
    else:
      return None, Value.illegal_operation(self, other)
  
  def copy(self):
    copy = List(self.elements)
    copy.set_pos(self.pos_start, self.pos_end)
    copy.set_context(self.context)
    return copy

  def __str__(self):
    return ", ".join([str(x) for x in self.elements])

  def __repr__(self):
    return f'[{", ".join([repr(x) for x in self.elements])}]'

class Module(Value):
  def __init__(self, name, attributes):
    super().__init__()
    self.name = name
    self.attributes = attributes

  def get_attr(self, name):
    return self.attributes.get(name, None)

  def copy(self):
    copy = Module(self.name, self.attributes)
    copy.set_pos(self.pos_start, self.pos_end)
    copy.set_context(self.context)
    return copy

  def __repr__(self):
    return f"<module {self.name}>"

class BaseFunction(Value):
  def __init__(self, name):
    super().__init__()
    self.name = name or "<anonymous>"

  def generate_new_context(self):
    new_context = Context(self.name, self.context, self.pos_start)
    new_context.symbol_table = SymbolTable(new_context.parent.symbol_table)
    return new_context

  def check_args(self, arg_names, args):
    res = RTResult()

    if len(args) > len(arg_names):
      return res.failure(RTError(
        self.pos_start, self.pos_end,
        f"{len(args) - len(arg_names)} too many args passed into {self}",
        self.context
      ))
    
    if len(args) < len(arg_names):
      return res.failure(RTError(
        self.pos_start, self.pos_end,
        f"{len(arg_names) - len(args)} too few args passed into {self}",
        self.context
      ))

    return res.success(None)

  def populate_args(self, arg_names, args, exec_ctx):
    for i in range(len(args)):
      arg_name = arg_names[i]
      arg_value = args[i]
      arg_value.set_context(exec_ctx)
      exec_ctx.symbol_table.set(arg_name, arg_value)

  def check_and_populate_args(self, arg_names, args, exec_ctx):
    res = RTResult()
    res.register(self.check_args(arg_names, args))
    if res.should_return(): return res
    self.populate_args(arg_names, args, exec_ctx)
    return res.success(None)

class Function(BaseFunction):
  def __init__(self, name, body_node, arg_names, should_auto_return):
    super().__init__(name)
    self.body_node = body_node
    self.arg_names = arg_names
    self.should_auto_return = should_auto_return

  def execute(self, args):
    res = RTResult()
    interpreter = Interpreter()
    exec_ctx = self.generate_new_context()

    res.register(self.check_and_populate_args(self.arg_names, args, exec_ctx))
    if res.should_return(): return res

    value = res.register(interpreter.visit(self.body_node, exec_ctx))
    if res.should_return() and res.func_return_value == None: return res

    ret_value = (value if self.should_auto_return else None) or res.func_return_value or Number.null
    return res.success(ret_value)

  def copy(self):
    copy = Function(self.name, self.body_node, self.arg_names, self.should_auto_return)
    copy.set_context(self.context)
    copy.set_pos(self.pos_start, self.pos_end)
    return copy

  def __repr__(self):
    return f"<function {self.name}>"

class BuiltInFunction(BaseFunction):
  def __init__(self, name):
    super().__init__(name)

  def execute(self, args):
    res = RTResult()
    exec_ctx = self.generate_new_context()

    method_name = f'execute_{self.name}'
    method = getattr(self, method_name, self.no_visit_method)

    res.register(self.check_and_populate_args(method.arg_names, args, exec_ctx))
    if res.should_return(): return res

    return_value = res.register(method(exec_ctx))
    if res.should_return(): return res
    return res.success(return_value)
  
  def no_visit_method(self, node, context):
    raise Exception(f'No execute_{self.name} method defined')

  def copy(self):
    copy = BuiltInFunction(self.name)
    copy.set_context(self.context)
    copy.set_pos(self.pos_start, self.pos_end)
    return copy

  def __repr__(self):
    return f"<built-in function {self.name}>"

  #####################################

  def _dependency_error(self, exec_ctx, dependency, install_hint):
    return RTError(
      self.pos_start, self.pos_end,
      f"'{dependency}' is required for this function. Install it with: {install_hint}",
      exec_ctx
    )

  def _require_numpy(self, exec_ctx):
    if np is None:
      return None, self._dependency_error(exec_ctx, "numpy", "pip install numpy")
    return np, None

  def _require_sympy(self, exec_ctx):
    if sp is None:
      return None, self._dependency_error(exec_ctx, "sympy", "pip install sympy")
    return sp, None

  def _require_scipy(self, exec_ctx):
    if scipy_stats is None:
      return None, self._dependency_error(exec_ctx, "scipy", "pip install scipy")
    return scipy_stats, None

  def _as_number(self, value, exec_ctx, message):
    if not isinstance(value, Number):
      return None, RTError(self.pos_start, self.pos_end, message, exec_ctx)
    return value.value, None

  def _as_string(self, value, exec_ctx, message):
    if not isinstance(value, String):
      return None, RTError(self.pos_start, self.pos_end, message, exec_ctx)
    return value.value, None

  def _as_list(self, value, exec_ctx, message):
    if not isinstance(value, List):
      return None, RTError(self.pos_start, self.pos_end, message, exec_ctx)
    return value, None

  def _as_function(self, value, exec_ctx, message):
    if not isinstance(value, BaseFunction):
      return None, RTError(self.pos_start, self.pos_end, message, exec_ctx)
    return value, None

  def _to_float(self, value, exec_ctx, message):
    number, error = self._as_number(value, exec_ctx, message)
    if error: return None, error
    return float(number), None

  def _to_int(self, value, exec_ctx, message):
    number, error = self._as_number(value, exec_ctx, message)
    if error: return None, error

    if isinstance(number, float):
      if not number.is_integer():
        return None, RTError(
          self.pos_start, self.pos_end,
          f"{message} (integer required)",
          exec_ctx
        )
      number = int(number)

    if not isinstance(number, int):
      return None, RTError(
        self.pos_start, self.pos_end,
        f"{message} (integer required)",
        exec_ctx
      )

    return number, None

  def _list_to_numpy_vector(self, value, exec_ctx, arg_name):
    module, error = self._require_numpy(exec_ctx)
    if error: return None, error

    if not isinstance(value, List):
      return None, RTError(
        self.pos_start, self.pos_end,
        f"{arg_name} must be a list of numbers",
        exec_ctx
      )

    elements = []
    for element in value.elements:
      if not isinstance(element, Number):
        return None, RTError(
          self.pos_start, self.pos_end,
          f"{arg_name} must be a list of numbers",
          exec_ctx
        )
      elements.append(float(element.value))

    return module.array(elements, dtype=float), None

  def _list_to_numpy_matrix(self, value, exec_ctx, arg_name):
    module, error = self._require_numpy(exec_ctx)
    if error: return None, error

    if not isinstance(value, List):
      return None, RTError(
        self.pos_start, self.pos_end,
        f"{arg_name} must be a list of list of numbers",
        exec_ctx
      )

    rows = []
    row_len = None
    for row in value.elements:
      if not isinstance(row, List):
        return None, RTError(
          self.pos_start, self.pos_end,
          f"{arg_name} must be a list of list of numbers",
          exec_ctx
        )
      numeric_row = []
      for element in row.elements:
        if not isinstance(element, Number):
          return None, RTError(
            self.pos_start, self.pos_end,
            f"{arg_name} must be a list of list of numbers",
            exec_ctx
          )
        numeric_row.append(float(element.value))
      if row_len is None:
        row_len = len(numeric_row)
      if row_len != len(numeric_row):
        return None, RTError(
          self.pos_start, self.pos_end,
          f"{arg_name} rows must have equal length",
          exec_ctx
        )
      rows.append(numeric_row)

    return module.array(rows, dtype=float), None

  def _numpy_to_value(self, value):
    if isinstance(value, (int, float)):
      return Number(value)
    if np is not None and isinstance(value, np.generic):
      return Number(float(value))
    if np is not None and isinstance(value, np.ndarray):
      if value.ndim == 1:
        return List([Number(float(x)) for x in value.tolist()])
      if value.ndim == 2:
        return List([List([Number(float(x)) for x in row]) for row in value.tolist()])
    return Number(value)

  def _list_to_quaternion(self, value, exec_ctx, arg_name):
    vec, error = self._list_to_numpy_vector(value, exec_ctx, arg_name)
    if error: return None, error
    if vec.shape[0] != 4:
      return None, RTError(
        self.pos_start, self.pos_end,
        f"{arg_name} must contain exactly 4 numbers [w, x, y, z]",
        exec_ctx
      )
    return vec, None

  def _call_function(self, func_value, args, exec_ctx):
    func, error = self._as_function(func_value, exec_ctx, "Argument must be function")
    if error: return RTResult().failure(error)
    func = func.copy().set_context(exec_ctx).set_pos(self.pos_start, self.pos_end)
    return func.execute(args)

  def _list_is_object(self, list_value):
    for el in list_value.elements:
      if not isinstance(el, List):
        return False
      if len(el.elements) != 2:
        return False
      if not isinstance(el.elements[0], String):
        return False
    return True

  def _py_to_value(self, obj):
    if obj is None:
      return Number.null
    if isinstance(obj, bool):
      return Number.true if obj else Number.false
    if isinstance(obj, (int, float)):
      return Number(obj)
    if isinstance(obj, str):
      return String(obj)
    if isinstance(obj, list):
      return List([self._py_to_value(x) for x in obj])
    if isinstance(obj, dict):
      items = []
      for k, v in obj.items():
        items.append(List([String(str(k)), self._py_to_value(v)]))
      return List(items)
    return String(str(obj))

  def _value_to_py(self, value):
    if isinstance(value, Number):
      return value.value
    if isinstance(value, String):
      return value.value
    if isinstance(value, List):
      if self._list_is_object(value):
        obj = {}
        for pair in value.elements:
          key = pair.elements[0].value
          obj[key] = self._value_to_py(pair.elements[1])
        return obj
      return [self._value_to_py(x) for x in value.elements]
    return str(value)

  def execute_print(self, exec_ctx):
    print(str(exec_ctx.symbol_table.get('value')))
    return RTResult().success(Number.null)
  execute_print.arg_names = ['value']
  
  def execute_print_ret(self, exec_ctx):
    return RTResult().success(String(str(exec_ctx.symbol_table.get('value'))))
  execute_print_ret.arg_names = ['value']
  
  def execute_input(self, exec_ctx):
    text = input()
    return RTResult().success(String(text))
  execute_input.arg_names = []

  def execute_input_prompt(self, exec_ctx):
    prompt = exec_ctx.symbol_table.get("prompt")
    prompt_value, error = self._as_string(prompt, exec_ctx, "prompt must be string")
    if error: return RTResult().failure(error)
    text = input(prompt_value)
    return RTResult().success(String(text))
  execute_input_prompt.arg_names = ["prompt"]

  def execute_io_read(self, exec_ctx):
    path = exec_ctx.symbol_table.get("path")
    path_value, error = self._as_string(path, exec_ctx, "path must be string")
    if error: return RTResult().failure(error)
    try:
      with open(path_value, "r") as f:
        return RTResult().success(String(f.read()))
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to read file: {e}",
        exec_ctx
      ))
  execute_io_read.arg_names = ["path"]

  def execute_io_write(self, exec_ctx):
    path = exec_ctx.symbol_table.get("path")
    text = exec_ctx.symbol_table.get("text")
    path_value, error = self._as_string(path, exec_ctx, "path must be string")
    if error: return RTResult().failure(error)
    text_value, error = self._as_string(text, exec_ctx, "text must be string")
    if error: return RTResult().failure(error)
    try:
      with open(path_value, "w") as f:
        f.write(text_value)
      return RTResult().success(Number.null)
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to write file: {e}",
        exec_ctx
      ))
  execute_io_write.arg_names = ["path", "text"]

  def execute_io_append(self, exec_ctx):
    path = exec_ctx.symbol_table.get("path")
    text = exec_ctx.symbol_table.get("text")
    path_value, error = self._as_string(path, exec_ctx, "path must be string")
    if error: return RTResult().failure(error)
    text_value, error = self._as_string(text, exec_ctx, "text must be string")
    if error: return RTResult().failure(error)
    try:
      with open(path_value, "a") as f:
        f.write(text_value)
      return RTResult().success(Number.null)
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to append file: {e}",
        exec_ctx
      ))
  execute_io_append.arg_names = ["path", "text"]

  def execute_io_exists(self, exec_ctx):
    path = exec_ctx.symbol_table.get("path")
    path_value, error = self._as_string(path, exec_ctx, "path must be string")
    if error: return RTResult().failure(error)
    return RTResult().success(Number.true if os.path.exists(path_value) else Number.false)
  execute_io_exists.arg_names = ["path"]

  def execute_str_len(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    text, error = self._as_string(value, exec_ctx, "value must be string")
    if error: return RTResult().failure(error)
    return RTResult().success(Number(len(text)))
  execute_str_len.arg_names = ["value"]

  def execute_str_split(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    sep = exec_ctx.symbol_table.get("sep")
    text, error = self._as_string(value, exec_ctx, "value must be string")
    if error: return RTResult().failure(error)
    sep_value, error = self._as_string(sep, exec_ctx, "sep must be string")
    if error: return RTResult().failure(error)
    return RTResult().success(List([String(s) for s in text.split(sep_value)]))
  execute_str_split.arg_names = ["value", "sep"]

  def execute_str_join(self, exec_ctx):
    items = exec_ctx.symbol_table.get("items")
    sep = exec_ctx.symbol_table.get("sep")
    list_value, error = self._as_list(items, exec_ctx, "items must be list")
    if error: return RTResult().failure(error)
    sep_value, error = self._as_string(sep, exec_ctx, "sep must be string")
    if error: return RTResult().failure(error)
    parts = []
    for el in list_value.elements:
      if not isinstance(el, String):
        return RTResult().failure(RTError(
          self.pos_start, self.pos_end,
          "items must be list of strings",
          exec_ctx
        ))
      parts.append(el.value)
    return RTResult().success(String(sep_value.join(parts)))
  execute_str_join.arg_names = ["items", "sep"]

  def execute_str_trim(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    text, error = self._as_string(value, exec_ctx, "value must be string")
    if error: return RTResult().failure(error)
    return RTResult().success(String(text.strip()))
  execute_str_trim.arg_names = ["value"]

  def execute_str_lower(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    text, error = self._as_string(value, exec_ctx, "value must be string")
    if error: return RTResult().failure(error)
    return RTResult().success(String(text.lower()))
  execute_str_lower.arg_names = ["value"]

  def execute_str_upper(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    text, error = self._as_string(value, exec_ctx, "value must be string")
    if error: return RTResult().failure(error)
    return RTResult().success(String(text.upper()))
  execute_str_upper.arg_names = ["value"]

  def execute_str_replace(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    old = exec_ctx.symbol_table.get("old")
    new = exec_ctx.symbol_table.get("new")
    text, error = self._as_string(value, exec_ctx, "value must be string")
    if error: return RTResult().failure(error)
    old_value, error = self._as_string(old, exec_ctx, "old must be string")
    if error: return RTResult().failure(error)
    new_value, error = self._as_string(new, exec_ctx, "new must be string")
    if error: return RTResult().failure(error)
    return RTResult().success(String(text.replace(old_value, new_value)))
  execute_str_replace.arg_names = ["value", "old", "new"]

  def execute_sqrt(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    num, error = self._to_float(value, exec_ctx, "Argument must be number")
    if error: return RTResult().failure(error)
    if num < 0:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "sqrt is only defined for non-negative numbers",
        exec_ctx
      ))
    return RTResult().success(Number(math.sqrt(num)))
  execute_sqrt.arg_names = ["value"]

  def execute_abs(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    num, error = self._to_float(value, exec_ctx, "Argument must be number")
    if error: return RTResult().failure(error)
    return RTResult().success(Number(abs(num)))
  execute_abs.arg_names = ["value"]

  def execute_sin(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    num, error = self._to_float(value, exec_ctx, "Argument must be number")
    if error: return RTResult().failure(error)
    return RTResult().success(Number(math.sin(num)))
  execute_sin.arg_names = ["value"]

  def execute_cos(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    num, error = self._to_float(value, exec_ctx, "Argument must be number")
    if error: return RTResult().failure(error)
    return RTResult().success(Number(math.cos(num)))
  execute_cos.arg_names = ["value"]

  def execute_tan(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    num, error = self._to_float(value, exec_ctx, "Argument must be number")
    if error: return RTResult().failure(error)
    return RTResult().success(Number(math.tan(num)))
  execute_tan.arg_names = ["value"]

  def execute_log(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    num, error = self._to_float(value, exec_ctx, "Argument must be number")
    if error: return RTResult().failure(error)
    if num <= 0:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "log is only defined for positive numbers",
        exec_ctx
      ))
    return RTResult().success(Number(math.log(num)))
  execute_log.arg_names = ["value"]

  def execute_input_int(self, exec_ctx):
    while True:
      text = input()
      try:
        number = int(text)
        break
      except ValueError:
        print(f"'{text}' must be an integer. Try again!")
    return RTResult().success(Number(number))
  execute_input_int.arg_names = []

  def execute_clear(self, exec_ctx):
    os.system('cls' if os.name == 'nt' else 'cls') 
    return RTResult().success(Number.null)
  execute_clear.arg_names = []

  def execute_is_number(self, exec_ctx):
    is_number = isinstance(exec_ctx.symbol_table.get("value"), Number)
    return RTResult().success(Number.true if is_number else Number.false)
  execute_is_number.arg_names = ["value"]

  def execute_is_string(self, exec_ctx):
    is_number = isinstance(exec_ctx.symbol_table.get("value"), String)
    return RTResult().success(Number.true if is_number else Number.false)
  execute_is_string.arg_names = ["value"]

  def execute_is_list(self, exec_ctx):
    is_number = isinstance(exec_ctx.symbol_table.get("value"), List)
    return RTResult().success(Number.true if is_number else Number.false)
  execute_is_list.arg_names = ["value"]

  def execute_is_function(self, exec_ctx):
    is_number = isinstance(exec_ctx.symbol_table.get("value"), BaseFunction)
    return RTResult().success(Number.true if is_number else Number.false)
  execute_is_function.arg_names = ["value"]

  def execute_append(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    value = exec_ctx.symbol_table.get("value")

    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "First argument must be list",
        exec_ctx
      ))

    list_.elements.append(value)
    return RTResult().success(Number.null)
  execute_append.arg_names = ["list", "value"]

  def execute_list_push(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    value = exec_ctx.symbol_table.get("value")
    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must be list",
        exec_ctx
      ))
    list_.elements.append(value)
    return RTResult().success(Number.null)
  execute_list_push.arg_names = ["list", "value"]

  def execute_pop(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    index = exec_ctx.symbol_table.get("index")

    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "First argument must be list",
        exec_ctx
      ))

    if not isinstance(index, Number):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Second argument must be number",
        exec_ctx
      ))

    try:
      element = list_.elements.pop(index.value)
    except:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        'Element at this index could not be removed from list because index is out of bounds',
        exec_ctx
      ))
    return RTResult().success(element)
  execute_pop.arg_names = ["list", "index"]

  def execute_list_pop(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    index = exec_ctx.symbol_table.get("index")
    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must be list",
        exec_ctx
      ))
    if not isinstance(index, Number):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "index must be number",
        exec_ctx
      ))
    try:
      element = list_.elements.pop(index.value)
    except:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "index out of bounds",
        exec_ctx
      ))
    return RTResult().success(element)
  execute_list_pop.arg_names = ["list", "index"]

  def execute_list_slice(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    start = exec_ctx.symbol_table.get("start")
    end = exec_ctx.symbol_table.get("end")
    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must be list",
        exec_ctx
      ))
    start_val, error = self._to_int(start, exec_ctx, "start must be integer")
    if error: return RTResult().failure(error)
    end_val, error = self._to_int(end, exec_ctx, "end must be integer")
    if error: return RTResult().failure(error)
    return RTResult().success(List(list_.elements[start_val:end_val]))
  execute_list_slice.arg_names = ["list", "start", "end"]

  def execute_list_map(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    func = exec_ctx.symbol_table.get("func")
    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must be list",
        exec_ctx
      ))
    results = []
    for el in list_.elements:
      res = self._call_function(func, [el], exec_ctx)
      if res.should_return(): return res
      results.append(res.value)
    return RTResult().success(List(results))
  execute_list_map.arg_names = ["list", "func"]

  def execute_list_filter(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    func = exec_ctx.symbol_table.get("func")
    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must be list",
        exec_ctx
      ))
    results = []
    for el in list_.elements:
      res = self._call_function(func, [el], exec_ctx)
      if res.should_return(): return res
      if res.value.is_true():
        results.append(el)
    return RTResult().success(List(results))
  execute_list_filter.arg_names = ["list", "func"]

  def execute_list_reduce(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    func = exec_ctx.symbol_table.get("func")
    acc = exec_ctx.symbol_table.get("initial")
    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must be list",
        exec_ctx
      ))
    for el in list_.elements:
      res = self._call_function(func, [acc, el], exec_ctx)
      if res.should_return(): return res
      acc = res.value
    return RTResult().success(acc)
  execute_list_reduce.arg_names = ["list", "func", "initial"]

  def execute_list_sort(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    reverse = exec_ctx.symbol_table.get("reverse")
    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must be list",
        exec_ctx
      ))
    if not isinstance(reverse, Number):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "reverse must be number",
        exec_ctx
      ))
    if len(list_.elements) == 0:
      return RTResult().success(List([]))
    first = list_.elements[0]
    if isinstance(first, Number):
      if not all(isinstance(el, Number) for el in list_.elements):
        return RTResult().failure(RTError(
          self.pos_start, self.pos_end,
          "all elements must be numbers",
          exec_ctx
        ))
      values = sorted(list_.elements, key=lambda x: x.value, reverse=reverse.value != 0)
      return RTResult().success(List(values))
    if isinstance(first, String):
      if not all(isinstance(el, String) for el in list_.elements):
        return RTResult().failure(RTError(
          self.pos_start, self.pos_end,
          "all elements must be strings",
          exec_ctx
        ))
      values = sorted(list_.elements, key=lambda x: x.value, reverse=reverse.value != 0)
      return RTResult().success(List(values))
    return RTResult().failure(RTError(
      self.pos_start, self.pos_end,
      "elements must be numbers or strings",
      exec_ctx
    ))
  execute_list_sort.arg_names = ["list", "reverse"]

  def execute_extend(self, exec_ctx):
    listA = exec_ctx.symbol_table.get("listA")
    listB = exec_ctx.symbol_table.get("listB")

    if not isinstance(listA, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "First argument must be list",
        exec_ctx
      ))

    if not isinstance(listB, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Second argument must be list",
        exec_ctx
      ))

    listA.elements.extend(listB.elements)
    return RTResult().success(Number.null)
  execute_extend.arg_names = ["listA", "listB"]

  def execute_len(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")

    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Argument must be list",
        exec_ctx
      ))

    return RTResult().success(Number(len(list_.elements)))
  execute_len.arg_names = ["list"]

  def execute_time_now(self, exec_ctx):
    return RTResult().success(Number(pytime.time()))
  execute_time_now.arg_names = []

  def execute_time_sleep(self, exec_ctx):
    ms = exec_ctx.symbol_table.get("ms")
    value, error = self._to_float(ms, exec_ctx, "ms must be number")
    if error: return RTResult().failure(error)
    if value < 0:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "ms must be non-negative",
        exec_ctx
      ))
    pytime.sleep(value / 1000.0)
    return RTResult().success(Number.null)
  execute_time_sleep.arg_names = ["ms"]

  def execute_rand(self, exec_ctx):
    return RTResult().success(Number(pyrandom.random()))
  execute_rand.arg_names = []

  def execute_randint(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    b = exec_ctx.symbol_table.get("b")
    a_val, error = self._to_int(a, exec_ctx, "a must be integer")
    if error: return RTResult().failure(error)
    b_val, error = self._to_int(b, exec_ctx, "b must be integer")
    if error: return RTResult().failure(error)
    return RTResult().success(Number(pyrandom.randint(a_val, b_val)))
  execute_randint.arg_names = ["a", "b"]

  def execute_choice(self, exec_ctx):
    list_ = exec_ctx.symbol_table.get("list")
    if not isinstance(list_, List):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must be list",
        exec_ctx
      ))
    if len(list_.elements) == 0:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "list must not be empty",
        exec_ctx
      ))
    return RTResult().success(pyrandom.choice(list_.elements))
  execute_choice.arg_names = ["list"]

  def execute_json_parse(self, exec_ctx):
    text = exec_ctx.symbol_table.get("text")
    text_value, error = self._as_string(text, exec_ctx, "text must be string")
    if error: return RTResult().failure(error)
    try:
      parsed = pyjson.loads(text_value)
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to parse json: {e}",
        exec_ctx
      ))
    return RTResult().success(self._py_to_value(parsed))
  execute_json_parse.arg_names = ["text"]

  def execute_json_stringify(self, exec_ctx):
    value = exec_ctx.symbol_table.get("value")
    try:
      obj = self._value_to_py(value)
      text = pyjson.dumps(obj)
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to stringify json: {e}",
        exec_ctx
      ))
    return RTResult().success(String(text))
  execute_json_stringify.arg_names = ["value"]

  def execute_net_get(self, exec_ctx):
    url = exec_ctx.symbol_table.get("url")
    url_value, error = self._as_string(url, exec_ctx, "url must be string")
    if error: return RTResult().failure(error)
    try:
      with urllib.request.urlopen(url_value) as resp:
        data = resp.read()
      return RTResult().success(String(data.decode("utf-8", errors="replace")))
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to fetch url: {e}",
        exec_ctx
      ))
  execute_net_get.arg_names = ["url"]

  def execute_choose(self, exec_ctx):
    n = exec_ctx.symbol_table.get("n")
    k = exec_ctx.symbol_table.get("k")

    if not isinstance(n, Number):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "First argument must be number",
        exec_ctx
      ))

    if not isinstance(k, Number):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Second argument must be number",
        exec_ctx
      ))

    n_value = n.value
    k_value = k.value

    if isinstance(n_value, float):
      if not n_value.is_integer():
        return RTResult().failure(RTError(
          self.pos_start, self.pos_end,
          "First argument must be an integer",
          exec_ctx
        ))
      n_value = int(n_value)

    if isinstance(k_value, float):
      if not k_value.is_integer():
        return RTResult().failure(RTError(
          self.pos_start, self.pos_end,
          "Second argument must be an integer",
          exec_ctx
        ))
      k_value = int(k_value)

    if n_value < 0 or k_value < 0:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "n and k must be non-negative",
        exec_ctx
      ))

    if k_value > n_value:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "k must be less than or equal to n",
        exec_ctx
      ))

    return RTResult().success(Number(math.comb(n_value, k_value)))
  execute_choose.arg_names = ["n", "k"]

  def execute_vec_add(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    b = exec_ctx.symbol_table.get("b")
    vec_a, error = self._list_to_numpy_vector(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    vec_b, error = self._list_to_numpy_vector(b, exec_ctx, "b")
    if error: return RTResult().failure(error)

    if vec_a.shape != vec_b.shape:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Vector dimensions must match",
        exec_ctx
      ))

    return RTResult().success(self._numpy_to_value(vec_a + vec_b))
  execute_vec_add.arg_names = ["a", "b"]

  def execute_vec_sub(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    b = exec_ctx.symbol_table.get("b")
    vec_a, error = self._list_to_numpy_vector(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    vec_b, error = self._list_to_numpy_vector(b, exec_ctx, "b")
    if error: return RTResult().failure(error)

    if vec_a.shape != vec_b.shape:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Vector dimensions must match",
        exec_ctx
      ))

    return RTResult().success(self._numpy_to_value(vec_a - vec_b))
  execute_vec_sub.arg_names = ["a", "b"]

  def execute_vec_dot(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    b = exec_ctx.symbol_table.get("b")
    vec_a, error = self._list_to_numpy_vector(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    vec_b, error = self._list_to_numpy_vector(b, exec_ctx, "b")
    if error: return RTResult().failure(error)

    if vec_a.shape != vec_b.shape:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Vector dimensions must match",
        exec_ctx
      ))

    return RTResult().success(Number(float(vec_a.dot(vec_b))))
  execute_vec_dot.arg_names = ["a", "b"]

  def execute_vec_norm(self, exec_ctx):
    v = exec_ctx.symbol_table.get("v")
    vec, error = self._list_to_numpy_vector(v, exec_ctx, "v")
    if error: return RTResult().failure(error)
    return RTResult().success(Number(float(np.linalg.norm(vec))))
  execute_vec_norm.arg_names = ["v"]

  def execute_vec_cross(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    b = exec_ctx.symbol_table.get("b")
    vec_a, error = self._list_to_numpy_vector(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    vec_b, error = self._list_to_numpy_vector(b, exec_ctx, "b")
    if error: return RTResult().failure(error)

    if vec_a.shape[0] != 3 or vec_b.shape[0] != 3:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Cross product requires 3D vectors",
        exec_ctx
      ))

    return RTResult().success(self._numpy_to_value(np.cross(vec_a, vec_b)))
  execute_vec_cross.arg_names = ["a", "b"]

  def execute_mat_add(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    b = exec_ctx.symbol_table.get("b")
    mat_a, error = self._list_to_numpy_matrix(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    mat_b, error = self._list_to_numpy_matrix(b, exec_ctx, "b")
    if error: return RTResult().failure(error)

    if mat_a.shape != mat_b.shape:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Matrix dimensions must match",
        exec_ctx
      ))

    return RTResult().success(self._numpy_to_value(mat_a + mat_b))
  execute_mat_add.arg_names = ["a", "b"]

  def execute_mat_mul(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    b = exec_ctx.symbol_table.get("b")
    mat_a, error = self._list_to_numpy_matrix(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    mat_b, error = self._list_to_numpy_matrix(b, exec_ctx, "b")
    if error: return RTResult().failure(error)

    if mat_a.shape[1] != mat_b.shape[0]:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Matrix dimensions are incompatible for multiplication",
        exec_ctx
      ))

    return RTResult().success(self._numpy_to_value(np.matmul(mat_a, mat_b)))
  execute_mat_mul.arg_names = ["a", "b"]

  def execute_mat_transpose(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    mat, error = self._list_to_numpy_matrix(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    return RTResult().success(self._numpy_to_value(mat.T))
  execute_mat_transpose.arg_names = ["a"]

  def execute_mat_det(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    mat, error = self._list_to_numpy_matrix(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    if mat.shape[0] != mat.shape[1]:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Determinant requires a square matrix",
        exec_ctx
      ))
    return RTResult().success(Number(float(np.linalg.det(mat))))
  execute_mat_det.arg_names = ["a"]

  def execute_mat_inv(self, exec_ctx):
    a = exec_ctx.symbol_table.get("a")
    mat, error = self._list_to_numpy_matrix(a, exec_ctx, "a")
    if error: return RTResult().failure(error)
    if mat.shape[0] != mat.shape[1]:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Inverse requires a square matrix",
        exec_ctx
      ))
    try:
      inv = np.linalg.inv(mat)
    except Exception:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Matrix is singular and cannot be inverted",
        exec_ctx
      ))
    return RTResult().success(self._numpy_to_value(inv))
  execute_mat_inv.arg_names = ["a"]

  def execute_linspace(self, exec_ctx):
    module, error = self._require_numpy(exec_ctx)
    if error: return RTResult().failure(error)

    start = exec_ctx.symbol_table.get("start")
    stop = exec_ctx.symbol_table.get("stop")
    num = exec_ctx.symbol_table.get("num")
    start_val, error = self._to_float(start, exec_ctx, "start must be number")
    if error: return RTResult().failure(error)
    stop_val, error = self._to_float(stop, exec_ctx, "stop must be number")
    if error: return RTResult().failure(error)
    num_val, error = self._to_int(num, exec_ctx, "num must be integer")
    if error: return RTResult().failure(error)
    if num_val <= 0:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "num must be positive",
        exec_ctx
      ))
    return RTResult().success(self._numpy_to_value(module.linspace(start_val, stop_val, num_val)))
  execute_linspace.arg_names = ["start", "stop", "num"]

  def execute_entropy(self, exec_ctx):
    probs = exec_ctx.symbol_table.get("probs")
    base = exec_ctx.symbol_table.get("base")
    scipy_module, error = self._require_scipy(exec_ctx)
    if error: return RTResult().failure(error)

    vector, error = self._list_to_numpy_vector(probs, exec_ctx, "probs")
    if error: return RTResult().failure(error)
    base_value, error = self._to_float(base, exec_ctx, "base must be number")
    if error: return RTResult().failure(error)
    if base_value <= 0:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "base must be greater than 0",
        exec_ctx
      ))

    ent = scipy_module.entropy(vector, base=base_value)
    return RTResult().success(Number(float(ent)))
  execute_entropy.arg_names = ["probs", "base"]

  def execute_diff(self, exec_ctx):
    expr = exec_ctx.symbol_table.get("expr")
    var = exec_ctx.symbol_table.get("var")
    at = exec_ctx.symbol_table.get("at")
    sympy_module, error = self._require_sympy(exec_ctx)
    if error: return RTResult().failure(error)

    if not isinstance(expr, String):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "expr must be string",
        exec_ctx
      ))
    if not isinstance(var, String):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "var must be string",
        exec_ctx
      ))
    at_value, error = self._to_float(at, exec_ctx, "at must be number")
    if error: return RTResult().failure(error)

    try:
      symbol = sympy_module.Symbol(var.value)
      parsed = sympy_module.sympify(expr.value)
      deriv = sympy_module.diff(parsed, symbol)
      value = deriv.subs(symbol, at_value).evalf()
      return RTResult().success(Number(float(value)))
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to evaluate derivative: {e}",
        exec_ctx
      ))
  execute_diff.arg_names = ["expr", "var", "at"]

  def execute_integrate(self, exec_ctx):
    expr = exec_ctx.symbol_table.get("expr")
    var = exec_ctx.symbol_table.get("var")
    a = exec_ctx.symbol_table.get("a")
    b = exec_ctx.symbol_table.get("b")
    sympy_module, error = self._require_sympy(exec_ctx)
    if error: return RTResult().failure(error)

    if not isinstance(expr, String):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "expr must be string",
        exec_ctx
      ))
    if not isinstance(var, String):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "var must be string",
        exec_ctx
      ))
    a_value, error = self._to_float(a, exec_ctx, "a must be number")
    if error: return RTResult().failure(error)
    b_value, error = self._to_float(b, exec_ctx, "b must be number")
    if error: return RTResult().failure(error)

    try:
      symbol = sympy_module.Symbol(var.value)
      parsed = sympy_module.sympify(expr.value)
      integral = sympy_module.integrate(parsed, (symbol, a_value, b_value)).evalf()
      return RTResult().success(Number(float(integral)))
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to evaluate integral: {e}",
        exec_ctx
      ))
  execute_integrate.arg_names = ["expr", "var", "a", "b"]

  def execute_limit(self, exec_ctx):
    expr = exec_ctx.symbol_table.get("expr")
    var = exec_ctx.symbol_table.get("var")
    at = exec_ctx.symbol_table.get("at")
    sympy_module, error = self._require_sympy(exec_ctx)
    if error: return RTResult().failure(error)

    if not isinstance(expr, String):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "expr must be string",
        exec_ctx
      ))
    if not isinstance(var, String):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "var must be string",
        exec_ctx
      ))
    at_value, error = self._to_float(at, exec_ctx, "at must be number")
    if error: return RTResult().failure(error)

    try:
      symbol = sympy_module.Symbol(var.value)
      parsed = sympy_module.sympify(expr.value)
      lim = sympy_module.limit(parsed, symbol, at_value).evalf()
      return RTResult().success(Number(float(lim)))
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to evaluate limit: {e}",
        exec_ctx
      ))
  execute_limit.arg_names = ["expr", "var", "at"]

  def execute_quat(self, exec_ctx):
    w = exec_ctx.symbol_table.get("w")
    x = exec_ctx.symbol_table.get("x")
    y = exec_ctx.symbol_table.get("y")
    z = exec_ctx.symbol_table.get("z")

    w_value, error = self._to_float(w, exec_ctx, "w must be number")
    if error: return RTResult().failure(error)
    x_value, error = self._to_float(x, exec_ctx, "x must be number")
    if error: return RTResult().failure(error)
    y_value, error = self._to_float(y, exec_ctx, "y must be number")
    if error: return RTResult().failure(error)
    z_value, error = self._to_float(z, exec_ctx, "z must be number")
    if error: return RTResult().failure(error)

    return RTResult().success(List([Number(w_value), Number(x_value), Number(y_value), Number(z_value)]))
  execute_quat.arg_names = ["w", "x", "y", "z"]

  def execute_quat_mul(self, exec_ctx):
    q1 = exec_ctx.symbol_table.get("q1")
    q2 = exec_ctx.symbol_table.get("q2")
    quat1, error = self._list_to_quaternion(q1, exec_ctx, "q1")
    if error: return RTResult().failure(error)
    quat2, error = self._list_to_quaternion(q2, exec_ctx, "q2")
    if error: return RTResult().failure(error)

    w1, x1, y1, z1 = quat1.tolist()
    w2, x2, y2, z2 = quat2.tolist()

    result = np.array([
      w1*w2 - x1*x2 - y1*y2 - z1*z2,
      w1*x2 + x1*w2 + y1*z2 - z1*y2,
      w1*y2 - x1*z2 + y1*w2 + z1*x2,
      w1*z2 + x1*y2 - y1*x2 + z1*w2
    ], dtype=float)

    return RTResult().success(self._numpy_to_value(result))
  execute_quat_mul.arg_names = ["q1", "q2"]

  def execute_quat_conj(self, exec_ctx):
    q = exec_ctx.symbol_table.get("q")
    quat, error = self._list_to_quaternion(q, exec_ctx, "q")
    if error: return RTResult().failure(error)

    w, x, y, z = quat.tolist()
    return RTResult().success(List([Number(w), Number(-x), Number(-y), Number(-z)]))
  execute_quat_conj.arg_names = ["q"]

  def execute_quat_norm(self, exec_ctx):
    q = exec_ctx.symbol_table.get("q")
    quat, error = self._list_to_quaternion(q, exec_ctx, "q")
    if error: return RTResult().failure(error)
    return RTResult().success(Number(float(np.linalg.norm(quat))))
  execute_quat_norm.arg_names = ["q"]

  def execute_quat_inv(self, exec_ctx):
    q = exec_ctx.symbol_table.get("q")
    quat, error = self._list_to_quaternion(q, exec_ctx, "q")
    if error: return RTResult().failure(error)

    norm_sq = float(np.dot(quat, quat))
    if norm_sq == 0:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Quaternion inverse undefined for zero quaternion",
        exec_ctx
      ))

    w, x, y, z = quat.tolist()
    inv = np.array([w, -x, -y, -z], dtype=float) / norm_sq
    return RTResult().success(self._numpy_to_value(inv))
  execute_quat_inv.arg_names = ["q"]

  def execute_run(self, exec_ctx):
    fn = exec_ctx.symbol_table.get("fn")

    if not isinstance(fn, String):
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        "Second argument must be string",
        exec_ctx
      ))

    fn = fn.value

    try:
      with open(fn, "r") as f:
        script = f.read()
    except Exception as e:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to load script \"{fn}\"\n" + str(e),
        exec_ctx
      ))

    _, error = run(fn, script)
    
    if error:
      return RTResult().failure(RTError(
        self.pos_start, self.pos_end,
        f"Failed to finish executing script \"{fn}\"\n" +
        error.as_string(),
        exec_ctx
      ))

    return RTResult().success(Number.null)
  execute_run.arg_names = ["fn"]

BuiltInFunction.print       = BuiltInFunction("print")
BuiltInFunction.print_ret   = BuiltInFunction("print_ret")
BuiltInFunction.input       = BuiltInFunction("input")
BuiltInFunction.input_prompt = BuiltInFunction("input_prompt")
BuiltInFunction.input_int   = BuiltInFunction("input_int")
BuiltInFunction.clear       = BuiltInFunction("clear")
BuiltInFunction.sqrt        = BuiltInFunction("sqrt")
BuiltInFunction.abs         = BuiltInFunction("abs")
BuiltInFunction.sin         = BuiltInFunction("sin")
BuiltInFunction.cos         = BuiltInFunction("cos")
BuiltInFunction.tan         = BuiltInFunction("tan")
BuiltInFunction.log         = BuiltInFunction("log")
BuiltInFunction.io_read     = BuiltInFunction("io_read")
BuiltInFunction.io_write    = BuiltInFunction("io_write")
BuiltInFunction.io_append   = BuiltInFunction("io_append")
BuiltInFunction.io_exists   = BuiltInFunction("io_exists")
BuiltInFunction.str_len     = BuiltInFunction("str_len")
BuiltInFunction.str_split   = BuiltInFunction("str_split")
BuiltInFunction.str_join    = BuiltInFunction("str_join")
BuiltInFunction.str_trim    = BuiltInFunction("str_trim")
BuiltInFunction.str_lower   = BuiltInFunction("str_lower")
BuiltInFunction.str_upper   = BuiltInFunction("str_upper")
BuiltInFunction.str_replace = BuiltInFunction("str_replace")
BuiltInFunction.list_push   = BuiltInFunction("list_push")
BuiltInFunction.list_pop    = BuiltInFunction("list_pop")
BuiltInFunction.list_slice  = BuiltInFunction("list_slice")
BuiltInFunction.list_map    = BuiltInFunction("list_map")
BuiltInFunction.list_filter = BuiltInFunction("list_filter")
BuiltInFunction.list_reduce = BuiltInFunction("list_reduce")
BuiltInFunction.list_sort   = BuiltInFunction("list_sort")
BuiltInFunction.time_now    = BuiltInFunction("time_now")
BuiltInFunction.time_sleep  = BuiltInFunction("time_sleep")
BuiltInFunction.rand        = BuiltInFunction("rand")
BuiltInFunction.randint     = BuiltInFunction("randint")
BuiltInFunction.choice      = BuiltInFunction("choice")
BuiltInFunction.json_parse  = BuiltInFunction("json_parse")
BuiltInFunction.json_stringify = BuiltInFunction("json_stringify")
BuiltInFunction.net_get     = BuiltInFunction("net_get")
BuiltInFunction.is_number   = BuiltInFunction("is_number")
BuiltInFunction.is_string   = BuiltInFunction("is_string")
BuiltInFunction.is_list     = BuiltInFunction("is_list")
BuiltInFunction.is_function = BuiltInFunction("is_function")
BuiltInFunction.append      = BuiltInFunction("append")
BuiltInFunction.pop         = BuiltInFunction("pop")
BuiltInFunction.extend      = BuiltInFunction("extend")
BuiltInFunction.len					= BuiltInFunction("len")
BuiltInFunction.choose			= BuiltInFunction("choose")
BuiltInFunction.vec_add			= BuiltInFunction("vec_add")
BuiltInFunction.vec_sub			= BuiltInFunction("vec_sub")
BuiltInFunction.vec_dot			= BuiltInFunction("vec_dot")
BuiltInFunction.vec_norm		= BuiltInFunction("vec_norm")
BuiltInFunction.vec_cross		= BuiltInFunction("vec_cross")
BuiltInFunction.mat_add			= BuiltInFunction("mat_add")
BuiltInFunction.mat_mul			= BuiltInFunction("mat_mul")
BuiltInFunction.mat_transpose	= BuiltInFunction("mat_transpose")
BuiltInFunction.mat_det			= BuiltInFunction("mat_det")
BuiltInFunction.mat_inv			= BuiltInFunction("mat_inv")
BuiltInFunction.linspace		= BuiltInFunction("linspace")
BuiltInFunction.diff				= BuiltInFunction("diff")
BuiltInFunction.integrate		= BuiltInFunction("integrate")
BuiltInFunction.limit				= BuiltInFunction("limit")
BuiltInFunction.entropy			= BuiltInFunction("entropy")
BuiltInFunction.quat				= BuiltInFunction("quat")
BuiltInFunction.quat_mul		= BuiltInFunction("quat_mul")
BuiltInFunction.quat_conj		= BuiltInFunction("quat_conj")
BuiltInFunction.quat_norm		= BuiltInFunction("quat_norm")
BuiltInFunction.quat_inv		= BuiltInFunction("quat_inv")
BuiltInFunction.run					= BuiltInFunction("run")

#######################################
# CONTEXT
#######################################

class Context:
  def __init__(self, display_name, parent=None, parent_entry_pos=None):
    self.display_name = display_name
    self.parent = parent
    self.parent_entry_pos = parent_entry_pos
    self.symbol_table = None

#######################################
# SYMBOL TABLE
#######################################

class SymbolTable:
  def __init__(self, parent=None):
    self.symbols = {}
    self.parent = parent

  def get(self, name):
    value = self.symbols.get(name, None)
    if value == None and self.parent:
      return self.parent.get(name)
    return value

  def set(self, name, value):
    self.symbols[name] = value

  def remove(self, name):
    del self.symbols[name]

