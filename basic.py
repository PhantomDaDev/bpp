from frontend import Lexer, Parser
from interpreter import Interpreter
from runtime import Context, SymbolTable, Number, BuiltInFunction, Module
import runtime as runtime_module

#######################################
# RUN
#######################################

global_symbol_table = SymbolTable()
global_symbol_table.set("NULL", Number.null)
global_symbol_table.set("FALSE", Number.false)
global_symbol_table.set("TRUE", Number.true)
global_symbol_table.set("MATH_PI", Number.math_PI)
global_symbol_table.set("MATH_E", Number.math_E)
global_symbol_table.set("out", BuiltInFunction.print)
global_symbol_table.set("INPUT_PROMPT", BuiltInFunction.input_prompt)
global_symbol_table.set("SQRT", BuiltInFunction.sqrt)
global_symbol_table.set("ABS", BuiltInFunction.abs)
global_symbol_table.set("SIN", BuiltInFunction.sin)
global_symbol_table.set("COS", BuiltInFunction.cos)
global_symbol_table.set("TAN", BuiltInFunction.tan)
global_symbol_table.set("LOG", BuiltInFunction.log)
global_symbol_table.set("INPUT", BuiltInFunction.input)
global_symbol_table.set("INPUT_INT", BuiltInFunction.input_int)
global_symbol_table.set("CLEAR", BuiltInFunction.clear)
global_symbol_table.set("CLS", BuiltInFunction.clear)
global_symbol_table.set("IS_NUM", BuiltInFunction.is_number)
global_symbol_table.set("IS_STR", BuiltInFunction.is_string)
global_symbol_table.set("IS_LIST", BuiltInFunction.is_list)
global_symbol_table.set("IS_FUN", BuiltInFunction.is_function)
global_symbol_table.set("APPEND", BuiltInFunction.append)
global_symbol_table.set("POP", BuiltInFunction.pop)
global_symbol_table.set("EXTEND", BuiltInFunction.extend)
global_symbol_table.set("LEN", BuiltInFunction.len)
global_symbol_table.set("CHOOSE", BuiltInFunction.choose)
global_symbol_table.set("VEC_ADD", BuiltInFunction.vec_add)
global_symbol_table.set("VEC_SUB", BuiltInFunction.vec_sub)
global_symbol_table.set("VEC_DOT", BuiltInFunction.vec_dot)
global_symbol_table.set("VEC_NORM", BuiltInFunction.vec_norm)
global_symbol_table.set("VEC_CROSS", BuiltInFunction.vec_cross)
global_symbol_table.set("MAT_ADD", BuiltInFunction.mat_add)
global_symbol_table.set("MAT_MUL", BuiltInFunction.mat_mul)
global_symbol_table.set("MAT_TRANSPOSE", BuiltInFunction.mat_transpose)
global_symbol_table.set("MAT_DET", BuiltInFunction.mat_det)
global_symbol_table.set("MAT_INV", BuiltInFunction.mat_inv)
global_symbol_table.set("LINSPACE", BuiltInFunction.linspace)
global_symbol_table.set("DIFF", BuiltInFunction.diff)
global_symbol_table.set("INTEGRATE", BuiltInFunction.integrate)
global_symbol_table.set("LIMIT", BuiltInFunction.limit)
global_symbol_table.set("ENTROPY", BuiltInFunction.entropy)
global_symbol_table.set("QUAT", BuiltInFunction.quat)
global_symbol_table.set("QUAT_MUL", BuiltInFunction.quat_mul)
global_symbol_table.set("QUAT_CONJ", BuiltInFunction.quat_conj)
global_symbol_table.set("QUAT_NORM", BuiltInFunction.quat_norm)
global_symbol_table.set("QUAT_INV", BuiltInFunction.quat_inv)
global_symbol_table.set("RUN", BuiltInFunction.run)

math_module = Module("math", {
  "pi": Number.math_PI,
  "e": Number.math_E,
  "sqrt": BuiltInFunction.sqrt,
  "abs": BuiltInFunction.abs,
  "sin": BuiltInFunction.sin,
  "cos": BuiltInFunction.cos,
  "tan": BuiltInFunction.tan,
  "log": BuiltInFunction.log,
  "vec_add": BuiltInFunction.vec_add,
  "vec_sub": BuiltInFunction.vec_sub,
  "vec_dot": BuiltInFunction.vec_dot,
  "vec_norm": BuiltInFunction.vec_norm,
  "vec_cross": BuiltInFunction.vec_cross,
  "mat_add": BuiltInFunction.mat_add,
  "mat_mul": BuiltInFunction.mat_mul,
  "mat_transpose": BuiltInFunction.mat_transpose,
  "mat_det": BuiltInFunction.mat_det,
  "mat_inv": BuiltInFunction.mat_inv,
})
global_symbol_table.set("math", math_module)

io_module = Module("io", {
  "read": BuiltInFunction.io_read,
  "write": BuiltInFunction.io_write,
  "append": BuiltInFunction.io_append,
  "exists": BuiltInFunction.io_exists,
})
global_symbol_table.set("io", io_module)

str_module = Module("str", {
  "len": BuiltInFunction.str_len,
  "split": BuiltInFunction.str_split,
  "join": BuiltInFunction.str_join,
  "trim": BuiltInFunction.str_trim,
  "lower": BuiltInFunction.str_lower,
  "upper": BuiltInFunction.str_upper,
  "replace": BuiltInFunction.str_replace,
})
global_symbol_table.set("str", str_module)

list_module = Module("list", {
  "push": BuiltInFunction.list_push,
  "pop": BuiltInFunction.list_pop,
  "slice": BuiltInFunction.list_slice,
  "map": BuiltInFunction.list_map,
  "filter": BuiltInFunction.list_filter,
  "reduce": BuiltInFunction.list_reduce,
  "sort": BuiltInFunction.list_sort,
})
global_symbol_table.set("list", list_module)

time_module = Module("time", {
  "now": BuiltInFunction.time_now,
  "sleep": BuiltInFunction.time_sleep,
})
global_symbol_table.set("time", time_module)

rand_module = Module("rand", {
  "rand": BuiltInFunction.rand,
  "randint": BuiltInFunction.randint,
  "choice": BuiltInFunction.choice,
})
global_symbol_table.set("rand", rand_module)

json_module = Module("json", {
  "parse": BuiltInFunction.json_parse,
  "stringify": BuiltInFunction.json_stringify,
})
global_symbol_table.set("json", json_module)

net_module = Module("net", {
  "get": BuiltInFunction.net_get,
})
global_symbol_table.set("net", net_module)


def run(fn, text):
  lexer = Lexer(fn, text)
  tokens, error = lexer.make_tokens()
  if error: return None, error

  parser = Parser(tokens)
  ast = parser.parse()
  if ast.error: return None, ast.error

  interpreter = Interpreter()
  context = Context('<program>')
  context.symbol_table = global_symbol_table
  result = interpreter.visit(ast.node, context)

  return result.value, result.error

runtime_module.run = run
